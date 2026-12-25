// ---------- measured: every unspent output at block 978,959, grouped by size ----------
// each band: [low BTC, high BTC, outputs, BTC]
const TIERS=[
 {id:'L',name:'Large coins',range:'100 BTC or more',n:22843,btc:11552824,bands:[[100,1e3,20802,5659846],[1e3,1e4,1978,4313800],[1e4,1e5,62,1449167],[1e5,2e5,1,130010]]},
 {id:'M',name:'Medium coins',range:'1 to 100 BTC',n:1055894,btc:6873123,bands:[[1,10,914003,2272069],[10,100,141891,4601054]]},
 {id:'S',name:'Small coins',range:'0.001 to 1 BTC',n:37647741,btc:1685195,bands:[[.001,.01,21599283,74342],[.01,.1,11900277,376983],[.1,1,4148181,1233870]]}];
const DORM={L:.06,M:.90,S:.04};                // assumed: how never-moving coins split by size
const DAYS=30.4,VB_MOVE=120,TIE=50000;         // days a month, vB to move one coin, "too close" gap in BTC

// ---------- model ----------
// W Waystone, H Hashstone, X Hashstone with strict wallet defaults, D DoubleStone
const START={T:36,kind:'fast',rival:'H',minCoin:-3,act:12,wayDelay:0,dsDelay:3,half:9,waySlow:0,block:30,expBare:20,expLeg:20,backup:90,strict:80,nudge:10,bL:10,bM:30,bS:60,rL:25,rM:25,rS:25,dorm:2};

// share of a size group's BTC and coins that sit in coins of X BTC or more (value spread evenly on a log scale inside each band)
function above(t,X){let v=0,n=0;for(const[lo,hi,c,b]of t.bands){if(X<=lo*1.0001){v+=b;n+=c}else if(X<hi){v+=b*Math.log(hi/X)/Math.log(hi/lo);n+=c*(1/X-1/hi)/(1/lo-1/hi)}}return[v/t.btc,n/t.n]}

function run(S,d,T=S.T){
 const p=x=>x/100;
 const active=S.act+(d==='W'?S.wayDelay:d==='D'?S.dsDelay:0),half=S.half*(d==='W'?1+p(S.waySlow):1),since=Math.max(0,T-active);
 const pace=1-2**(-since/half);                                     // share of willing owners who have tried to move
 let room=since*DAYS*144e6*p(S.block)/VB_MOVE;                      // coins the allowed block space could have moved
 const o={danger:0,coins:0,rely:0,alt:0,strong:0,bare:0,legacy:0,marked:0,locked:0,willB:0,movB:0,willN:0,movN:0,allB:0,allN:0,room};
 const X=10**S.minCoin,fast=S.kind==='fast',eB=p(S.expBare),eL=p(S.expLeg),k=p(S.backup);
 for(const t of TIERS){
  const keep=Math.max(0,1-S.dorm*1e6*DORM[t.id]/t.btc),V=t.btc*keep,N=t.n*keep,b=p(S['b'+t.id]),r=p(S['r'+t.id]);
  const refuse=b*r,flex=b*(1-r);                                    // people who want bare k1: refuse P-521, or would accept it
  const bareShare=d==='W'?0:refuse+flex*(d==='X'?1-p(S.strict):d==='D'?1-p(S.nudge):1);
  const hold=d==='W'?refuse:0,will=1-hold;                          // hold: stay on today's addresses for good
  const got=Math.min(N*will*pace,room);room-=got;const moved=N*will>0?got/(N*will):0;
  const strong=(1-hold-bareShare)*moved,bare=bareShare*moved,legacy=hold+will*(1-moved);
  const dBare=eB+(fast?(1-eB)*(1-k):0),dLeg=fast?1:eL;              // share an attacker can take, or that its owner can't spend safely
  const share=bare*dBare+legacy*dLeg,[av,an]=above(t,X);
  o.danger+=V*share*av;o.coins+=N*share*an;o.rely+=V*(bare+legacy);o.alt+=V*(strong+bare*k);
  o.strong+=V*strong;o.bare+=V*bare;o.legacy+=V*legacy;o.marked+=V*(legacy+(d==='D'?bare:0));o.locked+=V*(legacy+bare*(1-k));
  o.willB+=V*will;o.movB+=V*will*moved;o.willN+=N*will;o.movN+=got;o.allB+=V;o.allN+=N}
 return o}

const gap=(S,r=S.rival)=>run(S,'W').danger-run(S,r).danger;         // below zero: Waystone leaves less in danger
const lead=(g,r)=>g<-TIE?'W':g>TIE?(r||'H'):'T';
function when(S,d,key){for(let T=0;T<=240;T++){const o=run(S,d,T);if(o['will'+key]>0&&o['mov'+key]/o['will'+key]>=.9)return T}return null}

// ---------- checks, run in the page and before release ----------
function checks(){
 let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647,R=[];
 const any=(o={})=>{const S={...START};for(const k of['expBare','expLeg','backup','strict','nudge','bL','bM','bS','rL','rM','rS'])S[k]=rnd()*100;S.T=rnd()*72;S.act=3+rnd()*45;S.half=1+rnd()*35;S.block=5+rnd()*95;S.minCoin=-3+rnd()*7;S.dorm=rnd()*6;S.kind=rnd()<.5?'fast':'slow';S.dsDelay=0;return{...S,...o}};
 const all=(n,f)=>{for(let i=0;i<n;i++)if(!f(any()))return false;return true},near=(a,b,e=1)=>Math.abs(a-b)<=e;
 R.push(['Every bitcoin is counted once: stronger keys + bare k1 + today\'s addresses = total',all(300,S=>['W','H','X','D'].every(d=>{const o=run(S,d);return near(o.strong+o.bare+o.legacy,o.allB)}))]);
 R.push(['Before activation, every option gives the same answer',all(300,S=>{const q={...S,T:S.act*rnd()};return near(run(q,'W').danger,run(q,'H').danger)&&near(run(q,'W').danger,run(q,'D').danger)})]);
 R.push(['If nobody wants bare k1, the options are identical',all(300,S=>{const q={...S,bL:0,bM:0,bS:0};return near(run(q,'W').danger,run(q,'H').danger)&&near(run(q,'W').danger,run(q,'X').danger)})]);
 R.push(['Payments moved never exceed the block space allowed',all(300,S=>['W','H','X','D'].every(d=>{const o=run(S,d);return o.movN<=o.room+1}))]);
 R.push(['Fast-break tipping point matches the hand-worked formula: refusal = known keys + (1 − known keys) × (1 − backups)',[[20,90],[25,100],[60,50],[0,100]].every(([e,k])=>{const F={...START,T:4000,act:1,half:1,block:100,kind:'fast',expBare:e,backup:k},want=e+(100-e)*(100-k)/100;let a=0,b=100;for(let i=0;i<40;i++){const r=(a+b)/2;gap({...F,rL:r,rM:r,rS:r},'H')<0?a=r:b=r}return near(a,want,.05)})]);
 R.push(['If strict defaults win over everyone willing, Hashstone is never worse, given equal timing and equal key habits',all(300,S=>gap({...S,strict:100,expLeg:S.expBare},'X')>=-1)]);
 return R}
if(typeof module!=='undefined')module.exports={run,gap,lead,when,checks,START,TIERS,above};
