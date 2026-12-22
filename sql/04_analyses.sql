-- Neuf questions. Chaque bloc « -- @nom » est exporté dans data/processed/nom.csv.

-- @01_couverture : Quelles années peut-on comparer sans trou ?
SELECT indicateur, sexe, COUNT(*) AS mesures, COUNT(DISTINCT pays) AS pays, MIN(annee) AS debut, MAX(annee) AS fin
FROM mesures GROUP BY indicateur, sexe;

-- @02_position_france : Où se situe la France, au début et à la fin de chaque série ?
-- Rang 1 = meilleure situation. On ne garde que les années où tous les pays suivis sont présents.
WITH complet AS (
    SELECT indicateur, sexe, annee, COUNT(*) AS n,
           MAX(COUNT(*)) OVER (PARTITION BY indicateur, sexe) AS n_max
    FROM mesures GROUP BY indicateur, sexe, annee
),
bornes AS (
    SELECT indicateur, sexe, MIN(annee) AS debut, MAX(annee) AS fin FROM complet WHERE n = n_max GROUP BY indicateur, sexe
),
classe AS (
    SELECT m.*, i.libelle, i.unite, i.sens, b.debut, b.fin,
           RANK() OVER (PARTITION BY m.indicateur, m.sexe, m.annee ORDER BY -m.valeur * CASE i.sens WHEN 0 THEN 1 ELSE i.sens END) AS rang,
           COUNT(*) OVER (PARTITION BY m.indicateur, m.sexe, m.annee) AS nb_pays,
           ROW_NUMBER() OVER (PARTITION BY m.indicateur, m.sexe, m.annee ORDER BY m.valeur) AS pos
    FROM mesures m JOIN bornes b ON b.indicateur = m.indicateur AND b.sexe = m.sexe AND m.annee IN (b.debut, b.fin)
    JOIN dim_indicateur i ON i.indicateur = m.indicateur
),
mediane AS (
    SELECT indicateur, sexe, annee, AVG(valeur) AS mediane FROM classe
    WHERE pos IN ((nb_pays + 1) / 2, (nb_pays + 2) / 2) GROUP BY indicateur, sexe, annee
)
SELECT c.indicateur, c.libelle, c.unite, c.sexe, c.debut, c.fin, c.nb_pays,
       MAX(CASE WHEN c.annee = c.debut THEN c.valeur END) AS france_debut, MAX(CASE WHEN c.annee = c.fin THEN c.valeur END) AS france_fin,
       MAX(CASE WHEN c.annee = c.debut THEN m.mediane END) AS mediane_debut, MAX(CASE WHEN c.annee = c.fin THEN m.mediane END) AS mediane_fin,
       MAX(CASE WHEN c.annee = c.debut THEN c.rang END) AS rang_debut, MAX(CASE WHEN c.annee = c.fin THEN c.rang END) AS rang_fin
FROM classe c JOIN mediane m USING (indicateur, sexe, annee)
WHERE c.pays = 'France' GROUP BY c.indicateur, c.sexe ORDER BY c.indicateur, c.sexe;

-- @03_pic_poumon : Le cancer du poumon recule-t-il ? Année du maximum, sur une moyenne de trois ans
WITH lisse AS (
    SELECT pays, sexe, annee, AVG(valeur) OVER w AS valeur, COUNT(*) OVER w AS n
    FROM mesures WHERE indicateur = 'poumon'
    WINDOW w AS (PARTITION BY pays, sexe ORDER BY annee RANGE BETWEEN 1 PRECEDING AND 1 FOLLOWING)
),
pic AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY pays, sexe ORDER BY valeur DESC) AS r,
           MAX(annee) OVER (PARTITION BY pays, sexe) AS derniere,
           LAST_VALUE(valeur) OVER (PARTITION BY pays, sexe ORDER BY annee ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS valeur_fin
    FROM lisse WHERE n = 3
)
SELECT pays, sexe, annee AS annee_pic, ROUND(valeur, 2) AS valeur_pic, derniere AS derniere_annee, ROUND(valeur_fin, 2) AS valeur_fin,
       valeur_fin / valeur - 1 AS evolution_depuis_pic, derniere - annee <= 2 AS encore_au_plus_haut
