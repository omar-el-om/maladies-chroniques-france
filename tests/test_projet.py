import sqlite3
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import config as C
import construire_base
from prevision import METHODES, serie_continue


@pytest.fixture(scope="module", autouse=True)
def base():
    construire_base.main()  # s'arrête si un contrôle SQL échoue


def test_rangs_et_medianes_recalcules_avec_pandas():
    """Le SQL et pandas doivent donner le même rang et la même médiane."""
    with sqlite3.connect(C.BASE) as con:
        m = pd.read_sql("SELECT * FROM mesures", con)
    for r in pd.read_csv(C.PROCESSED / "02_position_france.csv").itertuples():
        sens = C.LIBELLES[r.indicateur][2] or 1
        x = m[(m["indicateur"] == r.indicateur) & (m["sexe"] == r.sexe) & (m["annee"] == r.fin)].set_index("pays")["valeur"]
        assert len(x) == r.nb_pays
        assert (sens * x).rank(ascending=False, method="min")["France"] == r.rang_fin
        assert x.median() == pytest.approx(r.mediane_fin)


def test_valeurs_manquantes_non_converties_en_zero():
    with sqlite3.connect(C.BASE) as con:
        assert con.execute("SELECT COUNT(*) FROM mesures WHERE valeur <= 0").fetchone()[0] == 0


def test_serie_continue():
    s = pd.Series([1, 2, 3, 4, 5.0], index=[2000, 2001, 2003, 2004, 2005])
    assert serie_continue(s).index.tolist() == [2003, 2004, 2005]


def test_methodes_de_prevision():
    y = np.arange(30.0)
    assert METHODES["Constante"](y, 3).tolist() == [29, 29, 29]
    assert np.allclose(METHODES["Tendance 10 ans"](y, 3), [30, 31, 32])
