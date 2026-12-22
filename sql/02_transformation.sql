-- L'OCDE note les valeurs manquantes « .. » : on les écarte au lieu de les convertir en zéro.
INSERT INTO mesures (pays, annee, indicateur, sexe, valeur)
SELECT p.pays, CAST(s.annee AS INTEGER), s.indicateur, s.sexe, CAST(s.valeur AS REAL)
FROM src_mesures s JOIN dim_pays p ON p.pays_source = s.pays
WHERE s.valeur <> '..';
