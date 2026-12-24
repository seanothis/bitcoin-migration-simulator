// ================= Waystone vs Hashstone: Bitcoin migration simulator, version 3: model =================
// MEASURED. Every unspent output at block 978,959 (6 Dec 2026), in whole satoshis: [low, high, outputs, satoshis].
// Bitview data, CC BY 4.0, https://github.com/FF-GardenFn/shrincs-plus-research at af713c3, spend-affordability/data/bands.json
const BANDS=[[1e5,1e6,21599283,7434175604256],[1e6,1e7,11900277,37698283052752],[1e7,1e8,4148181,123387009232526],[1e8,1e9,914003,227206866751207],[1e9,1e10,141891,460105421281538],[1e10,1e11,20802,565984625825056],[1e11,1e12,1978,431380047121433],[1e12,1e13,62,144916680556407],[1e13,1e14,1,13001007836500]];
const DUST={n:123177979,sat:1037866921557},TOTAL={n:161904457,sat:2012151984183232},SAT=1e8;
// MEASURED. Census at block 981,048 (21 Dec 2026), BTC. https://delvingbitcoin.org/t/3834/29
const CENSUS={total:20128047.94,exposed:5617017.06,old:2024170};
// MEASURED. Exposed share by size at block 980,871 (20 Dec 2026), of BTC and of outputs. https://writteninbitcoin.com/en/quantum
// The source's smallest group includes dust, so its output share isn't usable. The next group's is used instead.
const SIZE_BTC=[.282,.20,.159,.176,.50,.195,.223,.335,.335],SIZE_OUT=[.2117,.2117,.1668,.1617,.3884,.1914,.1906,.381,.381];
const GROUPS=[{id:'L',name:'100 BTC or more',b:[5,6,7,8]},{id:'M',name:'1 to 100 BTC',b:[3,4]},{id:'S',name:'0.001 to 1 BTC',b:[0,1,2]}];
// ASSUMED. How never-moving BTC splits by size. 1.69M of the 2.02M is early pay-to-public-key, mostly 50 BTC outputs.
const NEVER=[[4,.90,50],[5,.06,565984625825056/20802/1e8],[2,.04,123387009232526/4148181/1e8]];   // [band, share, BTC per output]
const DAYS=30.4,VB_LATER=128;                                 // DERIVED. A later move from bare k1: one input, one output

const OPT={W:{ban:1},H:{},HX:{def:1},D:{lab:1},DX:{def:1,lab:1}};
const START={T:48,target:90,tie:50,minBand:0,
 act:12,actW:0,actH:0,actD:0,rK:6,rP:6,xW:0,xH:0,half:9,paceW:0,block:30,vb:146,order:'large',
 bL:20,bM:20,bS:20,stay:0,holdMode:'linked',hold:25,holdFix:5,temp:50,come:18,later:10,interim:0,
 single:50,covS:80,covO:50,accept:90,defStart:0,vis:0,strictUse:80,
 expMode:'census',exp:20,bareX:1,rot:0,backup:90,backupPub:90,dorm:2.02};

const p=x=>x/100,clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),sum=a=>a.reduce((x,y)=>x+y,0);
const coverage=S=>p(S.single)*p(S.covS)+(1-p(S.single))*p(S.covO);
const winOver=S=>coverage(S)*p(S.accept);

// ---------- dates. Activation and wallet times can't be negative, so nothing moves before activation ----------
// strong = P-521 and other stronger-key wallets in production; bare = bare-k1 wallets in production. at = replace the activation month.
function dates(S,o,at){const O=OPT[o],w=O.ban,off=w?S.actW:S.actH+(O.lab?S.actD:0),x=w?S.xW:S.xH;
 const act=Math.max(0,at===undefined?S.act+off:at),rS=Math.max(0,S.rP+x),rB=w?Infinity:Math.max(0,S.rK+x);
 return{act,strong:act+rS,bare:act+rB,first:act+Math.min(rS,rB),lag:Math.min(rS,rB),def:O.def?act+rS+S.defStart:Infinity}}

