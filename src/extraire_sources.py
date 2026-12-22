"""Extrait les 17 pays étudiés des jeux publiés par Our World in Data. À lancer une seule fois.

git clone https://github.com/owid/owid-datasets
python src/extraire_sources.py chemin/vers/owid-datasets"""
import io
import subprocess
import sys
import pandas as pd
import config as C

if __name__ == "__main__":
    morceaux, cache = [], {}
    for code, jeu, colonne, sexe, mult in C.SERIES:
        if jeu not in cache:
            brut = subprocess.run(["git", "-C", sys.argv[1], "show", f"HEAD:datasets/{jeu}/{jeu}.csv"], capture_output=True, check=True).stdout
            cache[jeu] = pd.read_csv(io.BytesIO(brut))
        d = cache[jeu]
        d = d[d["Entity"].isin(C.PAYS)]
        morceaux.append(pd.DataFrame({"pays": d["Entity"], "annee": d["Year"], "indicateur": code, "sexe": sexe,
                                      "valeur": (d[colonne] * mult).round(4), "source": jeu.strip()}))
    r = pd.concat(morceaux)
    r.to_csv(C.RAW / "indicateurs_sante_europe.csv", index=False)
    print(r.groupby(["indicateur", "sexe"]).agg(lignes=("valeur", "size"), pays=("pays", "nunique"), debut=("annee", "min"), fin=("annee", "max")))
