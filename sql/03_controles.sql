SELECT 'Lignes sources' AS controle, (SELECT COUNT(*) FROM src_mesures) AS valeur, 8337 AS attendu
UNION ALL SELECT 'Valeurs manquantes « .. »', (SELECT COUNT(*) FROM src_mesures WHERE valeur = '..'), 81
UNION ALL SELECT 'Lignes chargées', (SELECT COUNT(*) FROM mesures), 8256
UNION ALL SELECT 'Pays', (SELECT COUNT(DISTINCT pays) FROM mesures), 17
UNION ALL SELECT 'Pourcentages hors de 0 à 100',
    (SELECT COUNT(*) FROM mesures JOIN dim_indicateur USING (indicateur) WHERE unite LIKE '\%%' ESCAPE '\' AND valeur NOT BETWEEN 0 AND 100), 0
UNION ALL SELECT 'Vie en bonne santé supérieure à l''espérance de vie',
    (SELECT COUNT(*) FROM mesures b JOIN mesures e ON e.pays = b.pays AND e.annee = b.annee
     WHERE b.indicateur = 'bonne_sante' AND e.indicateur = 'esperance' AND b.valeur > e.valeur), 0;
