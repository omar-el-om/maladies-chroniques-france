"""Crée la source de données Power BI : python src/powerbi.py"""
import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.table import Table, TableStyleInfo
import config as C

if __name__ == "__main__":
    lire = lambda n: pd.read_csv(C.PROCESSED / f"{n}.csv")
    with sqlite3.connect(C.BASE) as con:
        mesures = pd.read_sql("SELECT * FROM mesures ORDER BY indicateur, sexe, pays, annee", con)
        indicateurs = pd.read_sql("SELECT * FROM dim_indicateur", con)
        pays = pd.read_sql("SELECT pays, pays = 'France' AS est_france FROM dim_pays ORDER BY pays", con)
    tables = {"mesures": mesures, "dim_indicateur": indicateurs, "dim_pays": pays, "position_france": lire("02_position_france"),
              "pic_poumon": lire("03_pic_poumon"), "prevision": lire("11_prevision_france"),
              "tabac_decalage": pd.concat([lire("12_tabac_poumon_femmes"), lire("12_tabac_poumon_hommes")])}
    wb = Workbook()
    wb.remove(wb.active)
    for nom, d in tables.items():
        ws = wb.create_sheet(nom)
        ws.append(list(d.columns))
        for r in d.itertuples(index=False):
            ws.append(list(r))
        t = Table(displayName=nom, ref=f"A1:{L(d.shape[1])}{len(d) + 1}")
        t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
        ws.add_table(t)
        for ligne in ws.iter_rows():
            for c in ligne:
                c.font = Font(name="Arial", size=10, bold=c.row == 1)
        for j in range(1, d.shape[1] + 1):
            ws.column_dimensions[L(j)].width = 20
    wb.save(C.RACINE / "powerbi" / "donnees_powerbi.xlsx")