// ---------- the common starting pool, band by band ----------
const memo=new WeakMap();
function pool(S){let P=memo.get(S);if(P)return P;
 const outB=BANDS.map(()=>0),outN=BANDS.map(()=>0);for(const[i,s,avg]of NEVER){outB[i]=S.dorm*1e6*s;outN[i]=outB[i]/avg}
 const hid=S.dorm>0?Math.min(1,CENSUS.old/(S.dorm*1e6)):0;                      // never-moving BTC beyond the 2.02M that is old and exposed is taken as hidden
 const V=BANDS.map((b,i)=>b[3]/SAT-outB[i]),N=BANDS.map((b,i)=>b[2]-outN[i]);
 const one=S.expMode==='free'?p(S.exp):Math.max(0,CENSUS.exposed-S.dorm*1e6*hid)/(CENSUS.total-S.dorm*1e6);
 const eB=BANDS.map((b,i)=>S.expMode==='size'?clamp((SIZE_BTC[i]*b[3]/SAT-outB[i]*hid)/V[i],0,1):one),eN=BANDS.map((b,i)=>S.expMode==='size'?clamp((SIZE_OUT[i]*b[2]-outN[i]*hid)/N[i],0,1):one);
 const g=GROUPS.map(G=>{const v=sum(G.b.map(i=>V[i])),n=sum(G.b.map(i=>N[i])),w=(f,A,tot,cut)=>sum(G.b.filter(i=>!cut||i>=S.minBand).map(i=>A[i]*f(i)))/tot;
  const bx=e=>i=>Math.min(1,e[i]*S.bareX),k=c=>({B:w(()=>1,V,v,c),N:w(()=>1,N,n,c),eB:w(i=>eB[i],V,v,c),eN:w(i=>eN[i],N,n,c),xB:w(bx(eB),V,v,c),xN:w(bx(eN),N,n,c)});
  return{id:G.id,V:v,N:n,all:k(0),cut:k(1)}});
 P={g,V:sum(g.map(a=>a.V)),N:sum(g.map(a=>a.N)),outB:sum(outB),outN:sum(outN),rate:one,bandV:V,bandN:N,eB,eN};memo.set(S,P);return P}

// ---------- who is a Waystone holdout: would use Hashstone, rejects every Waystone key type ----------
// Shares of each size group's pool. "fixed" keeps the total the same and spreads it across BTC that prefers bare k1.
function people(S){const P=pool(S),st=p(S.stay),b=P.g.map(a=>p(S['b'+a.id])*(1-st)),avail=sum(P.g.map((a,i)=>a.V*b[i])),want=p(S.holdFix)*P.V;
 const f=S.holdMode==='linked'?p(S.hold):avail>0?Math.min(1,want/avail):0;
 return{b,h:b.map(x=>x*f),pref:avail,hold:avail*f,ok:S.holdMode==='linked'||want<=avail+1e-6,max:avail/P.V}}

