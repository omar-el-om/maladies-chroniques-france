"""Charge les données, exécute les scripts SQL, exporte les analyses : python src/construire_base.py"""
import re
import sqlite3
import pandas as pd
import config as C


def requetes(texte):
    blocs = re.split(r"^-- @(\w+).*$", texte, flags=re.M)
    return dict(zip(blocs[1::2], blocs[2::2]))


def main():
    C.PROCESSED.mkdir(parents=True, exist_ok=True)
    C.BASE.unlink(missing_ok=True)
    con = sqlite3.connect(C.BASE)
    pd.read_csv(C.RAW / "indicateurs_sante_europe.csv", dtype=str).to_sql("src_mesures", con, index=False)
    con.executescript((C.SQL / "01_schema.sql").read_text(encoding="utf-8"))
    con.executemany("INSERT INTO dim_pays VALUES (?, ?)", [(fr, en) for en, fr in C.PAYS.items()])
    con.executemany("INSERT INTO dim_indicateur VALUES (?, ?, ?, ?)", [(k, *v) for k, v in C.LIBELLES.items()])
    con.executescript((C.SQL / "02_transformation.sql").read_text(encoding="utf-8"))
    t = pd.read_sql((C.SQL / "03_controles.sql").read_text(encoding="utf-8"), con)
    print(t.to_string(index=False))
    if (t["valeur"] != t["attendu"]).any():
        raise SystemExit("Un contrôle a échoué.")
    for nom, sql in requetes((C.SQL / "04_analyses.sql").read_text(encoding="utf-8")).items():
        pd.read_sql(sql, con).to_csv(C.PROCESSED / f"{nom}.csv", index=False)
    con.commit()
    con.close()


if __name__ == "__main__":
    main()
