// Independent calculation from the engine for settings read from the page. Shares no code with the page.
const m=require('../../simulator/tests/load.js');let t='';process.stdin.on('data',d=>t+=d).on('end',()=>{
const {START,sim,KIND,winOver,CENT}=m,ALL=['W','H','HX','D','DX'];
const vals=(s,k,n=1)=>Object.fromEntries(ALL.map(o=>[o,KIND[k](sim(s,o,s.T,undefined,n)[s.T])]));
const cls=(s,k,n,os=ALL)=>{const x=judge(s,vals(s,k,n),os);return x.set.join()+(x.distinct>1?' tie':'')};
const rough=(s,k)=>{if(cls(s,k,1)!==cls(s,k,16))return true;const x=judge(s,vals(s,k));return x.set.every(p=>p==='HX'||p==='DX')&&cls(s,k,1,['W','H','D'])!==cls(s,k,16,['W','H','D'])};
const judge=(s,v,os=ALL)=>{const min=Math.min(...os.map(o=>v[o])),set=os.filter(o=>v[o]-min<CENT||v[o]-min<=s.tie*1000),distinct=set.filter((o,i)=>!set.slice(0,i).some(p=>Math.abs(v[p]-v[o])<CENT)).length;const rest=os.filter(o=>!set.includes(o)).map(o=>v[o]);return{min,set,distinct,next:rest.length?Math.min(...rest):null}};
console.log(JSON.stringify(JSON.parse(t).map(change=>{const s={...START,...change},step=m.timeStep(s),o={eff:Math.round(1000*winOver(s))/10};
 for(const k of['slow','fast']){const v=vals(s,k),j=judge(s,v),plain=judge(s,v,['W','H','D']);
  const flips=(set)=>{const x=judge(set,vals(set,k));return !x.set.some(p=>j.set.includes(p))&&!rough(set,k)};
  const good=(key,x)=>key==='wallet'?{...s,xW:Math.max(x,0),xH:Math.max(-x,0)}:{...s,accept:x};
  const cur=key=>key==='accept'?s.accept:s.xH===0?s.xW:s.xW===0?-s.xH:0;
  const near=(key,lo,hi)=>{let best=null,set=[];for(let x=lo;x<=hi;x++)if(x!==cur(key)&&flips(good(key,x))){set.push(x);const d=Math.abs(x-cur(key));if(best===null||d<best)best=d}return{dist:best,set}};
  o[k]={rough:rough(s,k),v,old:k==='fast'?Object.fromEntries(ALL.map(p=>[p,sim(s,p,s.T)[s.T].legB])):null,...j,plain,
   wallet:j.distinct===1?near('wallet',-12,12):null,accept:j.distinct===1&&j.set.some(p=>p==='HX'||p==='DX')?near('accept',0,100):null,
   warn:step.filter(z=>z.changes&&z.k===k).map(z=>z.o)}}
 return o})))})
