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
# %% Diagnostic complémentaire des 20 variables et validation interne
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import OneHotEncoder
# Ces règles sont fixes et le diagnostic étendu n'alimente pas le choix des huit candidates.
autres={
'Epargne_Dispo_DH':('Épargne disponible',[20000,40000,60000,80000],'Solvabilité complémentaire, à vérifier avec le solde.'),
'Nb_Credits_Actifs_Autres_Banques':('Crédits externes',[1,2,3],'Complète le ratio d’endettement par un comptage.'),
'Statut_Prof':('Statut professionnel',[],'Catégorie à harmoniser avec les justificatifs professionnels.'),
'Incidents_Cheques_BAM':('Incidents de chèques',[],'Signal rare à contextualiser avant automatisation.'),
'Taux_Utilisation_Decouvert':('Utilisation du découvert',[.3,.6,.9,1.0],'Nécessite une limite de découvert connue et comparable.'),
'Anciennete_Relation_Banque_Ans':('Relation bancaire',[5,10,15],'Historique indisponible pour un nouveau client.'),
'Secteur_Activite':('Secteur d’activité',[],'Exposition sectorielle indirecte, à étudier séparément.'),
'Canal_Acquisition':('Canal d’acquisition',[],'Processus commercial, sans mesure directe de solvabilité.'),
'Region_Maroc':('Région',[],'Écartée par prudence face au risque de discrimination géographique.'),
'Civilite':('Civilité',[],'Attribut personnel écarté pour limiter le risque de discrimination.'),
'Nb_Enfants_A_Charge':('Enfants à charge',[1,2,3],'Le nombre ne mesure pas les charges monétaires réelles.'),
'Type_Carte_Bancaire':('Type de carte',[],'Produit commercial dépendant des pratiques de la banque.')}
raisons=['Âge demandé dans le cas, écart inférieur à huit points.','Mesure du revenu.','Poids relatif des engagements.','Historique de crédit externe résumé.','Retards de remboursement.','Tensions de trésorerie récentes.','Liquidité moyenne du compte.','Stabilité de l’emploi.']
def decouper(t,v):
    if v in champs: return groupes(t,v)
    limites=autres[v][1]
    return np.searchsorted(limites,t[v],side='right') if limites else t[v].to_numpy()
def diagnostic_complet(t):
    lignes20=[]
    assert set(t.columns)-{cible,'Client_ID'}==set(champs)|set(autres)
    for i,v in enumerate([*champs,*autres]):
        obs=pd.crosstab(decouper(t,v),t[cible].to_numpy()).to_numpy()
        freq=(obs+.5)/(obs.sum(axis=0)+.5*len(obs))
        iv20=np.sum((freq[:,0]-freq[:,1])*np.log(freq[:,0]/freq[:,1]))
        chi,pv,ddl,att=chi2_contingency(obs,correction=False)
        nom,lim,motif=(champs[v][0],champs[v][3],raisons[i]) if v in champs else autres[v]
        lignes20.append([v,nom,str(lim) if lim else 'Modalités originales',iv20,chi,ddl,att.min(),pv,
                         min(8*pv,1) if v in champs else np.nan,min(20*pv,1),
                         'Retenue' if v in retenues else ('Écartée' if v in champs else 'Hors formulaire'),motif])
    return pd.DataFrame(lignes20,columns=['Champ','Variable','Débuts des tranches suivantes','IV','Chi2','ddl',
           'Minimum_attendu','p','p_8','p_20','Statut','Justification'])
large=diagnostic_complet(train)
assert np.allclose(large.IV.iloc[:8],audit.IV)
exporter(large,'audit_20')
print(large[['Variable','IV','p_8','p_20','Minimum_attendu']].round(5).to_string(index=False))

# %% Sélection réestimée dans chaque pli, sans les 450 observations de test
def verifier_stabilite(t):
    resultats=[]
    for pli,(ia,iv) in enumerate(StratifiedKFold(5,shuffle=True,random_state=42).split(t,t[cible]),1):
        a,b=t.iloc[ia],t.iloc[iv]
        choix=[]
        for v in champs:
            stats=a[cible].groupby(groupes(a,v)).agg(['size','mean'])
            taux=stats.loc[stats['size']>=30,'mean']
            if taux.max()-taux.min()>=.08: choix.append(v)
        def mesurer(cols):
            def X(u):return pd.DataFrame({v:decouper(u,v) for v in cols},index=u.index)
            enc=OneHotEncoder(handle_unknown='ignore',sparse_output=False)
            xa=enc.fit_transform(X(a))
            xb=enc.transform(X(b))
            reg=LogisticRegression(max_iter=1000,random_state=42).fit(xa,a[cible])
            return roc_auc_score(b[cible],reg.predict_proba(xb)[:,1])
        # Comparaison exploratoire sur les mêmes plis, sans changer le modèle déployé.
        resultats.append(dict(Pli=pli,Apprentissage=len(a),Validation=len(b),Defauts=int(b[cible].sum()),
          AUC=mesurer(choix),AUC_avec_quatre=mesurer(choix+list(autres)[:4]),
          **{v:int(v in choix) for v in champs}))
    return pd.DataFrame(resultats)
plis=verifier_stabilite(train)
exporter(plis,'validation_5_plis')
print(plis.iloc[:,:6].round(5).to_string(index=False))
print(plis[list(champs)].sum())
print(plis[['AUC','AUC_avec_quatre']].agg(['mean','std']))
config['audit20']=json.loads(large[['Variable','IV','p_8','p_20','Statut']].to_json(orient='records',force_ascii=False))
config['validation']=json.loads(plis.to_json(orient='records'))
Path('docs/modele.js').write_text('const modele = '+json.dumps(config,ensure_ascii=False,indent=2)+';',encoding='utf8')
