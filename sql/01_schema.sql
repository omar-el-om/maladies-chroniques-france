-- SQLite 3.25 ou plus récent. Format long : une ligne = un pays, une année, un indicateur, un sexe.
DROP TABLE IF EXISTS mesures;
DROP TABLE IF EXISTS dim_indicateur;
DROP TABLE IF EXISTS dim_pays;

CREATE TABLE dim_pays (
    pays        TEXT PRIMARY KEY,
    pays_source TEXT NOT NULL UNIQUE
);
CREATE TABLE dim_indicateur (
    indicateur TEXT PRIMARY KEY,
    libelle    TEXT NOT NULL,
    unite      TEXT NOT NULL,
    sens       INTEGER NOT NULL CHECK (sens IN (-1, 0, 1))   -- 1 : une hausse est favorable ; -1 : défavorable ; 0 : neutre
);
CREATE TABLE mesures (
    pays       TEXT NOT NULL REFERENCES dim_pays (pays),
    annee      INTEGER NOT NULL,
    indicateur TEXT NOT NULL REFERENCES dim_indicateur (indicateur),
    sexe       TEXT NOT NULL CHECK (sexe IN ('Femmes', 'Hommes', 'Ensemble')),
    valeur     REAL NOT NULL CHECK (valeur > 0),
    PRIMARY KEY (indicateur, sexe, pays, annee)
);
