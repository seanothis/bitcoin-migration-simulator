// ================= Waystone vs Hashstone: Bitcoin migration simulator, version 3.1: model =================
// MEASURED. Every unspent output at block 978,959 (6 Dec 2026), in whole satoshis: [low, high, outputs, satoshis].
// Bitview data, CC BY 4.0, https://github.com/FF-GardenFn/shrincs-plus-research at af713c3, spend-affordability/data/bands.json
const BANDS=[[1e5,1e6,21599283,7434175604256],[1e6,1e7,11900277,37698283052752],[1e7,1e8,4148181,123387009232526],[1e8,1e9,914003,227206866751207],[1e9,1e10,141891,460105421281538],[1e10,1e11,20802,565984625825056],[1e11,1e12,1978,431380047121433],[1e12,1e13,62,144916680556407],[1e13,1e14,1,13001007836500]];
const DUST={n:123177979,sat:1037866921557},TOTAL={n:161904457,sat:2012151984183232},SAT=1e8;
// MEASURED. Census at block 981,048 (21 Dec 2026), BTC. https://delvingbitcoin.org/t/3834/29
const CENSUS={total:20128047.94,exposed:5617017.06,old:2024170};
// MEASURED. Exposed share by size at block 980,871 (20 Dec 2026), of BTC and of outputs. https://writteninbitcoin.com/en/quantum
// The source's smallest group includes outputs under 0.001 BTC, so its output share isn't usable. The next group's is copied
// instead. That affects about 56% of the outputs in the pool, so treat output counts by size as rough.
const SIZE_BTC=[.282,.20,.159,.176,.50,.195,.223,.335,.335],SIZE_OUT=[.2117,.2117,.1668,.1617,.3884,.1914,.1906,.381,.381];
const GROUPS=[{id:'L',name:'100 BTC or more',b:[5,6,7,8]},{id:'M',name:'1 to 100 BTC',b:[3,4]},{id:'S',name:'0.001 to 1 BTC',b:[0,1,2]}];
// ASSUMED. How never-moving BTC splits by size, and the estimated size of those outputs. 1.69M of the 2.02M is early pay-to-public-key.
const NEVER=[[4,.90,50],[5,.06,565984625825056/20802/1e8],[2,.04,123387009232526/4148181/1e8]];   // [band, share, BTC per output]
const DAYS=30.4,VB_LATER=128;                                 // DERIVED. A later move from bare k1: one input, one output

const OPT={W:{ban:1},H:{},HX:{def:1},D:{lab:1},DX:{def:1,lab:1}};
const START={T:48,target:90,tie:50,minBand:0,
 act:12,actW:0,actH:0,actD:0,rK:6,rP:6,xW:0,xH:0,half:9,paceW:0,block:30,vb:146,order:'large',
 bL:20,bM:20,bS:20,stay:0,holdMode:'linked',hold:25,holdFix:5,temp:50,come:18,later:10,interim:0,
 single:50,covS:80,covO:50,accept:90,defStart:0,vis:0,strictUse:80,
 expMode:'census',exp:20,bareX:1,rot:0,backup:90,backupPub:90,backupPerm:90,commit:0,use:0,dorm:2.02,fee:2};

const p=x=>x/100,clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),sum=a=>a.reduce((x,y)=>x+y,0);
const coverage=S=>p(S.single)*p(S.covS)+(1-p(S.single))*p(S.covO);
const winOver=S=>coverage(S)*p(S.accept);

// ---------- dates. Activation and wallet times can't be negative, so nothing moves before activation ----------
// strong = first month wallets can create, sign and recover with P-521 or other stronger keys; bare = the same for bare k1.
// commit = first month a new bare-k1 output can include a backup path. An output can't gain one later without being spent again.
// use = first month owners can spend through a backup path. at = replace the activation month.
function dates(S,o,at){const O=OPT[o],w=O.ban,off=w?S.actW:S.actH+(O.lab?S.actD:0),x=w?S.xW:S.xH;
 const act=Math.max(0,at===undefined?S.act+off:at),rS=Math.max(0,S.rP+x),rB=w?Infinity:Math.max(0,S.rK+x);
 const commit=Math.max(act,act+rS+S.commit);
 return{act,strong:act+rS,bare:act+rB,first:act+Math.min(rS,rB),lag:Math.min(rS,rB),def:O.def?act+rS+S.defStart:Infinity,commit,use:Math.max(commit,act+rS+S.use)}}