// ---------- month by month ----------
// People, as shares of a size group: 0 want stronger keys; 1 want stronger keys but use bare k1 until those wallets exist;
// 2 prefer bare k1, would accept stronger; 3 holdout who comes round; 4 holdout for good. "stay" never moves under any option.
// k = steps per month (only used to test the monthly step). at = activation month to use instead of the setting.
function sim(S,o,end,at,k=1){
 const O=OPT[o],ban=!!O.ban,d=dates(S,o,at),h=1/k,half=S.half*(ban?1+p(S.paceW):1),P=pool(S),H=people(S),int=ban?0:p(S.interim),win=O.def?winOver(S):0,see=O.lab?p(S.vis):0;
 const st=p(S.stay),noH=1-p(S.backup),noP=1-p(S.backupPub),shared=S.order==='shared',full=h*DAYS*144e6,cap=full*p(S.block),rr=S.rot>0?1-(1-p(S.rot))**(h/12):0;
 const A=P.g.map((a,i)=>{const rest=1-st-H.b[i];return{V:a.V,N:a.N,f:a.all,c:a.cut,wait:[rest*(1-int),rest*int,H.b[i]-H.h[i],H.h[i]*p(S.temp),H.h[i]*(1-p(S.temp))],q:[0,0,0,0,0],bare:[0,0,0,0,0],lq1:0,lq2:0,w1:0,w2:0,strong:0,rot:1,bro:1,done:0,turned:0,hidN:0}});
 const out=[];let vFirst=0,vLater=0,vRot=0,peak=0,over=0;
 const rec=t=>{const r={t,allB:P.V,allN:P.N,movB:0,movN:0,strongB:0,strongN:0,bareB:0,bareN:0,legB:0,legN:0,pathB:0,pathN:0,onlyB:0,onlyN:0,slowB:0,slowN:0,stuckB:0,stuckN:0,pubB:0,pubN:0,hidB:0,hidN:0,safeB:0,safeN:0,laterB:0,laterN:0,rotB:0,rotN:0,vFirst,vLater,vRot,peak};
  for(const s of A){const{V,N,f,c}=s,b=s.bare[1]+s.bare[2]+s.bare[3]+s.bare[4],m=s.strong+b,leg=1-m,vis=(leg-st)*s.rot+st,xB=f.xB*s.bro,xN=f.xN*s.bro,yB=c.xB*s.bro,yN=c.xN*s.bro;   // after any key hiding
   r.movB+=V*m;r.movN+=N*m;r.strongB+=V*s.strong;r.strongN+=N*s.strong;r.bareB+=V*b;r.bareN+=N*b;r.legB+=V*leg;r.legN+=N*leg;
   r.onlyB+=V*(leg+b*(xB*noP+(1-xB)*noH));r.onlyN+=N*(leg+b*(xN*noP+(1-xN)*noH));                                       // k1 is the only path the owner can use
   r.pubB+=V*(vis*f.eB+b*xB);r.pubN+=N*(vis*f.eN+b*xN);r.hidB+=V*(leg-vis*f.eB+b*(1-xB)*noH);r.hidN+=N*(leg-vis*f.eN+b*(1-xN)*noH);   // key public; key hidden with no backup
   r.slowB+=V*(vis*c.eB+b*yB);r.slowN+=N*(vis*c.eN+b*yN);r.stuckB+=V*(leg*c.B-vis*c.eB+b*(c.B-yB)*noH);r.stuckN+=N*(leg*c.N-vis*c.eN+b*(c.N-yN)*noH);   // the same two, for coins worth attacking
   r.safeB+=V*b*(1-xB)*(1-noH);r.safeN+=N*b*(1-xN)*(1-noH);r.laterB+=V*s.done;r.laterN+=N*s.done;r.rotB+=V*s.turned;r.rotN+=N*s.hidN}
  r.pathB=r.legB+r.bareB;r.pathN=r.legN+r.bareN;out.push(r)};
 rec(0);
 for(let n=0;n<end*k;n++){const t=n*h,dS=clamp(t+h-d.strong,0,h),dB=clamp(t+h-d.bare,0,h),dM=Math.max(dS,dB),was=vFirst+vLater+vRot;let room=cap*dM/h;
  if(dM>0){
   const G=x=>1-2**(-x/half),g=ban?[G(dS),0,G(dS),0,0]:[G(dS),G(dM),G(dB),G(dB),G(dB)],come=1-2**(-dS/S.come),lat=1-(1-p(S.later))**(dS/12),catchUp=1-2**(-dS/S.half);
   for(const s of A){
    for(const x of[s.wait,s.q,s.bare]){const y=x[3]*come;x[3]-=y;x[2]+=y}                                                  // 1. some holdouts come round, once stronger-key wallets exist
    s.w2=s.lq2+Math.max(0,s.bare[2]-s.lq2)*lat;s.w1=s.lq1+Math.max(0,s.bare[1]-s.lq1)*catchUp;                              //    later upgrades are sized on the balance before this month's first moves
    for(let j=0;j<5;j++){const m=s.wait[j]*g[j];s.wait[j]-=m;s.q[j]+=m}}                                                    // 2. willing owners decide to move
   const need=A.map(s=>(s.q[0]+s.q[1]+s.q[2]+s.q[3]+s.q[4])*s.N*S.vb),tot=need[0]+need[1]+need[2],even=tot>0?Math.min(1,room/tot):0;
   const c=dB>0?1-(1-win*Math.min(1,clamp(t+h-d.def,0,h)/dB))*(1-see*Math.min(1,dS/dB)):1,ready=dM>0?dS/dM:0;
   for(let i=0;i<3;i++){if(need[i]<=0)continue;const s=A[i],f=shared?even:Math.min(1,Math.max(0,room)/need[i]),u=f*need[i],old=s.bare[1]+s.bare[2]+s.bare[3]+s.bare[4];if(!shared)room-=u;vFirst+=u;           // 3. first moves
    for(let j=0;j<5;j++){const m=s.q[j]*f;s.q[j]-=m;const go=ban||j===0?1:j===1?ready:j===2?c:0;s.strong+=m*go;s.bare[j]+=m*(1-go)}
    const now=s.bare[1]+s.bare[2]+s.bare[3]+s.bare[4];if(now>0)s.bro=(s.bro*old+now-old)/now}                           //    new bare-k1 coins arrive at the starting public-key rate
   if(shared)room-=even*tot;
   if(!ban){const nl=A.map(s=>(s.w1+s.w2)*s.N*VB_LATER),tl=nl[0]+nl[1]+nl[2],el=tl>0?Math.min(1,Math.max(0,room)/tl):0;                                      // 4. later upgrades use what is left
    for(let i=0;i<3;i++){if(nl[i]<=0)continue;const s=A[i],f=shared?el:Math.min(1,Math.max(0,room)/nl[i]),u=f*nl[i],a=s.w1*f,b=s.w2*f;if(!shared)room-=u;vLater+=u;s.bare[1]-=a;s.bare[2]-=b;s.lq1=s.w1-a;s.lq2=s.w2-b;s.strong+=a+b;s.done+=a+b}
    if(shared)room-=el*tl}}
  if(rr>0){let left=Math.max(0,room)+cap*(1-dM/h);                                                                            // 5. owners whose k1 key is public move to a fresh address of the same type, at a cost
   for(const s of A){const b=s.bare[1]+s.bare[2]+s.bare[3]+s.bare[4],leg=Math.max(0,1-s.strong-b-st),w=leg*s.rot*rr,z=b*s.bro*rr,v=s.N*(w*s.f.eN*S.vb+z*s.f.xN*VB_LATER);if(v<=0)continue;
    const f=Math.min(1,left/v);left-=f*v;vRot+=f*v;s.turned+=f*(w*s.f.eB+z*s.f.xB);s.hidN+=f*(w*s.f.eN+z*s.f.xN);s.rot*=1-rr*f;s.bro*=1-rr*f}}
  const used=vFirst+vLater+vRot-was;peak=Math.max(peak,used/full);over=Math.max(over,used-cap);if((n+1)%k===0)rec((n+1)/k)}
 out.over=over;out.waiting=A.reduce((a,s)=>a+s.V*[...s.wait,...s.q].reduce((x,y)=>x+y,0),0);return out}
