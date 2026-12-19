// Le choix du seuil concerne uniquement le tableau de bord.
(()=>{
const data=performanceCredit, stats=data.mesures
const fmt=(x,n=2)=>x.toFixed(n).replace('.',','), pct=x=>fmt(100*x)+' %'
const by=id=>document.getElementById(id)
const keys=['Précision','Rappel','Score F1','Exactitude']
const card=(label,value,caption)=>'<div class="panel"><small>'+label+'</small><b>'+value+'</b><small>'+caption+'</small></div>'
function render(t){
 const m=stats[t]
 document.querySelectorAll('[data-cut]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.cut===t))
 const hints=[m.VP+' défauts sur '+(m.VP+m.FP)+' alertes',m.VP+' défauts détectés sur '+data.defauts,'Moyenne harmonique', (m.VN+m.VP)+' dossiers sur '+data.n]
 by('kpi').innerHTML=keys.map((k,i)=>card(k,pct(m[k]),hints[i])).join('')
 const cell=(v,n,ok)=>'<td class="'+(ok?'good':'miss')+'" style="--u:'+ (0.08+.92*v/n)+';color:'+(v/n>.54?'white':'#142e38')+'"><b>'+v+'</b>'+pct(v/n)+'</td>'
 by('matrix').innerHTML='<thead><tr><th>Observé ↓</th><th>Prédit sain</th><th>Défaut prédit</th></tr></thead><tbody><tr><th>Sain</th>'+cell(m.VN,m.VN+m.FP,true)+cell(m.FP,m.VN+m.FP,false)+'</tr><tr><th>Défaut</th>'+cell(m.FN,data.defauts,false)+cell(m.VP,data.defauts,true)+'</tr></tbody>'
 by('matrix').setAttribute('aria-label','Matrice de confusion au seuil de '+t+' %')
 by('interpret').textContent=m.FN+' défauts manqués et '+m.FP+(m.FP===1?' fausse alerte.':' fausses alertes.')
 const X=x=>44+335*x,Y=y=>200-178*y
 let chart=''
 for(let i=0;i<=4;i++){
  const x=X(i/4),y=Y(i/4),n=i*25+' %'
  chart+='<path d="M44 '+y+'H379 M'+x+' 22V200" stroke="#dae4e4"/><text x="37" y="'+(y+4)+'" text-anchor="end">'+n+'</text><text x="'+x+'" y="219" text-anchor="middle">'+n+'</text>'
 }
 chart+='<text x="44" y="12">Rappel</text><text x="210" y="241" text-anchor="middle">Taux de faux positifs</text><path d="M44 200L379 22" stroke="#879899" stroke-dasharray="5 5"/><path fill="none" stroke="#00766b" stroke-width="2.5" d="M44 200'+data.roc.map(([x,y])=>'H'+X(x)+'V'+Y(y)).join('')+'"/>'
 for(const k of ['20','50']){
  const x=X(stats[k]['Taux de faux positifs']),y=Y(stats[k].Rappel),color=k===t?'#aa411e':'#526971'
  chart+='<circle cx="'+x+'" cy="'+y+'" r="'+(k===t?6:4)+'" fill="'+color+'"/><text x="'+(x+11)+'" y="'+(y+4)+'" font-weight="bold" fill="'+color+'">'+k+' %</text>'
 }
 by('roc').innerHTML=chart
 by('comparison').innerHTML='<thead><tr><th>Indicateur</th><th>20 %</th><th>50 %</th></tr></thead><tbody>'+[...keys,'Spécificité','Valeur prédictive négative','Taux de faux positifs','Taux de faux négatifs','Exactitude équilibrée'].map(k=>'<tr><th scope="row">'+k+'</th>'+['20','50'].map(s=>'<td class="'+(s===t?'selected':'')+'">'+pct(stats[s][k])+'</td>').join('')+'</tr>').join('')+'</tbody>'
}
by('rates').innerHTML=data.avis.map(([label,d,n])=>'<div class="rate">'+label+'<span>'+pct(d/n)+' ('+d+'/'+n+')</span></div><div class="track"><div style="width:'+100*d/n+'%"></div></div>').join('')
const m=stats['20']
by('quality').innerHTML=card('AUC ROC',fmt(m['AUC ROC'],4),'Capacité de classement')+card('Précision moyenne',pct(m['Précision moyenne (AP)']),'Courbe précision-rappel')+card('Score de Brier',fmt(m['Score de Brier'],4),'Plus proche de zéro, meilleur')+card('PD moyenne',pct(data.pd),pct(data.defauts/data.n)+' observés')
document.querySelectorAll('[data-cut]').forEach(b=>b.onclick=()=>render(b.dataset.cut))
render('20')
function view(){
 const on=location.hash==='#performance'
 by('simulation').hidden=on;by('dashboard').hidden=!on
 document.querySelectorAll('header a').forEach(a=>a.setAttribute('aria-current',a.hash===(on?'#performance':'#simulation')?'page':'false'))
 document.title=(on?'Performances':'Simulateur')+' · Crédit Retail'
 window.scrollTo(0,0)
}
window.addEventListener('hashchange',view);view()
})()
