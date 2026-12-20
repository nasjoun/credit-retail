function calculer(valeurs){
 let z=modele.base
 const pol=modele.politique
 const classes=Object.values(modele.champs).map(([nom,min,max,bornes,labels,poids],i)=>{
   const x=valeurs[i]
   if(!Number.isFinite(x)||x<min||x>max||(!nom.includes('%')&&!Number.isInteger(x)))throw Error(nom)
   const j=bornes.filter(b=>x>=b).length
   z+=poids[j]
   return [nom,labels[j],-pol.B*poids[j]]
 })
 if(valeurs[0]<4000)return {p:null,avis:'Étude manuelle',classes:[]}
 const p=1/(1+Math.exp(-z))
 return {p,z,score:pol.A-pol.B*z,perte:p*pol.EAD*pol.LGD,avis:p<modele.seuils[0]?'Avis favorable':p<modele.seuils[1]?'Étude manuelle':'Avis défavorable',classes}
}
