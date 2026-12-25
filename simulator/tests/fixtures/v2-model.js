// ================= Bitcoin migration simulator, version 2: model =================
// Measured: every unspent output at block 978,959 (6 Dec 2026). Band = [low BTC, high BTC, outputs, BTC]
const BANDS=[[.001,.01,21599283,74342.17604256],[.01,.1,11900277,376982.83052752],[.1,1,4148181,1233870.09232526],[1,10,914003,2272068.66751207],[10,100,141891,4601054.21281538],[100,1e3,20802,5659846.25825056],[1e3,1e4,1978,4313800.47121433],[1e4,1e5,62,1449166.80556407],[1e5,1e6,1,130010.078365]];
const DUST={n:123177979,btc:10378.66921557},ALL={n:161904457,btc:20121519.84183232};
const GROUPS=[{id:'L',name:'100 BTC or more',b:[5,6,7,8],dorm:.06},{id:'M',name:'1 to 100 BTC',b:[3,4],dorm:.90},{id:'S',name:'0.001 to 1 BTC',b:[0,1,2],dorm:.04}];
for(const g of GROUPS){g.n=g.b.reduce((a,i)=>a+BANDS[i][2],0);g.btc=g.b.reduce((a,i)=>a+BANDS[i][3],0)}
const DAYS=30.4,VB_FIRST=120,VB_LATER=128;     // days a month; vB to move an output in; vB for a later move from bare k1 to stronger keys
const SIZE_EXP={L:22.2,M:17.3,S:13.3};         // derived: exposed share by size at block 980,871, less never-moving BTC

// Options: rule = ban or allow bare k1; def = strict wallet defaults; lab = public address classes
const OPT={W:{rule:'ban',def:0,lab:0},H:{rule:'allow',def:0,lab:0},HX:{rule:'allow',def:1,lab:0},D:{rule:'allow',def:0,lab:1},DX:{rule:'allow',def:1,lab:1}};

const START={T:48,target:90,weight:50,tie:50,minBand:0,                         // tie in thousands of BTC
 act:12,wAct:0,dAct:0,ready:6,wReady:0,half:9,wSlow:0,block:30,
 bL:20,bM:20,bS:20,stay:0,holdMode:'linked',hold:25,holdFix:5,temp:50,come:18,later:10,
 single:50,covS:80,covO:50,accept:90,defStart:0,vis:0,strictUse:80,
 expMode:'flat',exp:20,bareX:1,hyg:0,backup:90,backupPub:90,dorm:2};
// Version 1 behaviour expressed in version 2 settings
const V1={...START,T:36,weight:100,ready:0,dAct:3,vis:10,bL:10,bM:30,bS:60,temp:0,later:0,single:100,covS:80,accept:100,minBand:0};

const p=x=>x/100,clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const coverage=S=>p(S.single)*p(S.covS)+(1-p(S.single))*p(S.covO);
function holdout(S,g){const b=p(S['b'+g])*(1-p(S.stay));return S.holdMode==='linked'?b*p(S.hold):Math.min(b,p(S.holdFix))}   // share of the size group's pool
const expo=(S,g,t)=>p(S.expMode==='size'?SIZE_EXP[g]:S.exp)*(1-p(S.hyg))**(t/12);
const startOf=(S,o,shift=0)=>{const w=o==='W',d=OPT[o].lab;return S.act+S.ready+(w?S.wAct+S.wReady:0)+(d?S.dAct:0)+shift};
const poolOf=(S,g)=>1-Math.min(1,S.dorm*1e6*g.dorm/g.btc);

