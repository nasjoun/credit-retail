# %% Données et séparation avant toute sélection
from pathlib import Path
import json
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression

df=pd.read_csv('credit_scoring_data_maroc.csv')
cible='Defaut_12M'
assert len(df)==df.Client_ID.nunique()==1500 and not df.isna().any().any()
train,test=train_test_split(df,test_size=0.30,random_state=42,stratify=df[cible])
print('Effectifs et défauts',[(len(d),int(d[cible].sum())) for d in (train,test)])

# %% Bornes incluses à gauche, sauf le dernier seuil du salaire
# Nom, minimum, maximum, débuts des classes suivantes, libellés
champs={
'Age':['Âge (ans)',22,64,[27,59],['22 à 26','27 à 58','59 à 64']],
'Salaire_Mensuel_DH':['Salaire mensuel (DH)',0,49999,[4000,10000,25001],['< 4 000','4 000 à 9 999','10 000 à 25 000','> 25 000']],
'Ratio_Endettement_Brut':['Endettement (%)',10,65,[30,45],['< 30 %','30 à moins de 45 %','45 % et plus']],
'Score_Creditinfo_Externe':['Note Creditinfo',300,849,[500,700],['300 à 499','500 à 699','700 à 849']],
'Nb_Retards_30j_Bureau':['Retards de 30 jours',0,3,[1,2],['Aucun','Un','Deux ou plus']],
'Nb_Rejets_Prelevement_3M':['Rejets sur 3 mois',0,4,[1,2],['Aucun','Un','Deux ou plus']],
'Solde_Moyen_3M_DH':['Solde moyen sur 3 mois (DH)',-10000,49999,[0,20000],['Négatif','0 à 19 999','20 000 et plus']],
'Anciennete_Prof_Mois':['Ancienneté (mois)',3,299,[36,120],['3 à 35','36 à 119','120 et plus']]}
ratio='Ratio_Endettement_Brut'
def valeurs(d,v):
    return d[v]*100 if v==ratio else d[v]
def groupes(d,v):
    return np.searchsorted(champs[v][3],valeurs(d,v),side='right')

# %% Taux observés sur le train et sélection descriptive
lignes=[]
retenues=[]
for v,(nom,mini,maxi,bornes,labels) in champs.items():
    taux=[]
    for i,label in enumerate(labels):
        y=train.loc[groupes(train,v)==i,cible]
        lignes.append([nom,label,len(y),int(y.sum()),y.mean()])
        if len(y)>=30: taux.append(y.mean())
    ecart=max(taux)-min(taux)
    print(nom,round(100*ecart,2),'points')
    if ecart>=.08: retenues.append(v)
table=pd.DataFrame(lignes,columns=['Variable','Classe','Effectif','Défauts','Taux'])
table.to_csv('classes.csv',index=False,sep=';',decimal=',',encoding='utf-8-sig')
print(table.to_string(index=False))

# %% Une colonne binaire par classe, une seule régression
def transformer(d):
    return np.column_stack([groupes(d,v)==i for v in retenues for i in range(len(champs[v][4]))])
modele=LogisticRegression(max_iter=1000,random_state=42).fit(transformer(train),train[cible])
assert list(modele.classes_)==[0,1]
# Seuils pédagogiques fixés avant la lecture du test
seuils=[.05,.20]
def avis(p):
    return np.searchsorted(seuils,p,side='right')
p=modele.predict_proba(transformer(test))[:,1]
y=test[cible].to_numpy()
print('PD moyenne et fréquence observée',p.mean(),y.mean())
print(pd.crosstab(avis(p),y))
print('Exemple',test.iloc[0].Client_ID,p[0],[(v,valeurs(test,v).iloc[0]) for v in retenues])

# %% Export des paramètres vers le navigateur et vérification des 450 probabilités
coefs=iter(modele.coef_[0].tolist())
config={'base':float(modele.intercept_[0]),'seuils':seuils,'champs':{}}
z=np.full(len(test),config['base'])
for v in retenues:
    poids=[next(coefs) for _ in champs[v][4]]
    config['champs'][v]=champs[v]+[poids]
    z+=np.array(poids)[groupes(test,v)]
assert np.allclose(1/(1+np.exp(-z)),p,atol=1e-12,rtol=0)
Path('docs/modele.js').write_text('const modele = '+json.dumps(config,ensure_ascii=False,indent=2)+';',encoding='utf8')
