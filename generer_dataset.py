import pandas as pd
import numpy as np
# 1. Configuration de la graine aléatoire pour la reproductibilité du projet
np.random.seed(42)
n_samples = 1500
# 2. Génération des variables de base (Marché Marocain)
data = {
'Client_ID': range(1, n_samples + 1),
'Age': np.random.randint(22, 65, n_samples),
'Salaire_Mensuel_DH': np.random.randint(4000, 50000, n_samples),
'Statut_Prof': np.random.choice(['Fonctionnaire', 'CDI_Prive', 'Independent', 'CDD'], n_samples, p=[0.25, 0.45, 0.20, 0.10]),
'Anciennete_Prof_Mois': np.random.randint(3, 300, n_samples),
'Solde_Moyen_3M_DH': np.random.randint(-10000, 50000, n_samples),
'Nb_Rejets_Prelevement_3M': np.random.choice([0, 1, 2, 3, 4], n_samples, p=[0.75, 0.15, 0.06, 0.03, 0.01]),
'Taux_Utilisation_Decouvert': np.random.uniform(0.0, 1.3, n_samples),
'Score_Creditinfo_Externe': np.random.randint(300, 850, n_samples),
'Nb_Credits_Actifs_Autres_Banques': np.random.choice([0, 1, 2, 3, 4, 5], n_samples, p=[0.40, 0.35, 0.15, 0.06, 0.03, 0.01]),
'Nb_Retards_30j_Bureau': np.random.choice([0, 1, 2, 3], n_samples, p=[0.80, 0.12, 0.06, 0.02]),
'Incidents_Cheques_BAM': np.random.choice([0, 1], n_samples, p=[0.94, 0.06]),
'Anciennete_Relation_Banque_Ans': np.random.randint(1, 20, n_samples),
'Epargne_Dispo_DH': np.random.randint(0, 100000, n_samples),
'Secteur_Activite': np.random.choice(['BTP', 'Agriculture', 'Technologie', 'Services', 'Public'], n_samples, p=[0.15, 0.15, 0.20, 0.30, 0.20]),
'Ratio_Endettement_Brut': np.random.uniform(0.10, 0.65, n_samples),
'Canal_Acquisition': np.random.choice(['Agence', 'Mobile', 'Web'], n_samples),
'Region_Maroc': np.random.choice(['Casablanca-Settat', 'Rabat-Salé-Kénitra', 'Marrakech-Safi', 'Fès-Meknès', 'Tanger-Tétouan'], n_samples),
'Civilite': np.random.choice(['M.', 'Mme'], n_samples),
'Nb_Enfants_A_Charge': np.random.randint(0, 5, n_samples),
'Type_Carte_Bancaire': np.random.choice(['Visa_Classic', 'Mastercard_Gold', 'Titanium'], n_samples)
}
df = pd.DataFrame(data)
# 3. Injection de non-linéarités complexes et d'interactions pour construire la Target
age_effect = np.where(df['Age'] < 26, 0.6, np.where(df['Age'] > 58, 0.4, -0.3)) # Courbe en U
secteur_effect = np.where(df['Secteur_Activite'].isin(['BTP', 'Agriculture']), 0.5, -0.2) # Secteurs cycliques
statut_effect = np.where(df['Statut_Prof'] == 'CDD', 0.6, np.where(df['Statut_Prof'] == 'Fonctionnaire', -0.4, 0.1))
# Interaction clé : Endettement élevé (>45%) combiné à un salaire faible (<8000 DH)
interaction_effect = np.where((df['Ratio_Endettement_Brut'] > 0.45) & (df['Salaire_Mensuel_DH'] < 8000), 1.5, 0.0)
# Équation de la Log-Odds sous-jacente
log_odds = (
0.5 * age_effect
- 0.0001 * df['Salaire_Mensuel_DH']
+ statut_effect
- 0.005 * df['Anciennete_Prof_Mois']
- 0.00004 * df['Solde_Moyen_3M_DH']
+ 0.8 * df['Nb_Rejets_Prelevement_3M']
+ 0.6 * df['Taux_Utilisation_Decouvert']
- 0.006 * (df['Score_Creditinfo_Externe'] - 550)
+ 0.4 * df['Nb_Credits_Actifs_Autres_Banques']
+ 1.1 * df['Nb_Retards_30j_Bureau']
+ 1.3 * df['Incidents_Cheques_BAM']
- 0.05 * df['Anciennete_Relation_Banque_Ans']
- 0.00002 * df['Epargne_Dispo_DH']
+ secteur_effect
+ 2.0 * df['Ratio_Endettement_Brut']
+ interaction_effect
+ np.random.normal(0, 1.2, n_samples) # Bruit gaussien pour simuler l'aléa du monde réel
)
# 4. Calibration de la Cible (Target) à un taux de défaut exact de 11%
threshold = np.percentile(log_odds, 89)
df['Defaut_12M'] = (log_odds > threshold).astype(int)
# 5. Export du fichier final
filename = 'credit_scoring_data_maroc.csv'
df.to_csv(filename, index=False)
print(f"Fichier '{filename}' généré avec succès !")
print(f"Dimensions : {df.shape[0]} clients, {df.shape[1]} variables (dont la cible 'Defaut_12M').")
print(f"Taux de défaut calibré : {round(df['Defaut_12M'].mean() * 100, 2)}% ({df['Defaut_12M'].sum()} défauts).")