// Monthly steps. Returns one record for each whole month 0..end.
// People, as shares of a size group: rest (choose stronger keys), flex (prefer bare k1, would accept stronger), temp and perm holdouts, stay (never move)
function sim(S,o,end,shift=0){
 const O=OPT[o],ban=O.rule==='ban',s0=startOf(S,o,shift),half=S.half*(ban?1+p(S.wSlow):1),A=GROUPS.map(g=>{
  const keep=poolOf(S,g),V=g.btc*keep,N=g.n*keep,b=p(S['b'+g.id])*(1-p(S.stay)),h=holdout(S,g.id),ab=g.b.filter(i=>i>=S.minBand);
  return{g,V,N,avB:ab.reduce((a,i)=>a+BANDS[i][3],0)/g.btc,avN:ab.reduce((a,i)=>a+BANDS[i][2],0)/g.n,
   stay:p(S.stay),wait:{rest:1-p(S.stay)-b,flex:b-h,temp:h*p(S.temp),perm:h*(1-p(S.temp))},      // haven't tried to move
   q:{rest:0,flex:0,temp:0,perm:0},                                                              // want to move, waiting for block space
   strong:0,bare:{flex:0,temp:0,perm:0},lq:0}});                                                 // on P2MR; lq = queue for later moves
 const out=[],conv=t=>{const d=O.def&&t>=s0+S.defStart?coverage(S)*p(S.accept):0,l=O.lab?p(S.vis):0;return 1-(1-d)*(1-l)};
 const rec=t=>{const r={t,movB:0,movN:0,strongB:0,strongN:0,bareB:0,bareN:0,legB:0,legN:0,willB:0,pubB:0,pubN:0,impB:0,impN:0,pubAB:0,pubAN:0,impAB:0,impAN:0,allB:0,allN:0,noWayB:0,laterB:0,back:0};
  for(const a of A){const e=expo(S,a.g.id,t),eB=Math.min(1,e*S.bareX),k=p(S.backup),kP=p(S.backupPub),bare=a.bare.flex+a.bare.temp+a.bare.perm,moved=a.strong+bare,leg=1-moved;
   const pub=leg*e+bare*eB,imp=leg*(1-e)+bare*(1-eB)*(1-k);
   r.allB+=a.V;r.allN+=a.N;r.movB+=a.V*moved;r.movN+=a.N*moved;r.strongB+=a.V*a.strong;r.strongN+=a.N*a.strong;r.bareB+=a.V*bare;r.bareN+=a.N*bare;r.legB+=a.V*leg;r.legN+=a.N*leg;
   r.pubB+=a.V*pub*a.avB;r.pubN+=a.N*pub*a.avN;r.impB+=a.V*imp*a.avB;r.impN+=a.N*imp*a.avN;
   r.pubAB+=a.V*pub;r.pubAN+=a.N*pub;r.impAB+=a.V*imp;r.impAN+=a.N*imp;
   r.noWayB+=a.V*(leg+bare*(eB*(1-kP)+(1-eB)*(1-k)));r.back+=a.V*bare*(eB*kP+(1-eB)*k);r.laterB+=a.V*(a.done||0);
   r.willB+=a.V*(1-a.stay-(ban?a.wait.perm+a.wait.temp:0))}
  out.push(r)};
 rec(0);
 for(let t=0;t<end;t++){
  const dt=clamp(t+1-s0,0,1);
  if(dt>0){
   const go=1-2**(-dt/half),come=S.come>0?1-2**(-dt/S.come):1,lat=1-(1-p(S.later))**(dt/12),c=conv(t+1-dt/2);let room=dt*DAYS*144e6*p(S.block);   // vB this month; unused space isn't carried over
   for(const a of A){                                       // temporary holdouts come round, before and after moving
    const x=a.wait.temp*come;a.wait.temp-=x;a.wait.flex+=x;const y=a.bare.temp*come;a.bare.temp-=y;a.bare.flex+=y;const z=a.q.temp*come;a.q.temp-=z;a.q.flex+=z;
    for(const s of['rest','flex','temp','perm']){if(ban&&(s==='temp'||s==='perm'))continue;const m=a.wait[s]*go;a.wait[s]-=m;a.q[s]+=m}}
   for(const a of A){                                       // first moves, largest outputs first
    const want=a.q.rest+a.q.flex+a.q.temp+a.q.perm;if(want<=0||a.N<=0)continue;const f=Math.min(1,room/(want*a.N*VB_FIRST));room-=f*want*a.N*VB_FIRST;
    for(const s in a.q){const m=a.q[s]*f;a.q[s]-=m;if(s==='rest'||ban)a.strong+=m;else if(s==='flex'){a.strong+=m*c;a.bare.flex+=m*(1-c)}else a.bare[s]+=m}}
   if(!ban)for(const a of A){                               // later voluntary moves out of bare k1 use what block space is left
    const want=a.lq+(a.bare.flex-a.lq)*lat;if(want<=0||a.N<=0)continue;const m=want*Math.min(1,room/(want*a.N*VB_LATER));room-=m*a.N*VB_LATER;a.bare.flex-=m;a.strong+=m;a.lq=want-m;a.done=(a.done||0)+m}
   out.room=Math.min(out.room??Infinity,room)}
  rec(t+1)}
 return out}