const KIND={slow:r=>r.slowB,fast:r=>r.slowB+r.stuckB,path:r=>r.pathB,only:r=>r.onlyB};

// ---------- milestones: how high can a share ever go, and when is the target reached ----------
const FAR=3000;
function ceiling(S,o,kind){const st=p(S.stay),P=pool(S),H=people(S),perm=sum(P.g.map((a,i)=>a.V*H.h[i]))*(1-p(S.temp))/P.V;
 if(kind==='moved')return 1-st-(OPT[o].ban?perm:0);if(OPT[o].ban||S.later>0)return 1-st-perm;
 const R=sim(S,o,FAR);return R[FAR].strongB/P.V}                                       // nobody upgrades later: follow the coins themselves until everyone willing has moved
// why: ok = inside the 120 months shown; beyond = later than that; approach = gets ever closer, never arrives; never = stops short; late = after month 3,000
function milestone(S,o,kind,tgt=S.target){const base=kind==='willing'?'moved':kind,top=ceiling(S,o,base),x=kind==='willing'?p(tgt)*top:p(tgt),f=r=>(base==='moved'?r.movB:r.strongB)/r.allB;
 if(top<x-1e-9)return{month:null,why:'never',top};if(top<=x+1e-9)return{month:null,why:'approach',top};
 for(const end of[120,FAR]){const r=sim(S,o,end).find(r=>f(r)>=x);if(r)return{month:r.t,why:r.t>120?'beyond':'ok',top}}return{month:null,why:'late',top}}