// ---------- the common starting pool, band by band ----------
const memo=new WeakMap();
// A band's exposed and hidden outputs must each have an average size inside the band. Given the exposed share of BTC, this moves
// the exposed share of outputs to the nearest value for which that's possible.
const fitN=(e,n,V,N,lo,hi)=>clamp(n,Math.max(V*e/(N*hi),1-V*(1-e)/(N*lo)),Math.min(V*e/(N*lo),1-V*(1-e)/(N*hi)));
function pool(S){let P=memo.get(S);if(P)return P;
 const outB=BANDS.map(()=>0),outN=BANDS.map(()=>0);for(const[i,s,avg]of NEVER){outB[i]=S.dorm*1e6*s;outN[i]=outB[i]/avg}
 const hid=S.dorm>0?Math.min(1,CENSUS.old/(S.dorm*1e6)):0;                      // never-moving BTC beyond the 2.02M that is old and exposed is taken as hidden
 const V=BANDS.map((b,i)=>b[3]/SAT-outB[i]),N=BANDS.map((b,i)=>b[2]-outN[i]);
 const one=S.expMode==='free'?p(S.exp):Math.max(0,CENSUS.exposed-S.dorm*1e6*hid)/(CENSUS.total-S.dorm*1e6);
 const eB=BANDS.map((b,i)=>S.expMode==='size'?clamp((SIZE_BTC[i]*b[3]/SAT-outB[i]*hid)/V[i],0,1):one),fit=(i,e,n)=>fitN(e,n,V[i],N[i],BANDS[i][0]/SAT,BANDS[i][1]/SAT),eN=BANDS.map((b,i)=>S.expMode==='size'?fit(i,eB[i],clamp((SIZE_OUT[i]*b[2]-outN[i]*hid)/N[i],0,1)):one);
 const xB=eB.map(e=>Math.min(1,e*S.bareX)),xN=eN.map((e,i)=>S.expMode==='size'?fit(i,xB[i],Math.min(1,e*S.bareX)):Math.min(1,e*S.bareX));
 const g=GROUPS.map(G=>{const v=sum(G.b.map(i=>V[i])),n=sum(G.b.map(i=>N[i])),w=(f,A,tot,cut)=>sum(G.b.filter(i=>!cut||i>=S.minBand).map(i=>A[i]*f(i)))/tot;
  const k=c=>({B:w(()=>1,V,v,c),N:w(()=>1,N,n,c),eB:w(i=>eB[i],V,v,c),eN:w(i=>eN[i],N,n,c),xB:w(i=>xB[i],V,v,c),xN:w(i=>xN[i],N,n,c)});
  return{id:G.id,V:v,N:n,all:k(0),cut:k(1)}});
 P={g,V:sum(g.map(a=>a.V)),N:sum(g.map(a=>a.N)),outB:sum(outB),outN:sum(outN),rate:one,bandV:V,bandN:N,eB,eN,xB,xN};memo.set(S,P);return P}

// ---------- who is a Waystone holdout: would use Hashstone, rejects every Waystone key type ----------
// Shares of each size group's pool. "fixed" keeps the total the same and spreads it across BTC that prefers bare k1.
function people(S){const P=pool(S),st=p(S.stay),b=P.g.map(a=>p(S['b'+a.id])*(1-st)),avail=sum(P.g.map((a,i)=>a.V*b[i])),want=p(S.holdFix)*P.V;
 const f=S.holdMode==='linked'?p(S.hold):avail>0?Math.min(1,want/avail):0;
 return{b,h:b.map(x=>x*f),pref:avail,hold:avail*f,ok:S.holdMode==='linked'||want<=avail+1e-6,max:avail/P.V}}

