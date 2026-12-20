# Crédit Retail Maroc

[**Accéder au simulateur en ligne →**](https://nasjoun.github.io/credit-retail/) · [**Tableau de bord**](https://nasjoun.github.io/credit-retail/#performance) · [Analyse complète](Analyse.ipynb) · [Code d’entraînement](entrainer.py)

Ce projet de Master Finance digitale et IA étudie le risque d’impayé à douze mois sur **1 500 demandes de crédit synthétiques**. Une régression logistique estime la probabilité de défaut de chaque profil. Le simulateur traduit cette estimation en avis commercial et affiche les tranches retenues pour chaque variable.

## Exemple de simulation

Pour le profil « Intermédiaire », le modèle estime une probabilité d’impayé de **11,91 %**. L’avis proposé est une **étude manuelle**. Si le salaire mensuel passe de 16 000 à 26 000 DH, toutes les autres caractéristiques restant identiques, la probabilité estimée tombe à **1,42 %**. Ce changement illustre l’effet du découpage en tranches dans le modèle. Il ne démontre pas de lien causal.

## Résultats sur les 450 dossiers de test

| Probabilité estimée | Avis simulé | Dossiers | Impayés | Taux observé |
|---|---|---:|---:|---:|
| Moins de 5 % | Favorable | 265 | 2 | 0,75 % |
| De 5 % inclus à 20 % exclus | Étude manuelle | 121 | 16 | 13,22 % |
| 20 % ou plus | Défavorable | 64 | 31 | 48,44 % |
| **Ensemble** | | **450** | **49** | **10,89 %** |

La fréquence des impayés augmente avec le niveau de risque estimé. Le modèle sous-estime toutefois le taux global de **1,23 point**. La probabilité moyenne prédite atteint 9,66 %, contre 10,89 % observés.

### Détection du défaut à deux seuils

Le [tableau de bord interactif](https://nasjoun.github.io/credit-retail/#performance) compare les matrices de confusion, affiche la courbe ROC et détaille les impayés par avis commercial. Changer le seuil d’analyse ne modifie pas le simulateur.

| Indicateur | Seuil de 20 % | Seuil de 50 % |
|---|---:|---:|
| Défauts détectés / 49 | 31 | 13 |
| Fausses alertes / 401 | 33 | 1 |
| Précision | 48,44 % | 92,86 % |
| Rappel | 63,27 % | 26,53 % |
| Spécificité | 91,77 % | 99,75 % |
| Score F1 | 54,87 % | 41,27 % |
| Exactitude | 88,67 % | 91,78 % |
| Exactitude équilibrée | 77,52 % | 63,14 % |
| Valeur prédictive négative | 95,34 % | 91,74 % |
| Taux de faux positifs | 8,23 % | 0,25 % |
| Taux de faux négatifs | 36,73 % | 73,47 % |

Passer de 50 % à 20 % permet de détecter **18 impayés supplémentaires** et entraîne **32 fausses alertes supplémentaires**. Les avis intermédiaires restent sous le seuil de 20 %. Les données ne permettent pas de chiffrer le coût de cet arbitrage.

Sur l’ensemble du test, l’**AUC ROC atteint 0,9210**, la précision moyenne (AP) **65,79 %** et le score de Brier **0,0618**. Ces trois mesures sont indépendantes du seuil sélectionné.

[Graphiques et calculs dans le notebook](Analyse.ipynb) · [Indicateurs au format CSV](indicateurs.csv)

## Méthode

- **Échantillonnage.** Une partition stratifiée réserve 1 050 dossiers à l’apprentissage et 450 au test (`random_state=42`).
- **Sélection.** Sur l’échantillon d’apprentissage, les taux de défaut sont comparés entre tranches comptant au moins 30 dossiers. Le seuil descriptif de 8 points d’écart retient sept variables sur huit. L’âge est écarté avec un écart de 2,34 points.
- **Classification.** Le salaire, l’endettement, la note Creditinfo, les retards, les rejets de prélèvement, le solde moyen et l’ancienneté professionnelle sont regroupés en classes puis encodés en indicateurs binaires. La régression logistique estime la probabilité de la classe `Defaut_12M = 1`.

### Pourquoi huit candidates sur vingt ?

Le formulaire initial couvre le revenu et l’âge du cas pédagogique, la capacité de remboursement (endettement, solde), la stabilité professionnelle et les antécédents de paiement (note externe, retards et rejets). Ce périmètre de démonstration est un choix de conception. Il ne résulte pas d’un classement des vingt IV.

L’[audit des 20 variables](audit_20.csv) documente les tranches, les tests et les motifs d’exclusion. Sur les huit candidates, l’ancienneté a une p ajustée de 0,0479. Avec Bonferroni sur les vingt variables, elle passe à 0,1197. Son maintien tient au critère descriptif des huit points. L’épargne, les crédits externes, le statut professionnel et les incidents de chèques restent associés au défaut après correction sur vingt tests. L’IV dépend du découpage choisi.

### Vérifications statistiques sur les 1 050 dossiers d’apprentissage

Le seuil de 8 points est un choix descriptif. Trois contrôles complémentaires étayent la sélection, sans réentraîner le modèle sur le test.

- **WoE et IV.** Le poids de preuve d’une tranche vaut ln(part des dossiers sains / part des défauts), avec ajout de 0,5 par cellule avant normalisation. L’IV additionne les écarts de parts pondérés par ces poids. Le salaire atteint 1,1561 et l’âge 0,0082. La tranche salariale vide est exclue. Ces poids servent au diagnostic, le modèle conserve ses indicateurs binaires.
- **χ² de Pearson.** Sur les effectifs bruts, les sept variables retenues ont une valeur p ajustée inférieure à 0,05 après correction de Bonferroni sur huit tests. L’ancienneté est à la limite (0,0479). L’âge ne présente pas d’association détectable (p brute = 0,6938).
- **Corrélations de Spearman.** Sur les huit variables brutes, le maximum de |ρ| atteint 0,0825 (âge et note Creditinfo). De faibles corrélations par paires n’excluent pas toute redondance.

[Classes et WoE](classes.csv) · [Tests et IV](selection.csv) · [Corrélations](correlations.csv)

### Stabilité sur les 1 050 dossiers d’apprentissage

Dans chaque [pli stratifié](validation_5_plis.csv), la sélection par écart de taux, l’encodage et l’ajustement sont refaits sur 840 observations, puis évalués sur 210. Les bornes sont fixes. Les six variables autres que l’âge et l’ancienneté passent le critère dans les cinq plis. L’âge n’est jamais retenu, l’ancienneté l’est trois fois.

| Procédure | AUC moyenne | Écart-type entre plis |
|---|---:|---:|
| Sélection parmi les huit candidates | 0,8838 | 0,0248 |
| Même sélection et quatre variables supplémentaires | 0,9217 | 0,0160 |

L’ajout conjoint de l’épargne, des crédits externes, du statut professionnel et des incidents de chèques améliore les cinq résultats. Ces quatre variables sont issues d’une analyse antérieure du même portefeuille. Le gain de 0,0379 reste exploratoire et doit être confirmé sur de nouvelles données. Le modèle en ligne conserve ses sept entrées et son AUC de test de 0,9210 sur les 450 dossiers réservés. Les deux AUC proches concernent des protocoles différents.

### De la probabilité aux points

Avec une colonne par classe, **z = β₀ + Σ βⱼXⱼ = ln(PD / (1 − PD))** et **PD = 1 / (1 + exp(−z))**. Le rapport des cotes entre deux tranches vaut exp(β₂ − β₁), toutes choses égales par ailleurs. Passer de 16 000 à 26 000 DH multiplie les cotes de défaut par 0,1063.

La [grille de points](scorecard.csv) additionne une base de 632,7761 points et les contributions des sept tranches actives. **Score = 600 − (20 / ln 2) × z**. Un gain de 20 points divise les cotes de défaut par deux. Le profil intermédiaire obtient **657,73 points** et une perte attendue illustrative de **2 858,60 DH**. La PD non arrondie reste décisive.

### Pourquoi 5 % et 20 % ?

Ces seuils préexistants sont illustrés a posteriori par un scénario simplifié. Pour une exposition (EAD) de 60 000 DH et une perte en cas de défaut (LGD) de 40 %, le coût attendu d’une acceptation vaut **EL = PD × LGD × EAD**. Un refus sacrifie (1 − PD) × 1 500 DH de marge. Une revue supposée parfaite coûte 1 200 DH. L’acceptation atteint ce coût à 5 %, le refus à 20 %. Aux égalités, la règle choisit la revue puis l’avis défavorable. Ces hypothèses fictives ne constituent pas une optimisation économique. Les coûts réels, la capacité de revue et la tolérance au risque changeraient la politique.

## Fonctionnement et limites

Le [simulateur](docs/index.html) utilise les [coefficients exportés](docs/modele.js) par Python. Le [calcul JavaScript](docs/calcul.js) s’exécute dans le navigateur, sans transmission ni enregistrement des saisies. GitHub Pages héberge l’interface statique.

Aucun dossier d’apprentissage ne présente un salaire inférieur à 4 000 DH. Dans ce cas, le simulateur propose un examen manuel sans calculer de probabilité.

> Cette démonstration universitaire utilise des données fictives et des seuils illustratifs. Elle ne convient pas à une décision réelle d’octroi de crédit.

## Reproductibilité

Environnement de référence sous Python 3.12, avec le [jeu de données synthétiques](credit_scoring_data_maroc.csv) fourni dans le dépôt.

```bash
python -m pip install -r requirements.txt
python evaluation.py
```

Le [script d’évaluation](evaluation.py) exécute l’entraînement, vérifie les probabilités exportées et génère les trois graphiques PNG, le fichier CSV des indicateurs et les [statistiques agrégées du tableau de bord](docs/performance.js). Le notebook contient également les graphiques et leurs interprétations.
