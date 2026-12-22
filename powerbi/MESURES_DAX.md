# Mesures DAX

**Modélisation > Nouvelle mesure**, une à la fois. Si Power BI refuse les virgules, remplacer `,` par `;`.

Les indicateurs ont des unités différentes : chaque visuel doit filtrer **un seul** `indicateur` et **un seul** `sexe`.

```DAX
Valeur moyenne = AVERAGE ( mesures[valeur] )
```
```DAX
Valeur France = CALCULATE ( [Valeur moyenne], REMOVEFILTERS ( dim_pays ), dim_pays[pays] = "France" )
```
```DAX
Médiane des pays = MEDIANX ( ALL ( dim_pays[pays] ), [Valeur moyenne] )
```
```DAX
Écart à la médiane = [Valeur France] - [Médiane des pays]
```
```DAX
Dernière année commune =
VAR annees =
    ADDCOLUMNS ( ALL ( mesures[annee] ), "@n", CALCULATE ( DISTINCTCOUNT ( mesures[pays] ), REMOVEFILTERS ( dim_pays ) ) )
VAR maxi = MAXX ( annees, [@n] )
RETURN MAXX ( FILTER ( annees, [@n] = maxi ), mesures[annee] )
```
```DAX
Valeur à la dernière année commune =
VAR a = [Dernière année commune]
RETURN CALCULATE ( [Valeur moyenne], mesures[annee] = a )
```
```DAX
Rang France à la fin = MAX ( position_france[rang_fin] )
```
```DAX
Évolution du rang = MAX ( position_france[rang_fin] ) - MAX ( position_france[rang_debut] )
```
