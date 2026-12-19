# Crédit Retail Maroc

[**Accéder au simulateur en ligne →**](https://nasjoun.github.io/credit-retail/) · [Analyse complète](Analyse.ipynb) · [Code d’entraînement](entrainer.py)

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

## Méthode

- **Échantillonnage.** Une partition stratifiée réserve 1 050 dossiers à l’apprentissage et 450 au test (`random_state=42`).
- **Sélection.** Sur l’échantillon d’apprentissage, les taux de défaut sont comparés entre tranches comptant au moins 30 dossiers. Le seuil descriptif de 8 points d’écart retient sept variables sur huit. L’âge est écarté avec un écart de 2,34 points.
- **Classification.** Le salaire, l’endettement, la note Creditinfo, les retards, les rejets de prélèvement, le solde moyen et l’ancienneté professionnelle sont regroupés en classes puis encodés en indicateurs binaires. La régression logistique estime la probabilité de la classe `Defaut_12M = 1`.

## Fonctionnement et limites

Le [simulateur](docs/index.html) utilise les [coefficients exportés](docs/modele.js) par Python. Le [calcul JavaScript](docs/calcul.js) s’exécute dans le navigateur, sans transmission ni enregistrement des saisies. GitHub Pages héberge l’interface statique.

Aucun dossier d’apprentissage ne présente un salaire inférieur à 4 000 DH. Dans ce cas, le simulateur propose un examen manuel sans calculer de probabilité.

> Cette démonstration universitaire utilise des données fictives et des seuils illustratifs. Elle ne convient pas à une décision réelle d’octroi de crédit.

## Reproductibilité

Environnement de référence sous Python 3.12, avec le [jeu de données synthétiques](credit_scoring_data_maroc.csv) fourni dans le dépôt.

```bash
python -m pip install -r requirements.txt
python entrainer.py
```

Le script régénère le [tableau des taux par classe](classes.csv) et les paramètres du simulateur, puis vérifie les probabilités obtenues à partir des coefficients exportés.