// ---------- month by month ----------
// Owners, as shares of a size group. "stay" never moves under any option and isn't listed.
// 0 want stronger keys, wait for them            1 want stronger keys, but take whichever wallet comes first
// 2 prefer bare k1, wait for it                  7 prefer bare k1, but take whichever wallet comes first
// 5 prefer bare k1, persuaded by a public label  6 prefer bare k1, won over by a strict default
// 3 holdout who comes round                      4 holdout for good
// The same rule applies in both directions: nobody waits for a wallet they wouldn't use.
// Bare k1 is held by: 0 owners who only took it while waiting, 1 flexible owners, 2 temporary holdouts, 3 permanent holdouts.
// For each: a = amount, r = amount weighted by how often its key is public, compared with the starting rate;
// ea, ek, er = the part with no backup path committed: its amount, the part of it that's ever been public, and the part still public.
const HOLD=[null,0,1,2,3,1,1,1];
// k = steps per month (used only to test the monthly step). at = activation month to use instead of the setting.
function sim(S,o,end,at,k=1){
 const O=OPT[o],ban=!!O.ban,d=dates(S,o,at),h=1/k,half=S.half*(ban?1+p(S.paceW):1),P=pool(S),H=people(S),now=ban?0:p(S.interim),win=O.def?winOver(S):0,see=O.lab?p(S.vis):0;
 const st=p(S.stay),noH=1-p(S.backup),noP=1-p(S.backupPub),noF=1-p(S.backupPerm),shared=S.order==='shared',full=h*DAYS*144e6,cap=full*p(S.block),rr=S.rot>0?1-(1-p(S.rot))**(h/12):0;
 const split=ban?[1,0,0,0]:[(1-see)*(1-win)*(1-now),see,(1-see)*win,(1-see)*(1-win)*now],flexTo=(x,m)=>{x[2]+=m*split[0];x[5]+=m*split[1];x[6]+=m*split[2];x[7]+=m*split[3]};
 const A=P.g.map((g,i)=>{const rest=1-st-H.b[i],w=[rest*(1-now),rest*now,0,H.h[i]*p(S.temp),H.h[i]*(1-p(S.temp)),0,0,0];flexTo(w,H.b[i]-H.h[i]);
  return{V:g.V,N:g.N,f:g.all,c:g.cut,wait:w,q:[0,0,0,0,0,0,0,0],a:[0,0,0,0],r:[0,0,0,0],ea:[0,0,0,0],ek:[0,0,0,0],er:[0,0,0,0],lq1:0,lq2:0,w1:0,w2:0,strong:0,rot:1,done:0,turned:0,hidN:0}});
 const parts=['a','r','ea','ek','er'],out=[];let vFirst=0,vLater=0,vRot=0,peak=0,over=0;
 const rec=t=>{const live=t>=d.use-1e-9,r={t,allB:P.V,allN:P.N,movB:0,movN:0,strongB:0,strongN:0,bareB:0,bareN:0,legB:0,legN:0,pathB:0,pathN:0,onlyB:0,onlyN:0,slowB:0,slowN:0,stuckB:0,stuckN:0,pubB:0,pubN:0,hidB:0,hidN:0,safeB:0,safeN:0,earlyB:0,earlyN:0,laterB:0,laterN:0,rotB:0,rotN:0,vFirst,vLater,vRot,peak};
  for(const s of A){const{V,N,f,c}=s;let b=0,rb=0,eb=0,sa=0,sr=0,pn=0;                       // sums over the four holders
   for(let j=0;j<4;j++){const a=s.a[j],q=s.r[j],ca=a-s.ea[j],ck=q-s.ek[j],use=live?1-(j===3?noF:noH):0,useP=live?1-(j===3?noF:noP):0;   // ca, ck: hidden and committed = ca - ck x rate
    b+=a;rb+=q;eb+=s.ea[j];sa+=ca*use;sr+=ck*use;pn+=(q-s.er[j])*useP}
   const m=s.strong+b,leg=1-m,vis=(leg-st)*s.rot+st;                                          // vis = old-address share, after any key hiding
   r.movB+=V*m;r.movN+=N*m;r.strongB+=V*s.strong;r.strongN+=N*s.strong;r.bareB+=V*b;r.bareN+=N*b;r.legB+=V*leg;r.legN+=N*leg;r.earlyB+=V*eb;r.earlyN+=N*eb;
   const safeB=sa-sr*f.xB,safeN=sa-sr*f.xN;r.safeB+=V*safeB;r.safeN+=N*safeN;                 // bare k1, key hidden, usable backup
   r.pubB+=V*(vis*f.eB+rb*f.xB);r.pubN+=N*(vis*f.eN+rb*f.xN);r.hidB+=V*(leg-vis*f.eB+b-rb*f.xB-safeB);r.hidN+=N*(leg-vis*f.eN+b-rb*f.xN-safeN);
   r.onlyB+=V*(leg+b-safeB-pn*f.xB);r.onlyN+=N*(leg+b-safeN-pn*f.xN);                         // k1 is the only path the owner can use
   r.slowB+=V*(vis*c.eB+rb*c.xB);r.slowN+=N*(vis*c.eN+rb*c.xN);                               // the same two, for coins worth attacking
   r.stuckB+=V*(leg*c.B-vis*c.eB+b*c.B-rb*c.xB-(sa*c.B-sr*c.xB));r.stuckN+=N*(leg*c.N-vis*c.eN+b*c.N-rb*c.xN-(sa*c.N-sr*c.xN));
   r.laterB+=V*s.done;r.laterN+=N*s.done;r.rotB+=V*s.turned;r.rotN+=N*s.hidN}
  r.pathB=r.legB+r.bareB;r.pathN=r.legN+r.bareN;out.push(r)};
 rec(0);
 for(let n=0;n<end*k;n++){const t=n*h,on=x=>clamp(t+h-x,0,h),dS=on(d.strong),dB=on(d.bare),dD=on(d.def),dC=on(d.commit),dM=Math.max(dS,dB),was=vFirst+vLater+vRot;let room=cap*dM/h;
  if(dM>0){
   const G=x=>1-2**(-x/half),dt=ban?[dS,0,dS,0,0,0,0,0]:[dS,dM,dB,dB,dB,dM,Math.max(dB,dD),dM],go=dt.map(G),come=1-2**(-dS/S.come),lat=1-(1-p(S.later))**(dS/12),catchUp=1-2**(-dS/S.half);
   for(const s of A){
    for(const x of[s.wait,s.q]){const y=x[3]*come;x[3]-=y;flexTo(x,y)}                         // 1. some holdouts come round, once stronger-key wallets exist
    if(s.a[2]>0)for(const z of parts){const y=s[z][2]*come;s[z][2]-=y;s[z][1]+=y}
    s.w2=s.lq2+Math.max(0,s.a[1]-s.lq2)*lat;s.w1=s.lq1+Math.max(0,s.a[0]-s.lq1)*catchUp;s.open=parts.map(z=>[s[z][0],s[z][1]]);       //    later upgrades are sized on the balance before this month's first moves
    for(let j=0;j<8;j++){const m=s.wait[j]*go[j];s.wait[j]-=m;s.q[j]+=m}}                      // 2. willing owners decide to move
   const need=A.map(s=>s.q.reduce((x,y)=>x+y,0)*s.N*S.vb),tot=need[0]+need[1]+need[2],even=tot>0?Math.min(1,room/tot):0;
   const part=(x,y)=>y>0?Math.min(1,x/y):0,strongPart=ban?[1,1,1,1,1,1,1,1]:[1,part(dS,dM),0,0,0,part(dS,dM),part(dD,dt[6]),part(Math.max(0,dS-dB),dM)];
   const late=strongPart.map((g,j)=>j===7?part(dC,dB):part(Math.max(0,dC-dt[j]*g),dt[j]*(1-g)));                  // share of this month's new bare k1 created after backups can be added
   for(let i=0;i<3;i++){if(need[i]<=0)continue;const s=A[i],f=shared?even:Math.min(1,Math.max(0,room)/need[i]),u=f*need[i];if(!shared)room-=u;vFirst+=u;           // 3. first moves
    for(let j=0;j<8;j++){const m=s.q[j]*f;if(m<=0)continue;s.q[j]-=m;const g=strongPart[j],b=m*(1-g);s.strong+=m*g;if(b<=0)continue;
     const z=HOLD[j],e=b*(1-late[j]),y=s.rot;s.a[z]+=b;s.r[z]+=b*y;s.ea[z]+=e;s.ek[z]+=e*y;s.er[z]+=e*y}}   //    a new bare-k1 coin is public as often as its owner's old coins now are
   if(shared)room-=even*tot;
   if(!ban){const nl=A.map(s=>(s.w1+s.w2)*s.N*VB_LATER),tl=nl[0]+nl[1]+nl[2],el=tl>0?Math.min(1,Math.max(0,room)/tl):0;                                      // 4. later upgrades use what is left
    for(let i=0;i<3;i++){if(nl[i]<=0)continue;const s=A[i],f=shared?el:Math.min(1,Math.max(0,room)/nl[i]),u=f*nl[i],x=s.w1*f,y=s.w2*f;if(!shared)room-=u;vLater+=u;
     for(const[z,m]of[[0,x],[1,y]])if(m>0){const l=Math.min(1,m/s.open[0][z]);parts.forEach((q,n)=>{s[q][z]-=s.open[n][z]*l})}
     s.lq1=s.w1-x;s.lq2=s.w2-y;s.strong+=x+y;s.done+=x+y}
    if(shared)room-=el*tl}}
  if(rr>0){let left=Math.max(0,room)+cap*(1-dM/h);                                              // 5. owners whose k1 key is public move to a fresh address of the same type, at a cost
   const job=A.map(s=>{const b=s.a[0]+s.a[1]+s.a[2]+s.a[3],w=Math.max(0,1-s.strong-b-st)*s.rot*rr,z=(s.r[0]+s.r[1]+s.r[2]+s.r[3])*rr;return{w,z,v:s.N*(w*s.f.eN*S.vb+z*s.f.xN*VB_LATER)}}),all=job[0].v+job[1].v+job[2].v,ev=all>0?Math.min(1,left/all):0,late=dC/h;
   for(let i=0;i<3;i++){const s=A[i],{w,z,v}=job[i];if(v<=0)continue;const f=shared?ev:Math.min(1,left/v);if(!shared)left-=f*v;vRot+=f*v;s.turned+=f*(w*s.f.eB+z*s.f.xB);s.hidN+=f*(w*s.f.eN+z*s.f.xN);s.rot*=1-rr*f;
    for(let j=0;j<4;j++){s.r[j]*=1-rr*f;const e=s.er[j]*rr*f;s.er[j]-=e;s.ek[j]-=e*(1-late)}}}   //    spending again is the only way an early coin can gain a backup, once backups can be added
  const used=vFirst+vLater+vRot-was;peak=Math.max(peak,used/full);over=Math.max(over,used-cap);if((n+1)%k===0)rec((n+1)/k)}
 out.over=over;out.waiting=A.reduce((x,s)=>x+s.V*([...s.wait,...s.q].reduce((y,z)=>y+z,0)+s.a[0]),0);return out}
