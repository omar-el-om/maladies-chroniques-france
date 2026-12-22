from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
RAW, PROCESSED, SQL = RACINE / "data" / "raw", RACINE / "data" / "processed", RACINE / "sql"
FIGURES, BASE = RACINE / "reports" / "figures", RACINE / "data" / "sante.db"
GRAINE = 2026

# Europe de l'Ouest : pays au niveau de vie comparable (UE à 15, Norvège et Suisse)
PAYS = {"France": "France", "Germany": "Allemagne", "Italy": "Italie", "Spain": "Espagne", "United Kingdom": "Royaume-Uni",
        "Belgium": "Belgique", "Netherlands": "Pays-Bas", "Luxembourg": "Luxembourg", "Switzerland": "Suisse", "Austria": "Autriche",
        "Portugal": "Portugal", "Ireland": "Irlande", "Denmark": "Danemark", "Sweden": "Suède", "Norway": "Norvège",
        "Finland": "Finlande", "Greece": "Grèce"}

# code : (jeu Our World in Data, colonne, sexe, multiplicateur, libellé, unité, +1 si une hausse est favorable sinon -1)
_POUMON = "Lung cancer mortality rates (per 100,000) (2022)"
_TENSION = "Raised Blood Pressure Prevalence - NCD RisC (2017)"
_POIDS = "Prevalence of weight categories in {} - NCDRisC (2017)"
_TABAC = "Smoking prevalence and cigarette consumption (IHME, GHDx (2012))"
_VIE = "Healthy Life Expectancy - IHME"
_SURVIE = "Five year cancer survival rates - Allemani et al. "
_L = {"poumon": ("Mortalité par cancer du poumon", "décès pour 100 000", -1), "hypertension": ("Hypertension", "% des adultes", -1),
      "obesite": ("Obésité", "% des adultes", -1), "tabac": ("Tabagisme quotidien", "%", -1),
      "esperance": ("Espérance de vie", "années", 1), "bonne_sante": ("Espérance de vie en bonne santé", "années", 1),
      "incapacite": ("Années vécues avec une incapacité", "années", -1), "depense": ("Dépenses de santé par habitant", "dollars internationaux de 2010", 0),
      "survie_colon": ("Survie à 5 ans, cancer du côlon", "%", 1), "survie_sein": ("Survie à 5 ans, cancer du sein", "%", 1),
      "survie_poumon": ("Survie à 5 ans, cancer du poumon", "%", 1)}
SERIES = [
    ("poumon", _POUMON, "age-standardized_death_rate_per_100k_female", "Femmes", 1),
    ("poumon", _POUMON, "age-standardized_death_rate_per_100k_male", "Hommes", 1),
    ("hypertension", _TENSION, "Age-standardised raised blood pressure prevalence (female)", "Femmes", 100),
    ("hypertension", _TENSION, "Age-standardised raised blood pressure prevalence (male)", "Hommes", 100),
    ("obesite", _POIDS.format("females"), "Obese (NCDRisC (2017))", "Femmes", 1),
    ("obesite", _POIDS.format("males"), "Obese (NCDRisC (2017))", "Hommes", 1),
    ("tabac", _TABAC, "Daily smoking prevalence - female (IHME, GHDx (2012))", "Femmes", 1),
    ("tabac", _TABAC, "Daily smoking prevalence - male (IHME, GHDx (2012))", "Hommes", 1),
    ("esperance", _VIE, "Life Expectancy (IHME)", "Ensemble", 1),
    ("bonne_sante", _VIE, "Healthy Life Expectancy (IHME)", "Ensemble", 1),
    ("incapacite", _VIE, "Years Lived With Disability (IHME)", "Ensemble", 1),
    ("depense", "Health Expenditure and Financing - OECDstat (2017)", "Health Expenditure and Financing (per capita) (OECDstat (2017))", "Ensemble", 1),
    ("survie_colon", _SURVIE, "Colon", "Ensemble", 1),
    ("survie_sein", _SURVIE, "Breast", "Ensemble", 1),
    ("survie_poumon", _SURVIE, "Lung", "Ensemble", 1),
]
LIBELLES = _L
