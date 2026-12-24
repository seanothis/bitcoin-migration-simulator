// Optional, slow: compares the timing solver with a direct run at every point of a dense grid of dates, on random settings.
//   node tests/dense-grid.js [settings] [points a month] [seed]     e.g. 300 32 101 (about 2 minutes), 120 64 9001 (about 1.5 minutes)
'use strict';
const m=require('./load.js'),Q=c=>({...m.START,...c}),N=+process.argv[2]||300,G=+process.argv[3]||32;let seed=+process.argv[4]||101;
const u=()=>(seed=seed*16807%2147483647)/2147483647,pk=(a,b)=>a+(b-a)*u(),pi=(a,b)=>Math.round(pk(a,b)),K=m.KIND,inside=(L,x)=>L.some(z=>(z.after?x>z.from+1e-9:x>=z.from-1e-9)&&x<=z.to+1e-9);
let points=0,wholePoints=0,level=0,gap=0,jumps=0;const miss=[];
for(let i=0;i<N;i++){const rot=u()<.4?pk(5,60):0,S=Q({T:pi(14,40),act:pi(3,14),actW:pi(-6,8),actH:pi(-6,8),rK:pi(0,18),rP:pi(0,12),xW:pi(-3,6),xH:pi(-3,6),half:pk(2,20),paceW:pk(-30,60),block:u()<.5?pk(2,12):30,order:u()<.5?'large':'shared',bL:pk(0,60),bM:pk(0,60),bS:pk(0,60),stay:u()<.3?pk(0,20):0,hold:pk(0,60),temp:pk(0,100),come:pk(2,30),later:pk(0,30),interim:u()<.5?0:pk(0,100),covS:pk(0,100),covO:pk(0,100),accept:pk(0,100),defStart:pi(0,12),expMode:['census','free','size'][pi(0,2)],exp:pk(5,60),bareX:pk(.3,2.5),rot,backup:pk(0,100),backupPerm:pk(0,100),commit:pi(-12,6),use:pi(-12,10),dorm:pk(0,3.5),minBand:pi(0,4),tie:[0,20,50,100][pi(0,3)]});
 for(const o of['H','HX'])for(const dir of['W','O']){const mv=dir==='W'?'W':o,fx=dir==='W'?o:'W',lag=m.dates(S,mv).lag,T=S.T;if(lag>T)continue;const fixed=m.sim(S,fx,T)[T],D=[];for(let j=0;j<=(T-lag)*G;j++)D.push(m.sim(S,mv,T,j/G)[T]);
  for(const k of['slow','fast']){const f=K[k],r=m.match(S,o,k,dir),band=S.tie*1e3,add=(kind,x,off)=>miss.push({setting:i,option:o,moves:dir,kind:k,test:kind,month:x,btcFromTheLimit:Math.round(off)});if(r.jump)jumps++;
   for(const z of r.level){level++;gap=Math.max(gap,Math.abs(f(fixed)-f(m.sim(S,mv,T,(z.after?z.to:z.from)-lag)[T])))}
   D.forEach((d,j)=>{const x=j/G+lag,v=f(fixed)-f(d);points++;if(j%G===0)wholePoints++;if(Math.abs(v)>1&&inside(r.ok,x)!==v>0)add('match',x,Math.abs(v));if(Math.abs(Math.abs(v)-band)>1&&inside(r.tie,x)!==Math.abs(v)<band)add('tie',x,Math.abs(Math.abs(v)-band))})}}}
console.log(`${N} settings, ${points.toLocaleString('en')} dates tested, ${wholePoints.toLocaleString('en')} of them whole months, ${jumps} jumps\n${level} level points, largest gap at one ${gap.toExponential(1)} BTC\n${miss.length} disagreements, ${miss.filter(z=>z.month%1===0).length} of them in a whole month`);for(const z of miss)console.log(JSON.stringify(z));
process.exitCode=miss.some(z=>z.month%1===0)||gap>.01?1:0;