const KIND={slow:r=>r.slowB,fast:r=>r.slowB+r.stuckB,path:r=>r.pathB,only:r=>r.onlyB};

// ---------- milestones: how high can a share ever go, and when is the target reached ----------
const FAR=3000,TINY=1e-9;
// Lower and upper limit of the share an option can ever reach. They differ only when nobody upgrades later. Then the coins are followed
// for 3,000 months, and everyone still waiting is added to the upper limit, so "never" is proven rather than read off a search.
function ceiling(S,o,kind){const st=p(S.stay),P=pool(S),H=people(S),perm=sum(P.g.map((a,i)=>a.V*H.h[i]))*(1-p(S.temp))/P.V,one=x=>({lo:x,hi:x});
 if(kind==='moved')return one(1-st-(OPT[o].ban?perm:0));if(OPT[o].ban||S.later>0)return one(1-st-perm);
 const R=sim(S,o,FAR),x=R[FAR].strongB/P.V;return{lo:x,hi:x+R.waiting/P.V}}
// why: ok = inside the 120 months shown; beyond = later than that; approach = gets ever closer, never arrives; never = stops short; late = after month 3,000
function milestone(S,o,kind,tgt=S.target){const base=kind==='willing'?'moved':kind,c=ceiling(S,o,base),x=kind==='willing'?p(tgt)*c.hi:p(tgt),f=r=>(base==='moved'?r.movB:r.strongB)/r.allB,top=c.hi;
 if(c.hi<x-TINY)return{month:null,why:'never',top};if(c.hi<=x+TINY)return{month:null,why:'approach',top};
 for(const end of[120,FAR]){const r=sim(S,o,end).find(r=>f(r)>=x-TINY);if(r)return{month:r.t,why:r.t>120?'beyond':'ok',top}}return{month:null,why:'late',top}}   // TINY only absorbs rounding, so a target met exactly counts

