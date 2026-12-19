# Crédit Retail Maroc

**Simulateur de risque de crédit à 12 mois** · Master Finance digitale et IA

À partir de sept informations sur un demandeur fictif, l’application estime la probabilité d’un impayé dans les douze prochains mois. Elle affiche ensuite un avis commercial et les tranches utilisées par la régression logistique.

> Projet universitaire sur 1 500 dossiers synthétiques. Utilisez uniquement des profils fictifs. Les seuils illustrent une politique de décision simulée et ne constituent pas des règles bancaires.

## Essayer le simulateur

[Ouvrir le simulateur](https://nasjoun.github.io/credit-retail/) Pour une démonstration hors ligne, téléchargez le dépôt, décompressez-le et ouvrez `docs/index.html` dans un navigateur. Gardez les trois fichiers du dossier `docs` ensemble. Aucun serveur ni environnement Python n’est nécessaire pour la démo.

1. Choisissez **Profil intermédiaire**. L’écran affiche **11,91 %** et **Étude manuelle**.
2. Modifiez le salaire mensuel de 16 000 à 26 000 DH, puis cliquez sur **Calculer l’avis**. Observez le changement de tranche et de probabilité.
3. Choisissez **Salaire hors modèle**. Sous 4 000 DH, le jeu d’apprentissage ne contient aucun exemple. L’application demande une étude manuelle sans afficher de probabilité.

Les calculs s’effectuent dans le navigateur. L’application n’enregistre ni ne transmet les valeurs saisies.

## Du modèle à la décision

Le modèle apprend sur **1 050 dossiers**. Les **450 autres** servent à évaluer ses résultats. La séparation conserve la proportion de défauts dans chaque groupe, avec `random_state=42`.

Les seuils commerciaux s’appliquent à la probabilité avant arrondi. Le tableau compare les avis simulés aux impayés réellement présents dans les données de test.

| Probabilité estimée | Avis simulé | Dossiers | Impayés | Taux observé |
|---|---|---:|---:|---:|
| Moins de 5 % | Favorable | 265 | 2 | 0,75 % |
| De 5 % inclus à 20 % exclus | Étude manuelle | 121 | 16 | 13,22 % |
| 20 % ou plus | Défavorable | 64 | 31 | 48,44 % |
| **Ensemble** | | **450** | **49** | **10,89 %** |

La probabilité moyenne estimée atteint **9,66 %**, soit 1,23 point sous le taux observé. Parmi les 64 dossiers classés défavorables, 33 n’ont pas connu d’impayé. Un avis défavorable signale donc un risque élevé sans prédire avec certitude le comportement d’une personne.

## Comment les variables sont choisies

Pour chaque variable, on compare les taux de défaut des classes comptant au moins 30 dossiers d’apprentissage. On conserve la variable si l’écart entre le taux le plus élevé et le plus faible atteint 8 points de pourcentage. Ce critère descriptif est un choix pédagogique.

L’écart atteint 31,94 points pour le salaire et 2,34 points pour l’âge. Le formulaire retient le salaire, l’endettement, la note Creditinfo, les retards de paiement, les rejets de prélèvement, le solde moyen et l’ancienneté professionnelle.

Chaque classe devient un indicateur binaire. Python entraîne la régression logistique et exporte ses coefficients dans `docs/modele.js`. Le navigateur utilise ces coefficients pour calculer la probabilité de la classe `Defaut_12M = 1`.

## Reproduire les résultats

Pour la version complète du projet, utiliser Python 3.12 et exécuter depuis la racine du dépôt les commandes suivantes.

```bash
python -m pip install -r requirements.txt
python entrainer.py
```

Le script lit `credit_scoring_data_maroc.csv`, régénère `classes.csv` et `docs/modele.js`, puis vérifie les probabilités obtenues à partir des coefficients exportés. Le script facultatif `generer_dataset.py` remplace le CSV s’il est exécuté.

| Fichier | Contenu |
|---|---|
| `Analyse.ipynb` | Étapes de l’analyse et résultats enregistrés |
| `classes.csv` | Effectifs et taux de défaut par tranche |
| `docs/index.html` | Interface du simulateur |
| `docs/calcul.js` | Calcul de la probabilité et attribution de l’avis |
| `docs/modele.js` | Bornes, coefficients et seuils |

## Publier sur GitHub Pages

1. Placer ce `README.md` à la racine du dépôt et le dossier `docs` sur la branche `main`. Pour publier seulement la démo, ces éléments suffisent. Si vous utilisez une archive ZIP, décompressez-la avant l’envoi.
2. Dans **Settings → Pages → Build and deployment**, choisir **Deploy from a branch**.
3. Sélectionner **main** et **/docs**, puis cliquer sur **Save**.
4. Après le déploiement, ouvrir **Visit site** et tester le profil intermédiaire. Ajouter l’adresse obtenue dans **About → Website** pour rendre la démo accessible depuis le dépôt.

Les coefficients sont visibles dans le site publié. Dans un dépôt public, les fichiers hors de `docs` restent également consultables, y compris le rapport nominatif si vous l’ajoutez.

[Documentation officielle de GitHub Pages](https://docs.github.com/fr/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