const score=(r,w)=>r.pubB+p(w)*r.impB;                      // the one combined number, with its weight visible
// Highest share each milestone can ever reach with these choices
function limit(S,o,kind){let v=0,all=0;for(const g of GROUPS){const V=g.btc*poolOf(S,g),h=holdout(S,g.id),perm=h*(1-p(S.temp)),b=p(S['b'+g.id])*(1-p(S.stay)),st=p(S.stay),ban=OPT[o].rule==='ban';all+=V;
  const c=1-(1-(OPT[o].def?coverage(S)*p(S.accept):0))*(1-(OPT[o].lab?p(S.vis):0));
  if(kind==='moved')v+=V*(1-st-(ban?perm:0));else if(ban)v+=V*(1-st-perm);else if(S.later>0)v+=V*(1-st-perm);else v+=V*(1-st-b+(b-perm)*c)}return v/all}   // the last case is an upper bound
const FAR=1200;
function milestone(S,o,kind,tgt=S.target,shift=0){const x=p(tgt);if(kind!=='willing'&&limit(S,o,kind)<x-1e-9)return{month:null,why:'never'};
 let end=120;for(;;){const R=sim(S,o,end,shift);for(const r of R){const v=kind==='moved'?r.movB/r.allB:kind==='strong'?r.strongB/r.allB:r.willB>0?r.movB/r.willB:0;if(v>=x-1e-9)return{month:r.t,why:r.t>120?'beyond':'ok'}}
  if(end>=FAR)return{month:null,why:'never'};end=FAR}}

// Head start: the gap between start dates at which option o and Waystone leave the same amount at risk at month T.
// Positive = months o must start sooner; negative = months it could start later. Exact crossing by bisection. off = a tie band in BTC, reported separately.
function headStart(S,o,T=S.T,m='score',off=0){
 if(T<=startOf(S,o))return{v:null,why:'same'};                         // the option hasn't started, so nothing can be compared
 const own=S.wAct+S.wReady,f=r=>m==='score'?score(r,S.weight):r.legB+r.bareB,R=f(sim(S,o,T)[T]),g=x=>f(sim(S,'W',T,x-own)[T])-R-off;   // g rises as Waystone starts later
 const lo=-(S.act+S.ready),hi=Math.max(lo+1,T-S.act-S.ready);                // from "Waystone starts today" to "Waystone hasn't started by month T"
 const gl=g(lo),gh=g(hi);if(Math.abs(gh-gl)<1)return{v:null,why:'same'};if(gh<0)return{v:null,why:'none'};if(gl>=0)return{v:null,why:'under'};
 let a=lo,b=hi;for(let i=0;i<14;i++){const c=(a+b)/2;g(c)<0?a=c:b=c}return{v:(a+b)/2,why:'ok'}}