// ---------- timing: both directions ----------
// Everything an option could have done by month T, for every activation month from today (0) to T.
// With no key hiding the model doesn't depend on the calendar, so one run gives them all.
const store=new WeakMap();
function byStart(S,o,T){let m=store.get(S);if(!m)store.set(S,m={});const key=o+T;if(m[key])return m[key];
 let a;if(S.rot>0)a=[...Array(T+1)].map((_,i)=>sim(S,o,T,i)[T]);else{const L='L'+o,R=m[L]&&m[L].length>T?m[L]:(m[L]=sim(S,o,Math.max(T,120),0));a=[...Array(T+1)].map((_,i)=>R[T-i])}return m[key]=a}
const CENT=1e-3;                                               // BTC. Balances closer than this are equal. It only absorbs rounding and has nothing to do with the tie band
// Closed intervals of start months on which v >= c. v[i] is the value for a start in month lag + i. f(x) gives it exactly between whole months.
function spans(v,c,lag,f){const g=v.map(x=>x-c),sg=x=>Math.abs(x)<CENT?0:x>0?1:-1,out=[];let from=null;
 const root=i=>{let a=i,b=i+1;const up=g[b]>g[a];if(!f)return a+g[a]/(g[a]-g[b]);for(let j=0;j<24;j++){const m=(a+b)/2;(f(m)-c>0)===up?b=m:a=m}return(a+b)/2};
 g.forEach((x,i)=>{const s=sg(x),q=i?sg(g[i-1]):null;if(s>=0&&from===null)from=i===0||s===0?i:q===0?i-1:root(i-1);if(s<0&&from!==null){out.push({from:from+lag,to:(q===0?i-1:root(i-1))+lag});from=null}});
 if(from!==null)out.push({from:from+lag,to:v.length-1+lag});return out}
