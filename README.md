# 🏥 Maladies chroniques et facteurs de risque : la France face à 16 pays d'Europe

**Sur quels sujets la France progresse-t-elle, et sur lesquels décroche-t-elle ?**

`SQL` · `Python` · `Power BI` · `Séries temporelles` · `Santé publique`

17 pays · 8 256 mesures · données de l'OMS, de NCD-RisC, de l'IHME, de l'OCDE et de l'étude CONCORD-2

> **Période :** les séries s'arrêtent entre 2009 et 2016 pour la France, selon l'indicateur. Ce projet décrit des tendances longues, pas la situation actuelle.

## L'essentiel

1. **Alerte : le cancer du poumon chez les femmes.** La mortalité, à âge comparable, a été multipliée par 2,4 entre 1990 et 2015. Chez les hommes, elle a baissé de 21 %.
2. **Le tabagisme des Françaises a augmenté** de 16,9 % à 23,7 % entre 1980 et 2012. La France est passée du 2e au 14e rang sur 17.
3. **Une amélioration peut cacher un décrochage.** La mortalité des hommes par cancer du poumon baisse, mais moins vite qu'ailleurs : la France passe du 6e au 14e rang.
4. **Des points forts :** 4e pour l'espérance de vie en bonne santé, 1re sur 15 pour la survie au cancer du sein.

![Mortalité par cancer du poumon](reports/figures/01_cancer_poumon.png)

**Priorité suggérée :** renforcer la prévention du tabac auprès des femmes. Les effets sur la mortalité se verraient surtout après plusieurs décennies.

## Le tableau de bord Power BI

![Tableau de bord Power BI : maladies chroniques](reports/figures/tableau_de_bord.png)

Fichier à télécharger : [`Maladies_chroniques.pbix`](powerbi/Maladies_chroniques.pbix). Les mesures sont expliquées dans [`MESURES_DAX.md`](powerbi/MESURES_DAX.md).

## Analyse

### La position de la France
![Évolution du rang de la France](reports/figures/02_rangs_france.png)

### Le tabac et son effet retardé
![Corrélation selon le décalage](reports/figures/03_tabac_decalage.png)

Chez les femmes, la mortalité d'un pays n'est pas liée au tabagisme du moment (corrélation de −0,06), mais elle l'est fortement au tabagisme mesuré 32 ans plus tôt (0,81 ; intervalle à 95 % : 0,53 à 0,95). C'est une corrélation entre 17 pays : elle est cohérente avec les connaissances médicales, mais ne prouve pas à elle seule une cause.

### Deux idées reçues mises à l'épreuve
- **« Plus d'obésité, donc plus d'hypertension » :** entre 1975 et 2014, l'obésité augmente et l'hypertension recule dans les 17 pays.
- **« Dépenser plus, c'est vivre mieux » :** en 2015, l'Espagne est 15e en dépenses de santé et 1re en espérance de vie en bonne santé. La France est 11e et 4e.

### Prévision à cinq ans
![Prévision de la mortalité](reports/figures/04_prevision.png)

| Méthode, erreur absolue moyenne sur 17 pays | Femmes | Hommes |
|---|---|---|
| Valeur constante | 1,07 | 2,97 |
| Tendance sur 10 ans | 0,91 | 1,66 |
| **Holt amorti (retenu)** | **0,84** | **1,55** |

Erreurs en décès pour 100 000. L'intervalle à 80 % a contenu 80 % des valeurs réelles chez les femmes et 79 % chez les hommes, sur des pays non utilisés pour le construire. La prévision (2017-2021) illustre la méthode : les chiffres publiés depuis doivent être préférés.

## Méthode

1. **Collecte :** huit jeux de données ramenés à un format unique : pays, année, indicateur, sexe, valeur.
2. **SQL :** modèle relationnel, six contrôles bloquants, neuf analyses (rangs, médianes, moyennes mobiles, auto-jointures).
3. **Comparaison équitable :** les rangs ne sont calculés que sur les années où tous les pays suivis sont présents.
4. **Python :** corrélation décalée avec intervalles bootstrap, prévision validée par origine glissante.
5. **Tests :** les rangs et médianes calculés en SQL sont recalculés avec pandas.

```
├── data/raw/          Séries des 17 pays, avec leur source
├── data/processed/    Résultats des requêtes et des modèles
├── sql/               Schéma, transformation, contrôles, analyses
├── notebooks/         Analyse complète commentée
├── src/               Base, prévision, graphiques, source Power BI
├── powerbi/           Tableau de bord, données, mesures DAX
├── reports/figures/   Graphiques
└── tests/             Tests automatiques
```

## Reproduire le projet

```bash
pip install -r requirements.txt
python src/construire_base.py
python src/prevision.py
python src/graphiques.py
python src/powerbi.py
pytest
```

## Limites

- **Données anciennes :** les séries françaises s'arrêtent entre 2009 et 2016.
- **Estimations :** hypertension, obésité, tabagisme et espérance de vie en bonne santé sont des estimations de modèles, pas des mesures directes. Un écart d'un ou deux rangs n'est pas significatif.
- **Niveau national :** aucune conclusion sur les régions ni sur les personnes.
- **Suite prévue :** ajouter les données départementales de l'[Assurance Maladie](https://data.ameli.fr/explore/dataset/effectifs/information/).

## Sources

Séries mises en forme par [Our World in Data](https://github.com/owid/owid-datasets) à partir de :

| Indicateur | Source d'origine |
|---|---|
| Mortalité par cancer du poumon | OMS, WHO Mortality Database (2022) |
| Hypertension, obésité | NCD Risk Factor Collaboration (2017) |
| Tabagisme | IHME, Global Smoking Prevalence (2012) |
| Espérance de vie, en bonne santé, incapacité | IHME, Global Burden of Disease 2016 |
| Dépenses de santé | OCDE (2017) |
| Survie au cancer | Allemani et al., CONCORD-2, *The Lancet* (2015) |
