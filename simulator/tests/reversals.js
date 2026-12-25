// Prints where each starting result changes sides, one setting at a time, as the Markdown table in README.md:  node tests/reversals.js
// It runs the model at every whole step in each range. A tie is a gap of 50,000 BTC or less. tests/run.js checks that README.md matches.
'use strict';
const m=require('./load.js'),Q=c=>({...m.START,...c}),P=[['H','slow'],['H','fast'],['HX','slow'],['HX','fast']],all=v=>({bL:v,bM:v,bS:v});
const ROWS=[['Prefer bare k1, %','20',0,100,1,all],['Waystone holdouts, % of those','25',0,100,1,v=>({hold:v})],['Permanent holdouts with a backup, %','90',0,100,1,v=>({backupPerm:v})],['Everyone on bare k1 with a backup, hidden keys, %','90',0,100,1,v=>({backup:v,backupPerm:v})],
['BTC won over by strict defaults, %','58.5',0,100,1,v=>({single:100,covS:v,accept:100})],['Extra wallet time, Waystone only, months','0',-6,24,1,v=>({xW:v})],['Extra wallet time, Hashstone and DoubleStone, months','0',-6,24,1,v=>({xH:v})],
['Stronger-key wallets after activation, months; early bare k1 has no backup','6',6,30,1,v=>({rP:v})],['The same; early bare k1 includes a backup','6',6,30,1,v=>({rP:v,commit:6-v})],
['Bare-k1 keys public, times the old-address rate','1',0,3,.1,v=>({bareX:v})],['Owners who hide a public key, % a year','0',0,80,1,v=>({rot:v})],['k1 breaks in month','48',19,120,1,v=>({T:v})]];
const NAME={W:'Waystone',H:'Hashstone',HX:'Hashstone',tie:'tie',equal:'equal'},f=x=>String(+x.toFixed(1)).replace('-','−');
const cell=([,,a,b,s,mk],o,k)=>{const R=[];for(let i=0;i<=Math.round((b-a)/s);i++){const v=+(a+i*s).toFixed(4),l=m.outcome(Q(mk(v)),o,k).lead,y=R[R.length-1];if(y&&y.l===l)y.b=v;else R.push({l,a:v,b:v})}
 return R.length===1?NAME[R[0].l]+' throughout':R.map(r=>`${NAME[r.l]} ${f(r.a)}${r.a===r.b?'':' to '+f(r.b)}`).join(', ')};
const table=()=>['| Setting | Start | Plain Hashstone, slow | Plain Hashstone, fast | Strict defaults, slow | Strict defaults, fast |','|---|---:|---|---|---|---|',...ROWS.map(r=>`| ${r[0]} | ${r[1]} | ${P.map(([o,k])=>cell(r,o,k)).join(' | ')} |`)].join('\n');
module.exports=table;if(require.main===module)console.log(table());
