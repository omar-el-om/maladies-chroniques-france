"""Graphiques du rapport : python src/graphiques.py"""
import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
import config as C

ENCRE, GRIS, GRILLE, FOND, BLEU, ORANGE = "#191919", "#666666", "#e6e6e6", "#d0d0d0", "#257de0", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": ENCRE, "axes.labelcolor": GRIS, "xtick.color": GRIS,
                     "ytick.color": ENCRE, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
                     "axes.edgecolor": GRILLE, "savefig.dpi": 160, "axes.titleweight": "bold", "axes.titlesize": 13, "axes.titlelocation": "left"})


def lire(nom):
    return pd.read_csv(C.PROCESSED / f"{nom}.csv")


def serie(indicateur, sexe):
    with sqlite3.connect(C.BASE) as con:
        d = pd.read_sql("SELECT pays, annee, valeur FROM mesures WHERE indicateur = ? AND sexe = ?", con, params=(indicateur, sexe))
    return d.pivot(index="annee", columns="pays", values="valeur")


def habiller(ax, titre, sous):
    ax.set_title(titre, pad=24)
    ax.text(0, 1.03, sous, transform=ax.transAxes, color=GRIS)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)


def poumon():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
    for ax, sexe in zip(axes, ("Femmes", "Hommes")):
        p = serie("poumon", sexe).loc[1970:2016]
        for pays in p.columns.drop("France"):
            ax.plot(p.index, p[pays], color=FOND, lw=1)
        ax.plot(p.index, p["France"], color=BLEU, lw=2.5)
        ax.annotate("France", (2016, p["France"].loc[2016]), xytext=(5, 0), textcoords="offset points", va="center", fontweight="bold")
        ax.set_xlim(1970, 2022)
        ax.set_xticks([1970, 1980, 1990, 2000, 2010])
        ax.set_ylim(0, 36 if sexe == "Femmes" else 100)
        ax.grid(axis="y", color=GRILLE, lw=.8)
        ax.tick_params(length=0)
        ax.text(0, 1.03, f"{sexe} : décès pour 100 000, à âge comparable", transform=ax.transAxes, color=GRIS)
    axes[0].set_title("Cancer du poumon : la mortalité monte chez les Françaises, baisse chez les Français", pad=26)
    fig.text(.125, -.01, "En gris : les 16 autres pays. Les échelles des deux graphiques sont différentes.", color=GRIS, fontsize=9)
    return fig


def rangs():
    d = lire("02_position_france").query("sexe != 'Ensemble' or indicateur in ['bonne_sante', 'incapacite']").copy()
    noms = {"Mortalité par cancer du poumon": "Cancer du poumon", "Espérance de vie en bonne santé": "Vie en bonne santé",
            "Années vécues avec une incapacité": "Années avec incapacité"}
    d["nom"] = d["libelle"].replace(noms) + d["sexe"].map({"Femmes": ", femmes", "Hommes": ", hommes", "Ensemble": ""})
    d["evo"] = d["rang_fin"] - d["rang_debut"]
    d = d.sort_values("evo", ascending=True).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 5))
    for i, r in d.iterrows():
        c = ORANGE if r["evo"] > 0 else BLEU
        ax.plot([r["rang_debut"], r["rang_fin"]], [i, i], color=c, lw=2, zorder=1)
        ax.scatter(r["rang_debut"], i, s=70, facecolor="white", edgecolor=c, lw=2, zorder=2)
        ax.scatter(r["rang_fin"], i, s=80, color=c, zorder=3)
        ax.text(17.7, i, f"{r['debut']} à {r['fin']}", va="center", color=GRIS, fontsize=9)
    ax.set_yticks(range(len(d)), d["nom"])
    ax.set_xticks([1, 5, 9, 13, 17], ["1er", "5e", "9e", "13e", "17e"])
    ax.set_xlim(.5, 20.5)
    ax.grid(axis="x", color=GRILLE, lw=.8)
    habiller(ax, "Tabagisme des femmes : la France est passée du 2e au 14e rang",
             "Rang parmi 17 pays (1er = meilleure situation). Cercle vide : début, plein : fin. Orange : recul")
    return fig


def tabac_decalage():
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    for sexe, c, m in (("Femmes", BLEU, "o"), ("Hommes", ORANGE, "s")):
        d = lire(f"12_tabac_poumon_{sexe.lower()}")
        ax.plot(d["decalage_ans"], d["correlation"], color=c, lw=2, marker=m, ms=8, mec="white", label=sexe)
        if sexe == "Femmes":
            ax.fill_between(d["decalage_ans"], d["ic_bas"], d["ic_haut"], color=c, alpha=.1, lw=0, label="Femmes, intervalle à 95 %")
    ax.axhline(0, color=GRIS, lw=.8)
    ax.set_ylim(-.6, 1)
    ax.set_xticks(range(0, 33, 4))
    ax.set_xlabel("Années écoulées entre la mesure du tabagisme et celle de la mortalité (autour de 2012)")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ",").replace("-", "−"))
    ax.grid(axis="y", color=GRILLE, lw=.8)
    ax.legend(frameon=False, loc="lower right")
    habiller(ax, "Chez les femmes, la mortalité suit le tabagisme d'il y a 30 ans",
             "Corrélation entre pays : tabagisme quotidien et mortalité par cancer du poumon")
    ax.title.set_fontsize(12)
    return fig


def prevision():
    p = lire("11_prevision_france")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, sexe, c in zip(axes, ("Femmes", "Hommes"), (BLEU, BLEU)):
        s, f = serie("poumon", sexe)["France"].dropna().loc[1990:], p[p["sexe"] == sexe]
        ax.plot(s.index, s, color=c, lw=2, label="Observé")
        ax.plot([s.index[-1], *f["annee"]], [s.iloc[-1], *f["prevision"]], color=ORANGE, lw=2, ls="--", label="Prévu")
        ax.fill_between([s.index[-1], *f["annee"]], [s.iloc[-1], *f["borne_basse"]], [s.iloc[-1], *f["borne_haute"]], color=ORANGE, alpha=.18, lw=0, label="Intervalle à 80 %")
        ax.set_ylim(0, 20 if sexe == "Femmes" else 60)
        ax.set_yticks(range(0, 21, 5) if sexe == "Femmes" else range(0, 61, 10))
        ax.grid(axis="y", color=GRILLE, lw=.8)
        ax.tick_params(length=0)
        ax.text(0, 1.03, f"{sexe} : décès pour 100 000, France", transform=ax.transAxes, color=GRIS)
    axes[1].legend(frameon=False, loc="lower left")
    axes[0].set_title("Sans changement de tendance, la hausse se poursuivait chez les femmes", pad=26)
    return fig


FIGURES = {"01_cancer_poumon": poumon, "02_rangs_france": rangs, "03_tabac_decalage": tabac_decalage, "04_prevision": prevision}

if __name__ == "__main__":
    C.FIGURES.mkdir(parents=True, exist_ok=True)
    for nom, f in FIGURES.items():
        fig = f()
        fig.savefig(C.FIGURES / f"{nom}.png", bbox_inches="tight", facecolor="white")
        plt.close(fig)