// Weights at which two options swap order at month T (the combined score is a straight line in the weight)
function swap(S,a,b){const x=sim(S,a,S.T)[S.T],y=sim(S,b,S.T)[S.T],p0=x.pubB-y.pubB,i0=x.impB-y.impB,w=-100*p0/i0;return{w:w>0&&w<100?w:null,first:p0<0||(p0===0&&i0<0)?a:b,last:p0+i0<0?a:b,same:Math.abs(p0)<1&&Math.abs(i0)<1}}

// ================= regression tests =================
function tests(v1,N=60){
 const R=[],T=(name,ok,note='')=>R.push([name,!!ok,note]),near=(a,b,e=1)=>Math.abs(a-b)<=e;
 let seed=11;const u=()=>(seed=seed*16807%2147483647)/2147483647,pick=(a,b)=>a+(b-a)*u();
 const any=()=>({...START,T:Math.round(pick(0,120)),weight:pick(0,100),minBand:Math.floor(pick(0,8)),act:Math.round(pick(3,36)),wAct:Math.round(pick(-12,24)),dAct:Math.round(pick(-12,24)),ready:Math.round(pick(0,18)),wReady:Math.round(pick(-6,12)),half:pick(1,36),wSlow:pick(-50,150),block:pick(3,100),bL:pick(0,100),bM:pick(0,100),bS:pick(0,100),stay:pick(0,40),holdMode:u()<.5?'linked':'fixed',hold:pick(0,100),holdFix:pick(0,40),temp:pick(0,100),come:pick(1,60),later:pick(0,60),single:pick(0,100),covS:pick(0,100),covO:pick(0,100),accept:pick(0,100),defStart:Math.round(pick(0,24)),vis:pick(0,100),expMode:u()<.5?'flat':'size',exp:pick(0,100),bareX:pick(0,3),hyg:pick(0,60),backup:pick(0,100),backupPub:pick(0,100),dorm:pick(0,6)});
 const IDS=Object.keys(OPT);
 if(v1){const F=[['W','W',3616553,723311],['H','H',3708261,1181847],['X','HX',3194700,815018],['D','D',4346977,1256792]];
  T('Version 1 code still gives its eight published totals',F.every(([a,,f,s])=>near(v1.run({...v1.START,kind:'fast'},a).danger,f)&&near(v1.run({...v1.START,kind:'slow'},a).danger,s)));
  }{const F=[['W','W',3616553,723311],['H','H',3708261,1181847],['X','HX',3194700,815018],['D','D',4346977,1256792]];
  T('Version 2 with version 1 settings gives version 1\'s eight totals',F.every(([,o,f,s])=>{const r=sim(V1,o,36)[36];return near(score(r,100),f)&&near(score(r,0),s)}));
  const M=[['W',51,51],['H',42,null],['HX',42,62],['D',45,null]];
  T('Common-pool milestones: Waystone 51 and 51, Hashstone 42 and never, strict 42 and 62, DoubleStone 45 and never',M.every(([o,a,b])=>milestone(V1,o,'moved',90).month===a&&milestone(V1,o,'strong',90).month===b));
  const w=sim(V1,'W',42)[42];T('Waystone at month 42: 90% of willing BTC but only 85.57% of the common pool',milestone(V1,'W','willing',90).month===42&&near(100*w.movB/w.allB,85.57,.005));
  const c={...V1,T:24,half:2,block:5,covS:100,bL:0,bM:0,bS:50,hold:50},a=sim(c,'W',24)[24],b=sim(c,'HX',24)[24];
  T('Tight block space with perfect defaults: 21,888,000 outputs each, 17,192,459 against 16,956,355 BTC free of bare k1',near(a.movN,21888000)&&near(b.movN,21888000)&&near(a.movB,17192459)&&near(b.movB,17192459)&&near(a.strongB,17192459)&&near(b.strongB,16956355),'So perfect defaults can still do worse')}
 const V=()=>({...START,T:Math.round(pick(30,90)),wReady:Math.round(pick(-6,12)),wAct:Math.round(pick(-6,6)),hold:pick(0,60),bL:pick(5,60),bM:pick(5,60),bS:pick(5,60)});
 T('Waystone\'s own delays come straight off the head start: they never change the break-even gap itself',[...Array(12)].every(()=>{const S=V(),a=headStart(S,'H'),b=headStart({...S,wAct:0,wReady:0},'H');return a.why===b.why&&(a.v===null||near(a.v,b.v,.02))}));
 T('With one key-exposure rate everywhere, that rate can\'t move the slow-break head start',[...Array(8)].every(()=>{const S={...V(),weight:0},a=headStart({...S,exp:10},'H'),b=headStart({...S,exp:45},'H');return a.why===b.why&&(a.v===null||near(a.v,b.v,.02))}));
 const same=(S,a,b)=>{const x=sim(S,a,120),y=sim(S,b,120);return x.every((r,i)=>Object.keys(r).every(k=>near(r[k],y[i][k],1e-3)))};
 T('DoubleStone equals Hashstone when it starts together and its label has no effect, with and without defaults',[...Array(20)].every(()=>{const S={...any(),dAct:0,vis:0};return same(S,'H','D')&&same(S,'HX','DX')}));
 const all=f=>{for(let i=0;i<N;i++){const S=any();for(const o of IDS)if(!f(S,o,sim(S,o,120)))return false}return true};
 T('BTC and outputs are conserved every month',all((S,o,R)=>R.every(r=>near(r.strongB+r.bareB+r.legB,r.allB,1)&&near(r.strongN+r.bareN+r.legN,r.allN,1))));
 T('The groups never overlap: key public + impaired is never more than BTC on k1 alone',all((S,o,R)=>R.every(r=>r.pubB>=-1e-6&&r.impB>=-1e-6&&r.pubB+r.impB<=r.legB+r.bareB+1)));
 T('Block space is never overspent',all((S,o,R)=>R.room===undefined||R.room>=-1));
 T('Every option is identical until the first one starts',[...Array(N)].every(()=>{const S=any(),e=Math.max(0,Math.floor(Math.min(...IDS.map(o=>startOf(S,o)))));return IDS.every(o=>near(sim(S,o,Math.min(e,120))[Math.min(e,120)].movB,0,1e-6))}));
 T('Reconciliation: pool + never-moving + dust = every bitcoin and every output in the snapshot',(()=>{const r=sim(START,'W',0)[0],d=GROUPS.reduce((a,g)=>[a[0]+g.btc*(1-poolOf(START,g)),a[1]+g.n*(1-poolOf(START,g))],[0,0]);return near(r.allB+d[0]+DUST.btc,ALL.btc,1)&&near(r.allN+d[1]+DUST.n,ALL.n,1)})());
 T('Average output in every size band lies inside the band',BANDS.every(([a,b,n,v])=>v/n>=a&&v/n<=b));
 T('Changing defaults leaves outputs already created alone',(()=>{const S={...START,later:0,temp:0,defStart:24},x=sim(S,'H',42),y=sim(S,'HX',42);return near(x[42].bareB,y[42].bareB,1)&&sim(S,'HX',60)[60].bareB>=y[42].bareB-1})());
 T('Head start found by bisection is a true crossing',[0,50,100].every(w=>{const S={...START,weight:w};return['H','HX'].every(o=>{const h=headStart(S,o);if(h.v===null)return true;const g=x=>score(sim(S,'W',S.T,x)[S.T],w)-score(sim(S,o,S.T)[S.T],w);return g(h.v-.02)<=0&&g(h.v+.02)>=0})}));
 return R}
if(typeof module!=='undefined')module.exports={BANDS,DUST,ALL,GROUPS,OPT,START,V1,sim,score,milestone,limit,headStart,swap,tests,coverage,holdout,poolOf,startOf,SIZE_EXP};
