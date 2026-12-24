// Prints the refusal tables in MODEL.md:  node tests/refusal.js     (about 2 seconds). tests/run.js checks that MODEL.md matches.
// Refusal = the share of bare-k1-preferring BTC whose owners initially refuse every Waystone-compatible option (hold, in linked mode).
// Everything uses the starting settings, a fast break in month 48, and changes only what each table names.
'use strict';
const m=require('./load.js'),NAME={W:'Waystone',H:'Hashstone',HX:'Hashstone',tie:'Tie',equal:'Equal'},FINE=256;
const run=(c,o,n=1,k='fast')=>m.outcome({...m.START,...c},o,k,48,n),n0=x=>Math.round(Math.abs(x)).toLocaleString('en'),one=x=>x.toFixed(1)+'%';
// The gap is a straight line in refusal, so two runs give the level point. A third run there checks it.
function level(o,n=1,c={}){const a=run({...c,hold:0},o,n).d,b=run({...c,hold:100},o,n).d,x=100*a/(a-b);if(x>100)return null;if(Math.abs(run({...c,hold:x},o,n).d)>.01)throw Error('not a straight line');return x}
const cover=b=>({backup:b,backupPub:b,backupPerm:b});
function bands(o,n=1){const r=[];for(let h=0;h<=100;h++){const l=run({hold:h},o,n).lead,y=r[r.length-1];if(y&&y.l===l)y.b=h;else r.push({l,a:h,b:h})}return r}
function tables(){
 const B=Object.fromEntries(['HX','H'].map(o=>[o,bands(o)])),at=(o,l)=>{const z=B[o].find(r=>NAME[r.l]===l);return z.a+'% to '+z.b+'%'},who=z=>(z.lead==='tie'?'Tie, ':NAME[z.lead]+' by ')+n0(z.d)+' BTC';
 const main=['| Refusal, fast break in month 48 | Strict defaults | Plain Hashstone |','|---|---:|---:|',...[['Waystone','Waystone leaves less exposed'],['Tie','Practical tie, 50,000 BTC or less'],['Hashstone','Hashstone leaves less exposed']].map(([l,t])=>`| ${t} | ${at('HX',l)} | ${at('H',l)} |`),`| Mathematically equal | ${one(level('HX'))} | ${one(level('H'))} |`].join('\n');
 const fine=['| Result that depends on the time step | 1 step a month | 256 steps a month |','|---|---:|---:|',`| Strict defaults, 14% refusal | ${who(run({hold:14},'HX'))} | ${who(run({hold:14},'HX',FINE))} |`,`| Plain Hashstone, 31% refusal | ${who(run({hold:31},'H'))} | ${who(run({hold:31},'H',FINE))} |`,`| Strict defaults, equality | ${one(level('HX'))} | ${one(level('HX',FINE))} |`,`| Plain Hashstone, equality | ${one(level('H'))} | ${one(level('H',FINE))} |`].join('\n');
 const pr=v=>({bL:v,bM:v,bS:v}),fix={holdMode:'fixed',holdFix:5},row=(p,t,s,c)=>`| ${p}% | ${t} | ${s} | ${who(run({...pr(p),...c},'HX'))} |`;
 const modes=['| Prefer bare k1 | Holdout mode | Refusal | Strict defaults, fast break |','|---:|---|---:|---:|',row(20,'Linked, 25%','25%',{}),row(20,'Fixed, 5% of the pool','25%',fix),row(40,'Linked, 25%','25%',{}),row(40,'Fixed, 5% of the pool','12.5%',fix),row(40,'Linked, 12.5%','12.5%',{hold:12.5})].join('\n');
 const backups=['| Usable backups, all owners | Strict defaults | Plain Hashstone | Strict ÷ plain |','|---:|---:|---:|---:|',...[90,50,40].map(b=>{const s=level('HX',FINE,cover(b)),h=level('H',FINE,cover(b));return`| ${b}% | ${one(s)} (${one(level('HX',1,cover(b)))}) | ${one(h)} (${one(level('H',1,cover(b)))}) | ${(s/h).toFixed(2)} |`})].join('\n');
 return{main,fine,modes,backups}}
module.exports={tables,level,bands,run,cover,FINE};
if(require.main===module)console.log(Object.values(tables()).join('\n\n'));