// ---------- timing: both directions ----------
// Everything an option could have done by month T, for every activation month from today (0) to T.
// With no key hiding the model doesn't depend on the calendar, so one run gives them all.
const store=new WeakMap();
function byStart(S,o,T){let m=store.get(S);if(!m)store.set(S,m={});const key=o+T;if(m[key])return m[key];
 let a;if(S.rot>0)a=[...Array(T+1)].map((_,i)=>sim(S,o,T,i)[T]);else{const L='L'+o,R=m[L]&&m[L].length>T?m[L]:(m[L]=sim(S,o,Math.max(T,120),0));a=[...Array(T+1)].map((_,i)=>R[T-i])}return m[key]=a}
// dir 'W': the other option keeps its date and Waystone's moves. dir 'O': Waystone keeps its date and the other option's moves.
// Returns the start month (first wallets in production) at which both leave the same balance, give or take off BTC, or says why there isn't one.
function cross(S,o,kind,dir='W',T=S.T,off=0,exact=true){
 const f=KIND[kind],mv=dir==='W'?'W':o,fx=dir==='W'?o:'W',dm=dates(S,mv),df=dates(S,fx),fixed=sim(S,fx,T)[T],F=f(fixed),sg=dir==='W'?1:-1;
 const run=byStart(S,mv,T),g=r=>sg*(f(r)-F)-off,v=run.map(g),lag=dm.lag,eps=.5,base={fixed:df.first,now:dm.first,floor:lag};             // g > 0: Waystone leaves more
 const idle=run.every(r=>r.movB<eps)&&fixed.movB<eps;if(idle)return{...base,why:'idle'};
 if(v.every(x=>Math.abs(x)<eps))return{...base,why:'equal'};
 const hits=[];for(let i=0;i<T;i++)if((v[i]<0&&v[i+1]>=0)||(v[i]>0&&v[i+1]<=0)||(v[i]===0&&i===0&&v[1]!==0))hits.push(i);
 const real=hits.filter(i=>!(Math.abs(v[i+1])<eps&&run[i+1].movB<eps&&fixed.movB<eps));
 if(!real.length)return{...base,why:v.some(x=>x>eps)?(v.some(x=>x<-eps)?'none':'Wmore'):hits.length||fixed.movB<eps?'edge':'Wless',short:Math.min(...v.map(Math.abs)),today:v[0]};
 const i=real.reduce((a,j)=>Math.abs(j+.5+lag-dm.first)<Math.abs(a+.5+lag-dm.first)?j:a);let a=i,b=i+1,va=v[i];
 if(exact)for(let j=0;j<13;j++){const c=(a+b)/2,x=g(sim(S,mv,T,c)[T]);if((x<0)===(va<0)){a=c;va=x}else b=c}else{const x=a+va/(va-v[i+1]);a=b=x}
 const at=(a+b)/2+lag;return{...base,why:'ok',date:at,gap:dir==='W'?at-df.first:df.first-at,spare:at-dm.first,many:real.length>1}}   // gap = months Waystone starts after the other option; spare = months the moving option could slip from its set date
// What the selected dates give, with the tie band applied
function outcome(S,o,kind,T=S.T){const f=KIND[kind],w=f(sim(S,'W',T)[T]),x=f(sim(S,o,T)[T]),d=x-w;return{w,x,d,lead:Math.abs(d)<=S.tie*1e3?'tie':d>0?'W':o}}
// Share of eligible bare-k1 BTC that wallet defaults must win over for the two to be level
function reachNeeded(S,kind,T=S.T,lab=''){const f=KIND[kind],w=f(sim(S,'W',T)[T]),g=c=>f(sim({...S,single:100,covS:c,accept:100},lab+'HX',T)[T])-w,a=g(0),b=g(100);if((a<0)===(b<0))return{v:null,lead:a>0?'W':'HX'};let l=0,h=100;for(let i=0;i<14;i++){const c=(l+h)/2;(g(c)<0)===(a<0)?l=c:h=c}return{v:(l+h)/2}}
if(typeof module!=='undefined')module.exports={BANDS,DUST,TOTAL,CENSUS,GROUPS,NEVER,SAT,OPT,START,KIND,VB_LATER,DAYS,pool,people,dates,sim,ceiling,milestone,cross,outcome,reachNeeded,byStart,coverage,winOver};
