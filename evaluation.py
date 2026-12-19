"""Évaluation du modèle sur le test et export des graphiques et des statistiques agrégées."""
import runpy
import numpy as np
import pandas as pd
from sklearn.metrics import (confusion_matrix,roc_auc_score,roc_curve,
    average_precision_score,brier_score_loss,precision_score,recall_score,f1_score)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter

import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    d=runpy.run_path('entrainer.py')
y,p=d['y'],d['p']
assert len(y)==450 and y.sum()==49
def pct(v):return f'{v:.2%}'.replace('.',',').replace('%',' %')
def dec(v):return f'{v:.4f}'.replace('.',',')
def bilan(t):
    pred=p>=t
    a,b,c,e=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return [a,b,c,e,(a+e)/len(y),precision_score(y,pred),recall_score(y,pred),a/(a+b),
            f1_score(y,pred),a/(a+c),b/(a+b),c/(c+e),.5*(a/(a+b)+e/(c+e))]
cols=['VN','FP','FN','VP','Exactitude','Précision','Rappel','Spécificité','Score F1',
      'Valeur prédictive négative','Taux de faux positifs','Taux de faux négatifs','Exactitude équilibrée']
res=pd.DataFrame({'50 %':bilan(.50),'20 %':bilan(.20)},index=cols)
print(res.to_string())
auc=roc_auc_score(y,p)
ap=average_precision_score(y,p)
brier=brier_score_loss(y,p)
print('AUC, AP, Brier',auc,ap,brier)
for nom,v in [('AUC ROC',auc),('Précision moyenne (AP)',ap),('Score de Brier',brier)]:
    res.loc[nom]=[v,v]
res.to_csv('indicateurs.csv',decimal=',',sep=';',encoding='utf-8-sig')
ink,teal,red='#153648','#00766B','#AF4827'
plt.rcParams.update({'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,
                     'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def save(name):
    plt.savefig(name+'.png',dpi=260,bbox_inches='tight',pad_inches=.09)
    plt.close()
fig,axes=plt.subplots(1,2,figsize=(8.4,3.0))
fig.subplots_adjust(wspace=.42)
for ax,t in zip(axes,[.5,.2]):
    m=confusion_matrix(y,p>=t)
    ax.set(xlim=(0,2),ylim=(2,0),xticks=[.5,1.5],yticks=[.5,1.5],
           xticklabels=['Sans défaut','Défaut'],yticklabels=['Sain','Défaut'])
    ax.tick_params(length=0,pad=6)
    ax.set_title('Seuil de '+str(int(100*t))+' %',color=ink,weight='bold',pad=9)
    ax.set_xlabel('Classe prédite');ax.set_ylabel('Réalité')
    for s in ax.spines.values():s.set_visible(False)
    for i,j in np.ndindex(2,2):
        u=m[i,j]/m[i].sum()
        color=teal if i==j else red
        ax.add_patch(Rectangle((j+.008,i+.012),.984,.976,fc=color,alpha=.10+.9*u))
        for dy,txt,sz in [(.405,str(m[i,j]),19),(.724,pct(u),11)]:
            ax.text(j+.5,i+dy,txt,ha='center',va='center',fontsize=sz,weight='bold',color='white' if u>.56 else ink)
save('matrices')
fig,ax=plt.subplots(figsize=(7.6,3.45))
f,r,_=roc_curve(y,p)
ax.plot([0,1],[0,1],'--',color='#8297a4',label='Classement aléatoire')
ax.step(f,r,where='post',lw=2,color=teal,label='Modèle   AUC = '+dec(auc))
for t,off in [(.5,(22,-7)),(.2,(27,-7))]:
    x,z=bilan(t)[10],bilan(t)[6]
    ax.scatter(x,z,color=red,zorder=5,clip_on=False)
    ax.annotate(f'Seuil de {t*100:.0f} %',xy=(x,z),xytext=off,textcoords='offset points',color=red,weight='bold')
ax.set(xlim=(0,1),ylim=(0,1.02),xlabel='Taux de faux positifs',ylabel='Rappel')
for a in [ax.xaxis,ax.yaxis]:a.set_major_formatter(PercentFormatter(1))
ax.grid(alpha=.18);ax.legend(loc='lower right',frameon=False)
save('roc')
fig,ax=plt.subplots(figsize=(7.6,2.25))
ax.set_xlim(0,.65)
for i,(label,col) in enumerate(zip(['Favorable','Étude manuelle','Défavorable'],[teal,'#405C77',red])):
    z=y[d['avis'](p)==i]
    ax.barh(2-i,z.mean(),height=.52,color=col)
    ax.text(z.mean()+.009,2-i,f'{pct(z.mean())}  ({z.sum()}/{len(z)})',va='center',weight='bold')
ax.set_yticks([2,1,0],['Favorable','Étude manuelle','Défavorable'])
ax.set_xticks([0,.1,.2,.3,.4,.5,.6]);ax.xaxis.set_major_formatter(PercentFormatter(1))
ax.spines['left'].set_visible(False);ax.tick_params(length=0,pad=5)
save('avis')
# Export agrégé pour le tableau de bord, sans dossier individuel
import json
from pathlib import Path
groupes=[]
for i,label in enumerate(['Favorable','Étude manuelle','Défavorable']):
    z=y[d['avis'](p)==i]
    groupes.append([label,int(z.sum()),len(z)])
data=dict(n=len(y),defauts=int(y.sum()),pd=float(p.mean()),avis=groupes,
          roc=np.column_stack((f,r)).round(7).tolist(),
          mesures={str(t):res[str(t)+' %'].to_dict() for t in [20,50]})
Path('docs/performance.js').write_text('const performanceCredit = '+json.dumps(data,ensure_ascii=False,indent=1)+';',encoding='utf8')