// Every start at which the two are exactly level: single crossings, and stretches where they stay equal.
function levels(v,lag,f){const out=[];v.forEach((x,i)=>{if(Math.abs(x)<CENT){const l=out[out.length-1];if(l&&l.to===i-1+lag)l.to=i+lag;else out.push({from:i+lag,to:i+lag})}else if(i<v.length-1&&Math.abs(v[i+1])>=CENT&&x*v[i+1]<0){const s=x>0?spans([x,v[i+1]],0,i+lag,f&&(z=>f(i+z)))[0].to:spans([x,v[i+1]],0,i+lag,f&&(z=>f(i+z)))[0].from;out.push({from:s,to:s})}});return out}
const both=(a,b)=>a.flatMap(x=>b.map(y=>({from:Math.max(x.from,y.from),to:Math.min(x.to,y.to)}))).filter(z=>z.to>=z.from);
// dir 'W': the other option keeps its date and Waystone's moves. dir 'O': Waystone keeps its date and the other option's moves.
// Start = first wallets in production. Starts run from the earliest possible (activating today) to the month k1 breaks.
// level = every start at which the two are exactly equal. ok = every interval of starts at which the moving design leaves no more at risk than the fixed one. tie = the same for "within the tie band".
// latest, earliest = the last and first whole months that qualify, checked directly rather than rounded from a crossing.
function match(S,o,kind,dir='W',T=S.T,exact=true){
 const f=KIND[kind],mv=dir==='W'?'W':o,fx=dir==='W'?o:'W',dm=dates(S,mv),df=dates(S,fx),F=sim(S,fx,T)[T],goal=f(F),lag=dm.lag,out={fixed:df.first,now:dm.first,lag,T,level:[],ok:[],tie:[],latest:null,earliest:null,fixedIdle:F.movB<CENT};
 if(lag>T)return{...out,why:out.fixedIdle?'idle':'closed'};                                  // the moving design can't start before the break
 const run=byStart(S,mv,T).slice(0,T-lag+1),v=run.map(r=>goal-f(r)),g=exact?x=>goal-f(sim(S,mv,T,x)[T]):null,hit=v.map((x,i)=>x>=-CENT?i+lag:null).filter(x=>x!==null),band=S.tie*1e3;
 Object.assign(out,{level:levels(v,lag,g),ok:spans(v,0,lag,g),tie:both(spans(v,-band,lag,g),spans(v.map(x=>-x),-band,lag,g&&(x=>-g(x)))),latest:hit.length?hit[hit.length-1]:null,earliest:hit.length?hit[0]:null,short:Math.max(0,-Math.max(...v)),best:lag+v.indexOf(Math.max(...v))});
 out.why=run.every(r=>r.movB<CENT)&&out.fixedIdle?'idle':v.every(x=>Math.abs(x)<CENT)?'equal':!hit.length?'never':hit.length===v.length&&out.ok.length===1?'always':'some';
 out.simple=out.ok.length===1&&out.ok[0].from===lag;return out}                                // simple = "any start up to this month"
