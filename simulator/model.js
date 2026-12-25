// ================= Waystone vs Hashstone: Bitcoin migration simulator, version 3.2.5: model =================
// Every monthly balance, activation date and wallet date is the same as in versions 3.2.3 and 3.2.4. What changed since is reporting: which month a milestone is
// said to be reached, and which results are said to depend on the time step. tests/run.js checks that nothing else did.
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
// 5 not used since version 3.2.3                 6 prefer bare k1, wait, and accept a strict default once it's offered
//                                                8 the same as 6, but take whichever wallet comes first
// 3 holdout who comes round                      4 holdout for good
// The same rule applies in both directions: nobody waits for a wallet they wouldn't use.
// ASSUMED. Under DoubleStone, flexible owners persuaded by the public label want stronger keys from then on, so they join 0 or 1. Up to version
// 3.2.2 they were group 5: they took whichever wallet came first, whatever "interim" said, and then upgraded only as slowly as owners who want bare k1.
// A strict default changes nothing until it's offered: 6 acts like 2 and 8 acts like 7 before then.
// Bare k1 is held by: 0 owners who only took it while waiting, 1 flexible owners, 2 temporary holdouts, 3 permanent holdouts.
// For each: a = amount, r = amount weighted by how often its key is public, compared with the starting rate;
// ea, ek, er = the part with no backup path committed: its amount, the part of it that's ever been public, and the part still public.
const HOLD=[null,0,1,2,3,1,1,1,1],NG=HOLD.length;
// k = steps per month (used only to test the monthly step). at = activation month to use instead of the setting.
function sim(S,o,end,at,k=1){
 const O=OPT[o],ban=!!O.ban,d=dates(S,o,at),h=1/k,half=S.half*(ban?1+p(S.paceW):1),P=pool(S),H=people(S),now=ban?0:p(S.interim),win=O.def?winOver(S):0,see=O.lab?p(S.vis):0;
 const st=p(S.stay),noH=1-p(S.backup),noP=1-p(S.backupPub),noF=1-p(S.backupPerm),shared=S.order==='shared',full=h*DAYS*144e6,cap=full*p(S.block),rr=S.rot>0?1-(1-p(S.rot))**(h/12):0;
 const split=ban?[1,0,0,0,0]:[(1-see)*(1-win)*(1-now),see,(1-see)*win*(1-now),(1-see)*(1-win)*now,(1-see)*win*now],flexTo=(x,m)=>{x[2]+=m*split[0];x[0]+=m*split[1]*(1-now);x[1]+=m*split[1]*now;x[6]+=m*split[2];x[7]+=m*split[3];x[8]+=m*split[4]};
 const A=P.g.map((g,i)=>{const rest=1-st-H.b[i],w=[rest*(1-now),rest*now,0,H.h[i]*p(S.temp),H.h[i]*(1-p(S.temp)),0,0,0,0];flexTo(w,H.b[i]-H.h[i]);
  return{V:g.V,N:g.N,f:g.all,c:g.cut,wait:w,q:HOLD.map(()=>0),a:[0,0,0,0],r:[0,0,0,0],ea:[0,0,0,0],ek:[0,0,0,0],er:[0,0,0,0],lq1:0,lq2:0,w1:0,w2:0,strong:0,rot:1,done:0,turned:0,hidN:0}});
 const parts=['a','r','ea','ek','er'],out=[];let vFirst=0,vLater=0,vRot=0,peak=0,over=0;
 const rec=t=>{const live=t>=d.use-1e-9,r={t,allB:P.V,allN:P.N,movB:0,movN:0,strongB:0,strongN:0,bareB:0,bareN:0,legB:0,legN:0,pathB:0,pathN:0,onlyB:0,onlyN:0,slowB:0,slowN:0,stuckB:0,stuckN:0,pubB:0,pubN:0,hidB:0,hidN:0,safeB:0,safeN:0,earlyB:0,earlyN:0,gainB:0,permB:0,laterB:0,laterN:0,rotB:0,rotN:0,vFirst,vLater,vRot,peak};
  for(const s of A){const{V,N,f,c}=s;let b=0,rb=0,eb=0,sa=0,sr=0,pn=0;                       // sums over the four holders
   for(let j=0;j<4;j++){const a=s.a[j],q=s.r[j],ca=a-s.ea[j],ck=q-s.ek[j],use=live?1-(j===3?noF:noH):0,useP=live?1-(j===3?noF:noP):0;   // ca, ck: hidden and committed = ca - ck x rate
    b+=a;rb+=q;eb+=s.ea[j];sa+=ca*use;sr+=ck*use;pn+=(q-s.er[j])*useP}
   const m=s.strong+b,leg=1-m,vis=(leg-st)*s.rot+st;                                          // vis = old-address share, after any key hiding
   r.movB+=V*m;r.movN+=N*m;r.strongB+=V*s.strong;r.strongN+=N*s.strong;r.bareB+=V*b;r.bareN+=N*b;r.legB+=V*leg;r.legN+=N*leg;r.earlyB+=V*eb;r.earlyN+=N*eb;   // earlyB = still on bare k1, and first created before backups could be added
   r.gainB+=V*f.xB*sum(s.ek.map((e,j)=>e-s.er[j]));r.permB+=V*(s.a[3]-s.r[3]*f.xB);           // gainB = the part of earlyB spent again after backups could be added, so it could have one now. How many do is set by the backup rates. permB = permanent holdouts' bare k1 with a hidden key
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
   const G=x=>1-2**(-x/half),dt=ban?[dS,0,dS,0,0,0,0,0,0]:[dS,dM,dB,dB,dB,dM,Math.max(dB,dD),dM,dM],go=dt.map(G),come=1-2**(-dS/S.come),lat=1-(1-p(S.later))**(dS/12),catchUp=1-2**(-dS/S.half);
   for(const s of A){
    for(const x of[s.wait,s.q]){const y=x[3]*come;x[3]-=y;flexTo(x,y)}                         // 1. some holdouts come round, once stronger-key wallets exist
    if(s.a[2]>0)for(const z of parts){const y=s[z][2]*come;s[z][2]-=y;s[z][1]+=y}
    s.w2=s.lq2+Math.max(0,s.a[1]-s.lq2)*lat;s.w1=s.lq1+Math.max(0,s.a[0]-s.lq1)*catchUp;s.open=parts.map(z=>[s[z][0],s[z][1]]);       //    later upgrades are sized on the balance before this month's first moves
    for(let j=0;j<NG;j++){const m=s.wait[j]*go[j];s.wait[j]-=m;s.q[j]+=m}}                      // 2. willing owners decide to move
   const need=A.map(s=>s.q.reduce((x,y)=>x+y,0)*s.N*S.vb),tot=need[0]+need[1]+need[2],even=tot>0?Math.min(1,room/tot):0;
   const part=(x,y)=>y>0?Math.min(1,x/y):0,early=Math.max(0,dS-dB),strongPart=ban?HOLD.map(()=>1):[1,part(dS,dM),0,0,0,part(dS,dM),part(dD,dt[6]),part(early,dM),part(Math.min(dS,early+dD),dM)];   // early = time with a stronger-key wallet but no bare-k1 wallet yet
   const late=strongPart.map((g,j)=>j===7?part(dC,dB):j===8?part(Math.max(0,dC-dD),dB-dD):part(Math.max(0,dC-dt[j]*g),dt[j]*(1-g)));                  // share of this month's new bare k1 created after backups can be added
   for(let i=0;i<3;i++){if(need[i]<=0)continue;const s=A[i],f=shared?even:Math.min(1,Math.max(0,room)/need[i]),u=f*need[i];if(!shared)room-=u;vFirst+=u;           // 3. first moves
    for(let j=0;j<NG;j++){const m=s.q[j]*f;if(m<=0)continue;s.q[j]-=m;const g=strongPart[j],b=m*(1-g);s.strong+=m*g;if(b<=0)continue;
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
// why: ok = inside the 120 months shown; beyond = later than that; approach = gets ever closer, never arrives; never = stops short; late = after month 3,000;
// no_willing_btc = less than one satoshi is willing to move, so a share of it means nothing
// A target exactly at the limit is usually only approached: each month some of the owners who are left move, so the gap shrinks but never closes. A limit is really
// reached only when nobody is left who could add to it. settles() works that out from who the owners are, never from how close the share looks. Rounding can make a share
// that's still closing in look finished, above all when full blocks delay moves until the owners still deciding are too few for the computer to see.
function milestone(S,o,kind,tgt=S.target){const base=kind==='willing'?'moved':kind,c=ceiling(S,o,base),own=kind==='willing',w=willing(S,o),hi=own?w/pool(S).V:c.hi,x=own?p(tgt)*hi:p(tgt),f=r=>(base==='moved'?r.movB:r.strongB)/r.allB,top=c.hi,tol=own?TINY*hi:TINY,limit=hi<=x+tol;
 if(own&&w<1/SAT)return{month:null,why:'no_willing_btc',top};if(hi<x-tol)return{month:null,why:'never',top};
 const from=limit?settles(S,o,base):0;if(from===null)return{month:null,why:'approach',top};
 for(const end of[120,FAR]){const r=sim(S,o,end).find(r=>r.t>=from&&f(r)>=x-tol);if(r)return{month:r.t,why:r.t>120?'beyond':'ok',top}}return{month:null,why:'late',top}}   // tol only absorbs rounding, so a target met exactly counts
// BTC whose owners would ever move under this option
function willing(S,o){const H=people(S),st=p(S.stay),gone=OPT[o].ban?1-p(S.temp):0;return sum(pool(S).g.map((a,i)=>a.V*(1-st-H.h[i]*gone)))}
// The month from which nobody left could add to a share, or null if somebody always could. In any month only part of a waiting group moves, comes round or upgrades, so any
// group that can still add to the share keeps adding for ever. Moving to a new address always has such a group. So does losing the bare-k1 path, under Waystone or if bare-k1
// users upgrade later. Otherwise these groups can always add to it: owners who want stronger keys (0, 1), including those a label persuades, and flexible owners and holdouts
// who may come round, as far as a strict default wins them over (6, 8). If there are none, the only ones who add are owners who prefer bare k1 but take the first wallet (7).
// They stop for good when bare-k1 wallets arrive. Groups are counted at their starting size, not by what's left of them, so a shrinking tail never counts as finished.
function settles(S,o,base){const O=OPT[o];if(base==='moved'||O.ban||S.later>0)return null;const P=pool(S),H=people(S),st=p(S.stay),keepBare=(1-(O.lab?p(S.vis):0))*(1-(O.def?winOver(S):0));
 const adds=sum(P.g.map((a,i)=>a.V*(1-st-H.b[i]+(H.b[i]-H.h[i]*(1-p(S.temp)))*(1-keepBare))))/P.V;return adds>TINY?null:dates(S,o).bare}

// ---------- timing: both directions ----------
// The balance at the break depends on when a design activates. Whole activation months are calculated directly, and they are the answer.
// Between whole months the curve is an estimate, because the model works a month at a time. It is smooth there, except for one jump:
// a backup counts only if owners can spend through it by the break, so all of that credit disappears one instant after the last start that allows it.
const CENT=1e-3;                                               // BTC. Balances closer than this are equal. It only absorbs rounding and has nothing to do with the tie band
const store=new WeakMap(),kept=(S,k,f)=>{let m=store.get(S);if(!m)store.set(S,m={});return m[k]??(m[k]=f())};
// With no key hiding the model doesn't depend on the calendar, so one run gives every start that falls on the same part of a month.
const runs=(S,o,T,part)=>{const k='L'+o+part,m=store.get(S)?.[k];if(m&&m.length>T)return m;const R=sim(S,o,Math.max(T,part?0:120),part);kept(S,k,()=>R);store.get(S)[k]=R;return R};
// The month-T record if design o activates in month x
function startRun(S,o,T,x){const i=Math.floor(x),part=x-i;if(S.rot>0||x>T)return kept(S,o+T+'/'+x,()=>sim(S,o,T,x)[T]);return part*32%1===0?runs(S,o,T,part)[T-i]:sim(S,o,T-i,part)[T-i]}
const byStart=(S,o,T)=>kept(S,'A'+o+T,()=>[...Array(T+1)].map((_,i)=>startRun(S,o,T,i)));
// Points on a smooth curve. Where it turns close to a level that matters, this finds the turning point, so that two crossings between neighbours aren't missed.
function turns(pts,val,cuts){const out=[],G=(Math.sqrt(5)-1)/2;pts.forEach((b,i)=>{const a=pts[i-1],c=pts[i+1];if(!a||!c){out.push(b);return}
  const l=b[1]-a[1],r=b[1]-c[1],up=l>0&&r>0,down=l<0&&r<0,reach=2*Math.max(Math.abs(l),Math.abs(r));
  if(!(up||down)||!cuts.some(q=>up?q>b[1]&&q<=b[1]+reach:q<b[1]&&q>=b[1]-reach)){out.push(b);return}
  const s=up?1:-1;let x0=a[0],x1=c[0],m=x1-G*(x1-x0),n=x0+G*(x1-x0),vm=val(m),vn=val(n);
  for(let k=0;k<22;k++)if(s*vm>s*vn){x1=n;n=m;vn=vm;m=x1-G*(x1-x0);vm=val(m)}else{x0=m;m=n;vm=vn;n=x0+G*(x1-x0);vn=val(n)}
  const e=s*vm>s*vn?[m,vm]:[n,vn];if(e[0]<b[0])out.push(e,b);else if(e[0]>b[0])out.push(b,e);else out.push(b)});return out}
// Where the curve passes level q between two points on either side of it. The balance is checked at the answer: if it isn't at that level, there is no such point.
function crossing(a,b,q,val){let x0=a[0],f0=a[1]-q,x1=b[0],f1=b[1]-q,last=0,x=x0,f=f0;
 for(let k=0;k<80;k++){x=x1-f1*(x1-x0)/(f1-f0);if(!(x>Math.min(x0,x1)&&x<Math.max(x0,x1))||k%12===11)x=(x0+x1)/2;f=val(x)-q;if(Math.abs(f)<CENT/10)return x;
  if(f*f1>0){x1=x;f1=f;if(last===1)f0/=2;last=1}else{x0=x;f0=f;if(last===-1)f1/=2;last=-1}if(Math.abs(x1-x0)<1e-12)break}
 return Math.abs(f)<CENT?x:null}
const INSIDE=[1/32,1/8,1/4,3/8,1/2,5/8,3/4,7/8,31/32];         // where the curve is sampled inside a month
const sg=x=>Math.abs(x)<CENT?0:x>0?1:-1;
// Closed intervals on which the curve is at or above q
function above(pts,q,val){const out=[];let from=null;pts.forEach((b,i)=>{const s=sg(b[1]-q),a=pts[i-1];
  if(s>=0&&from===null)from=!a||s===0?b[0]:crossing(a,b,q,val)??b[0];
  if(s<0&&from!==null){out.push({from,to:sg(a[1]-q)===0?a[0]:crossing(a,b,q,val)??a[0]});from=null}});
 if(from!==null)out.push({from,to:pts[pts.length-1][0]});return out}
// Everywhere the curve is exactly zero: single crossings, and stretches where it stays zero
function levels(pts,val){const out=[];let flat=null;pts.forEach((b,i)=>{const s=sg(b[1]),a=pts[i-1];if(s===0){if(flat)flat.to=b[0];else out.push(flat={from:b[0],to:b[0]});return}
  flat=null;if(a&&sg(a[1])*s<0){const x=crossing(a,b,0,val);if(x!==null)out.push({from:x,to:x})}});return out}
const both=(a,b)=>a.flatMap(x=>b.map(y=>({from:Math.max(x.from,y.from),to:Math.min(x.to,y.to)}))).filter(z=>z.to>=z.from);
// pieces = stretches of curve with a jump between them. Intervals that touch across a jump are joined. One that only starts after a jump has after:true, and leaves out the jump month itself.
function solve(pieces,band){const join=L=>L.flat().reduce((o,z)=>{const y=o[o.length-1];if(y&&z.after&&y.to===z.from)y.to=z.to;else o.push({...z});return o},[]),mark=(L,n,c)=>n?L.map(z=>z.from===c[0][0]?{...z,after:true}:z):L,P=pieces.map(({pts,val})=>({val,pts:turns(pts,val,[0,band,-band])})),neg=c=>c.map(([x,v])=>[x,-v]);
 return{pts:P.flatMap(c=>c.pts),level:P.flatMap(({pts,val},n)=>mark(levels(pts,val),n,pts)).filter(z=>!z.after||z.to>z.from),
  ok:join(P.map(({pts,val},n)=>mark(above(pts,0,val),n,pts))),tie:join(P.map(({pts,val},n)=>mark(both(above(pts,-band,val),above(neg(pts),-band,x=>-val(x))),n,pts)))}}
const whole=(v,lag,f)=>v.reduce((o,x,i)=>{if(f(x)){const y=o[o.length-1];if(y&&y.to===i-1+lag)y.to=i+lag;else o.push({from:i+lag,to:i+lag})}return o},[]);
// dir 'W': the other option keeps its date and Waystone's moves. dir 'O': Waystone keeps its date and the other option's moves.
// Start = first wallets in production. Starts run from the earliest possible (activating today) to the month k1 breaks.
// WHOLE MONTHS, calculated directly: latest, earliest = last and first month at which the moving design leaves no more at risk than the fixed one.
//  whole = every such run of months. wholeTie = the same for "within the tie band", wholeLevel = for "exactly equal".
// ESTIMATES between whole months: level = where the two are equal, checked at the date given. ok, tie = the intervals behind whole and wholeTie.
// jump = the one date after which the result jumps: {at, before, after}, as BTC by which the moving design leaves less. If before is 0, that date is itself level. fixedAct = use another activation month for the fixed design.
function match(S,o,kind,dir='W',T=S.T,fixedAct){
 const f=KIND[kind],mv=dir==='W'?'W':o,fx=dir==='W'?o:'W',dm=dates(S,mv),df=dates(S,fx,fixedAct),F=startRun(S,fx,T,df.act),goal=f(F),lag=dm.lag,out={fixed:df.first,now:dm.first,lag,T,latest:null,earliest:null,whole:[],wholeTie:[],wholeLevel:[],level:[],ok:[],tie:[],jump:null,fixedIdle:F.movB<CENT};
 if(lag>T)return{...out,why:out.fixedIdle?'idle':'closed'};                                  // the moving design can't start before the break
 const run=byStart(S,mv,T).slice(0,T-lag+1),v=run.map(r=>goal-f(r)),end=T-lag,band=S.tie*1e3,cuts=[0,band,-band],val=x=>goal-f(startRun(S,mv,T,x)),hit=whole(v,lag,x=>x>=-CENT);
 const pts=v.map((x,i)=>[i,x]),fine=i=>{for(const x of INSIDE)pts.push([i+x,val(i+x)])};
 if(!S.rot)for(let i=0;i<end;i++)fine(i);
 else{const mid=v.slice(1).map((_,i)=>val(i+.5)),uneven=mid.some((m,i)=>8*Math.abs(m-(v[i]+v[i+1])/2)>Math.abs(v[i]-v[i+1])+8);   // key hiding needs a run per date, so look closer only when the curve wobbles inside a month, and only near a level that matters
  mid.forEach((m,i)=>{const a=[v[i],m,v[i+1]],lo=Math.min(...a),hi=Math.max(...a),w=2*(hi-lo)+1;uneven&&cuts.some(q=>q>=lo-w&&q<=hi+w)?fine(i):pts.push([i+.5,m])})}
 pts.sort((a,b)=>a[0]-b[0]);
 const at=OPT[mv].ban?null:T-dates(S,mv,0).use,pieces=[{pts,val}];
 if(at!==null&&at>=0&&at<end){const none={...S,backup:0,backupPub:0,backupPerm:0},lim=goal-f(sim(none,mv,T,at)[T]),here=val(at);
  if(Math.abs(lim-here)>=CENT){out.jump={at:at+lag,before:here,after:lim};pieces[0]={pts:[...pts.filter(q=>q[0]<at),[at,here]],val};pieces.push({pts:[[at,lim],...pts.filter(q=>q[0]>at)],val})}}
 const R=solve(pieces,band),top=R.pts.reduce((a,b)=>b[1]>a[1]?b:a),add=L=>L.map(z=>({...z,from:z.from+lag,to:z.to+lag}));
 Object.assign(out,{whole:hit,wholeTie:whole(v,lag,x=>Math.abs(x)<=band+CENT),wholeLevel:whole(v,lag,x=>Math.abs(x)<CENT),level:add(R.level),ok:add(R.ok),tie:add(R.tie),latest:hit.length?hit[hit.length-1].to:null,earliest:hit.length?hit[0].from:null,short:Math.max(0,-top[1]),best:lag+top[0]});
 out.why=run.every(r=>r.movB<CENT)&&out.fixedIdle?'idle':v.every(x=>Math.abs(x)<CENT)?'equal':!hit.length?'never':hit.length===1&&hit[0].from===lag&&hit[0].to===T&&out.ok.length===1?'always':'some';
 out.simple=out.ok.length===1&&out.ok[0].from===lag&&hit.length===1;return out}               // simple = "any start up to this month"
// What the selected dates give. d > 0 means Waystone leaves less.
function verdict(S,o,w,x){const d=x-w;return{w,x,d,lead:Math.abs(d)<CENT?'equal':Math.abs(d)<=S.tie*1e3?'tie':d>0?'W':o}}
function outcome(S,o,kind,T=S.T,k=1){const f=KIND[kind];return verdict(S,o,f(sim(S,'W',T,undefined,k)[T]),f(sim(S,o,T,undefined,k)[T]))}
// Monthly steps are coarse when people move or change their minds very quickly. This compares every option with Waystone again at 16 steps a month, at the chosen
// dates only. changes = the answer is different: another design leads, or it becomes or stops being a tie. Neither step size is the true answer.
// same = DoubleStone gives Hashstone's result at both step sizes: the same balance, and the same answer (a leader, a tie or equal). Only then does one warning cover both. The page, the copied summary and the JSON file all warn from this list.
function timeStep(S){const run=k=>Object.fromEntries(Object.keys(OPT).map(o=>[o,sim(S,o,S.T,undefined,k)[S.T]])),A=run(1),B=run(16),L=[['H'],['HX'],['D','H'],['DX','HX']].flatMap(([o,like])=>['slow','fast'].map(k=>{
  const f=KIND[k],at=(R,o)=>verdict(S,o,f(R.W),f(R[o])),monthly=at(A,o),fine=at(B,o);return{o,k,monthly,fine,changes:monthly.lead!==fine.lead,same:!!like&&[A,B].every(R=>{const x=at(R,o),y=at(R,like);return Math.abs(x.x-y.x)<CENT&&(x.lead===y.lead||x.lead===o&&y.lead===like)})}}));return L}
function stepCheck(S){const L=timeStep(S);return{most:Math.max(...L.map(z=>Math.abs(z.monthly.d-z.fine.d))),flip:L.some(z=>z.changes)}}
// Share of eligible bare-k1 BTC that wallet defaults must win over. level = where the two are exactly equal; tie = the range within the tie band.
// lab = 'D' asks the same about DoubleStone with strict defaults. The page only asks about Hashstone.
function reachNeeded(S,kind,T=S.T,lab=''){const f=KIND[kind],w=f(sim(S,'W',T)[T]),val=c=>f(sim({...S,single:100,covS:c,accept:100},lab?'DX':'HX',T)[T])-w,pts=[...Array(11)].map((_,i)=>[i*10,val(i*10)]),full=pts[10][1];
 if(pts.every(x=>Math.abs(x[1])<CENT))return{why:'equal',level:[],tie:[{from:0,to:100}],full};
 const R=solve([{pts,val}],S.tie*1e3),level=R.level.map(z=>z.from);return{why:level.length?'ok':pts[0][1]>0?'W':'O',level,tie:R.tie,full}}
// The share of permanent holdouts with a usable backup, 0 to 100%. It only changes how existing coins are counted, so the result is a straight line and
// needs two runs. whole = whole percentages that favour Waystone, tie, or favour the other option.
function holdoutBackups(S,o,kind='fast'){const d=b=>outcome({...S,backupPerm:b},o,kind).d,a=d(0),z=d(100),band=S.tie*1e3,line=b=>a+(z-a)*b/100,moves=Math.abs(z-a)>=CENT,x=q=>100*(a-q)/(a-z),v=[...Array(101)].map((_,b)=>line(b)),pick=f=>whole(v,0,f)[0]||null;
 const c=moves?[x(band),x(-band)].sort((p,q)=>p-q).map(q=>clamp(q,0,100)):null,tie=moves&&c[1]>c[0]?{from:c[0],to:c[1]}:!moves&&Math.abs(a)<=band?{from:0,to:100}:null,l=moves?x(0):null;
 return{at0:a,at100:z,moves,level:l!==null&&l>=0&&l<=100?l:null,tie,whole:{W:pick(x=>x>band),tie:pick(x=>Math.abs(x)<=band),O:pick(x=>x<-band)}}}
if(typeof module!=='undefined')module.exports={BANDS,DUST,TOTAL,CENSUS,GROUPS,NEVER,SAT,OPT,START,KIND,VB_LATER,DAYS,CENT,FAR,pool,people,dates,sim,ceiling,milestone,match,outcome,reachNeeded,holdoutBackups,byStart,startRun,timeStep,stepCheck,willing,settles,SIZE_OUT,SIZE_BTC,coverage,winOver,fitN};
