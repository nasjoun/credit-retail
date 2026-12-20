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
# %% Association et redondance sur le train uniquement
from scipy.stats import chi2_contingency
def exporter(df,nom):
    df.to_csv(nom+'.csv',index=False,encoding='utf-8-sig',sep=';',decimal=',')
diagnostic=[]
table['WoE']=np.nan
table['Contribution_IV']=np.nan
for v,(nom,*_) in champs.items():
    t=table.loc[(table.Variable==nom)&(table.Effectif>0)]
    mauvais=t['Défauts']
    bons=t.Effectif-mauvais
    # Lissage symétrique pour le logarithme uniquement
    b=(bons+.5)/(bons.sum()+.5*len(t))
    m=(mauvais+.5)/(mauvais.sum()+.5*len(t))
    w=np.log(b/m)
    iv=(b-m)*w
    table.loc[t.index,'WoE']=w
    table.loc[t.index,'Contribution_IV']=iv
    chi,pval,ddl,att=chi2_contingency(np.column_stack([bons,mauvais]),correction=False)
    diagnostic.append([nom,iv.sum(),chi,ddl,pval,min(1,pval*len(champs)),att.min(),v in retenues])
audit=pd.DataFrame(diagnostic,columns=['Variable','IV','Chi2','ddl','p','p_Bonferroni','Minimum_attendu','Retenue'])
corr=train[list(champs)].corr(method='spearman')
paires=corr.where(np.triu(np.ones(corr.shape),1).astype(bool)).stack()
print(audit.to_string(index=False))
print('Paire la plus corrélée en valeur absolue',paires.abs().idxmax(),paires.loc[paires.abs().idxmax()])
exporter(audit,'selection')
exporter(corr.rename_axis('Variable').reset_index(),'correlations')
exporter(table,'classes')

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
# %% Cotes relatives, points et scénario de coûts
# Le modèle complet est conservé. Pour comparer deux tranches, soustraire leurs poids.
A,B=600,20/np.log(2)
EAD,LGD,cout_revue,marge=60000,.40,1200,1500
perte_defaut=EAD*LGD
assert np.allclose([cout_revue/perte_defaut,1-cout_revue/marge],seuils)
grille=[]
for v,(nom,mini,maxi,bornes,labels,poids) in config['champs'].items():
    ref=1 if v=='Salaire_Mensuel_DH' else 0
    for j,(label,beta) in enumerate(zip(labels,poids)):
        if v=='Salaire_Mensuel_DH' and j==0: continue
        grille.append([nom,label,labels[ref],beta,np.exp(beta-poids[ref]),-B*beta])
grille=pd.DataFrame(grille,columns=['Variable','Classe','Référence','Poids','Ratio_cotes','Points'])
base_points=A-B*config['base']
exporter(grille,'scorecard')
score=A-B*z
assert np.allclose(score, A-B*np.log(p/(1-p)))
print('Base en points',base_points,'bornes 5 % et 20 %',A-B*np.log(np.array(seuils)/(1-np.array(seuils))))
print(grille.round(4).to_string(index=False))
# Les coûts sont une illustration rétrospective, sans estimation sur le test.
for prob in [.05,.11910825190795708,.20]:
    print('PD, perte attendue, revue parfaite, marge sacrifiée',prob,prob*perte_defaut,cout_revue,(1-prob)*marge)
config['politique']=dict(A=A,B=B,EAD=EAD,LGD=LGD,revue=cout_revue,marge=marge)
config['diagnostic']=json.loads(audit.to_json(orient='records',force_ascii=False,double_precision=15))
config['rhoMax']=float(paires.abs().max())
Path('docs/modele.js').write_text('const modele = '+json.dumps(config,ensure_ascii=False,indent=2)+';',encoding='utf8')