// What the selected dates give. d > 0 means Waystone leaves less.
function outcome(S,o,kind,T=S.T,k=1){const f=KIND[kind],w=f(sim(S,'W',T,undefined,k)[T]),x=f(sim(S,o,T,undefined,k)[T]),d=x-w;return{w,x,d,lead:Math.abs(d)<CENT?'equal':Math.abs(d)<=S.tie*1e3?'tie':d>0?'W':o}}
// Monthly steps are coarse when people move or change their minds very quickly. This compares them with 16 steps a month.
function stepCheck(S){let most=0,flip=false;for(const o of['H','HX'])for(const k of['slow','fast']){const a=outcome(S,o,k),b=outcome(S,o,k,S.T,16);most=Math.max(most,Math.abs(a.d-b.d));if(a.lead!==b.lead)flip=true}return{most,flip}}
// Share of eligible bare-k1 BTC that wallet defaults must win over. level = where the two are exactly equal; tie = the range within the tie band.
function reachNeeded(S,kind,T=S.T,lab=''){const f=KIND[kind],w=f(sim(S,'W',T)[T]),d=c=>f(sim({...S,single:100,covS:c,accept:100},lab+'HX',T)[T])-w,v=[...Array(11)].map((_,i)=>d(i*10)),g=x=>d(x*10),band=S.tie*1e3;
 if(v.every(x=>Math.abs(x)<CENT))return{why:'equal',level:[],tie:[{from:0,to:100}],full:v[10]};
 const pct=a=>a.map(z=>({from:z.from*10,to:z.to*10})),cut=spans(v,0,0,g).flatMap(z=>[z.from,z.to]).filter(x=>x>0&&x<10).map(x=>x*10);if(Math.abs(v[0])<CENT)cut.unshift(0);if(Math.abs(v[10])<CENT)cut.push(100);
 return{why:cut.length?'ok':v[0]>0?'W':'O',level:[...new Set(cut)],tie:pct(both(spans(v,-band,0,g),spans(v.map(x=>-x),-band,0,x=>-g(x)))),full:v[10]}}
if(typeof module!=='undefined')module.exports={BANDS,DUST,TOTAL,CENSUS,GROUPS,NEVER,SAT,OPT,START,KIND,VB_LATER,DAYS,CENT,FAR,pool,people,dates,sim,ceiling,milestone,match,outcome,reachNeeded,byStart,stepCheck,SIZE_OUT,SIZE_BTC,coverage,winOver,fitN};