FROM pic WHERE r = 1 ORDER BY sexe, annee_pic DESC;

-- @04_ecart_femmes_hommes : L'écart entre hommes et femmes se réduit-il ?
SELECT f.pays, f.annee, f.valeur AS femmes, h.valeur AS hommes, h.valeur / f.valeur AS ratio_hommes_femmes
FROM mesures f JOIN mesures h ON h.pays = f.pays AND h.annee = f.annee AND h.indicateur = f.indicateur AND h.sexe = 'Hommes'
WHERE f.indicateur = 'poumon' AND f.sexe = 'Femmes' ORDER BY f.pays, f.annee;

-- @05_obesite_hypertension : L'obésité monte. L'hypertension suit-elle ?
SELECT o1.pays, o1.sexe, o1.valeur - o0.valeur AS evolution_obesite, h1.valeur - h0.valeur AS evolution_hypertension
FROM mesures o1
JOIN mesures o0 ON o0.pays = o1.pays AND o0.sexe = o1.sexe AND o0.indicateur = 'obesite' AND o0.annee = 1975
JOIN mesures h1 ON h1.pays = o1.pays AND h1.sexe = o1.sexe AND h1.indicateur = 'hypertension' AND h1.annee = 2014
JOIN mesures h0 ON h0.pays = o1.pays AND h0.sexe = o1.sexe AND h0.indicateur = 'hypertension' AND h0.annee = 1975
WHERE o1.indicateur = 'obesite' AND o1.annee = 2014 ORDER BY o1.sexe, evolution_obesite DESC;

-- @06_vie_et_incapacite : Vit-on plus longtemps en bonne santé, ou plus longtemps malade ?
SELECT e1.pays, e1.valeur - e0.valeur AS gain_esperance, b1.valeur - b0.valeur AS gain_bonne_sante,
       (b1.valeur - b0.valeur) / (e1.valeur - e0.valeur) AS part_en_bonne_sante, e1.valeur - b1.valeur AS annees_incapacite_2016
FROM mesures e1
JOIN mesures e0 ON e0.pays = e1.pays AND e0.indicateur = 'esperance' AND e0.annee = 1990
JOIN mesures b1 ON b1.pays = e1.pays AND b1.indicateur = 'bonne_sante' AND b1.annee = 2016
JOIN mesures b0 ON b0.pays = e1.pays AND b0.indicateur = 'bonne_sante' AND b0.annee = 1990
WHERE e1.indicateur = 'esperance' AND e1.annee = 2016 ORDER BY gain_esperance DESC;

-- @07_depense_et_sante : Les pays qui dépensent plus vivent-ils plus longtemps en bonne santé ? (2015)
SELECT d.pays, d.valeur AS depense, b.valeur AS bonne_sante, RANK() OVER (ORDER BY d.valeur DESC) AS rang_depense,
       RANK() OVER (ORDER BY b.valeur DESC) AS rang_bonne_sante
FROM mesures d JOIN mesures b ON b.pays = d.pays AND b.annee = d.annee AND b.indicateur = 'bonne_sante'
WHERE d.indicateur = 'depense' AND d.annee = 2015 ORDER BY rang_bonne_sante;

-- @08_survie_cancer : La survie à cinq ans progresse-t-elle ? (moins de pays au début qu'à la fin)
SELECT i.libelle, m.annee, MAX(CASE WHEN pays = 'France' THEN valeur END) AS france, AVG(valeur) AS moyenne, COUNT(*) AS pays
FROM mesures m JOIN dim_indicateur i USING (indicateur) WHERE m.indicateur LIKE 'survie%' GROUP BY i.libelle, m.annee;

-- @09_tabac : Comment le tabagisme quotidien a-t-il évolué, chez les hommes et les femmes ?
SELECT a.pays, a.sexe, a.valeur AS tabac_1980, b.valeur AS tabac_2012, b.valeur - a.valeur AS evolution
FROM mesures a JOIN mesures b ON b.pays = a.pays AND b.sexe = a.sexe AND b.indicateur = 'tabac' AND b.annee = 2012
WHERE a.indicateur = 'tabac' AND a.annee = 1980 ORDER BY a.sexe, evolution DESC;
