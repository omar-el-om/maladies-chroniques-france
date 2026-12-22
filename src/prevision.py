"""Prévision du cancer du poumon et lien décalé avec le tabac : python src/prevision.py"""
import sqlite3
import warnings
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import config as C

HORIZON, MIN_HISTORIQUE = 5, 20


def lire(indicateur, sexe):
    with sqlite3.connect(C.BASE) as con:
        d = pd.read_sql("SELECT pays, annee, valeur FROM mesures WHERE indicateur = ? AND sexe = ?", con, params=(indicateur, sexe))
    return d.pivot(index="annee", columns="pays", values="valeur")


def constante(y, h):
    """La dernière valeur se maintient."""
    return np.repeat(y[-1], h)


def tendance(y, h, n=10):
    """La tendance linéaire des dix dernières années se prolonge."""
    a, b = np.polyfit(np.arange(n), y[-n:], 1)
    return a * np.arange(n, n + h) + b


def holt(y, h):
    """Lissage exponentiel à tendance amortie : la tendance s'essouffle peu à peu."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return ExponentialSmoothing(y, trend="add", damped_trend=True, initialization_method="estimated").fit().forecast(h)


METHODES = {"Constante": constante, "Tendance 10 ans": tendance, "Holt amorti": holt}


def serie_continue(s):
    """Garde la dernière période sans année manquante."""
    s = s.dropna()
    rupture = np.flatnonzero(np.diff(s.index) > 1)
    return s.iloc[rupture[-1] + 1:] if len(rupture) else s


def backtest(p):
    """Origine glissante : on se place à chaque année passée et on prédit les cinq suivantes."""
    lignes = []
    for pays in p:
        s = serie_continue(p[pays])
        for t in range(MIN_HISTORIQUE, len(s) - HORIZON + 1):
            if s.index[t - 1] < 1995:
                continue
            for nom, f in METHODES.items():
                for h, (prev, reel) in enumerate(zip(f(s.to_numpy()[:t], HORIZON), s.to_numpy()[t:t + HORIZON]), 1):
                    lignes.append((pays, nom, s.index[t - 1], h, prev, reel))
    return pd.DataFrame(lignes, columns=["pays", "methode", "origine", "horizon", "prevu", "reel"])


def correlation_decalee(tabac, poumon, fin=2012):
    """Corrélation entre pays : tabagisme de l'année fin - k et mortalité moyenne autour de fin."""
    y = poumon.loc[fin - 1:fin + 1].mean()
    lignes = []
    rng = np.random.default_rng(C.GRAINE)
    for k in range(0, fin - 1980 + 1, 4):
        x = tabac.loc[fin - k]
        r = np.corrcoef(x, y[x.index])[0, 1]
        i = rng.integers(0, len(x), (5000, len(x)))
        b = [np.corrcoef(x.to_numpy()[j], y[x.index].to_numpy()[j])[0, 1] for j in i]
        lignes.append((k, r, *np.nanquantile(b, [.025, .975])))
    return pd.DataFrame(lignes, columns=["decalage_ans", "correlation", "ic_bas", "ic_haut"])


def main():
    bilans, previsions = [], []
    for sexe in ("Femmes", "Hommes"):
        p = lire("poumon", sexe)
        b = backtest(p).assign(sexe=sexe)
        b["erreur"] = b["reel"] - b["prevu"]
        # Moyenne par pays d'abord, pour que chaque pays compte autant
        m = b.groupby(["methode", "pays"])["erreur"].apply(lambda e: e.abs().mean()).groupby("methode").mean()
        fr = b[b["pays"] == "France"].groupby("methode")["erreur"].apply(lambda e: e.abs().mean())
        bilans.append(pd.DataFrame({"sexe": sexe, "erreur_moyenne_17_pays": m, "erreur_moyenne_france": fr}).reset_index())
        choix = m.idxmin()
        s = serie_continue(p["France"])
        prev = METHODES[choix](s.to_numpy(), HORIZON)
        # Intervalle à 80 % : quantiles des erreurs relatives passées du même modèle, tous pays
        q = b[b["methode"] == choix].assign(rel=lambda d: d["erreur"] / d["prevu"]).groupby("horizon")["rel"].quantile([.1, .9]).unstack()
        previsions.append(pd.DataFrame({"sexe": sexe, "annee": s.index[-1] + np.arange(1, HORIZON + 1), "methode": choix, "prevision": prev,
                                        "borne_basse": prev * (1 + q[.1].to_numpy()), "borne_haute": prev * (1 + q[.9].to_numpy())}))
        # Vérification honnête de l'intervalle : quantiles appris sans le pays testé
        d = b[b["methode"] == choix].assign(rel=lambda t: t["erreur"] / t["prevu"])
        dans = []
        for pays, g in d.groupby("pays"):
            qq = d[d["pays"] != pays].groupby("horizon")["rel"].quantile([.1, .9]).unstack()
            dans.append(g["rel"].between(g["horizon"].map(qq[.1]), g["horizon"].map(qq[.9])).mean())
        bilans[-1]["couverture_intervalle_80"] = np.where(bilans[-1]["methode"] == choix, np.mean(dans), np.nan)
        correlation_decalee(lire("tabac", sexe), p).assign(sexe=sexe).to_csv(C.PROCESSED / f"12_tabac_poumon_{sexe.lower()}.csv", index=False)
    pd.concat(bilans).to_csv(C.PROCESSED / "10_backtest_prevision.csv", index=False)
    pd.concat(previsions).to_csv(C.PROCESSED / "11_prevision_france.csv", index=False)


if __name__ == "__main__":
    main()
