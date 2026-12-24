// ================= checks that run in the page and in tests/run.js =================
function checks(N=40){
 const R=[],T=(name,ok,note='')=>R.push([name,!!ok,note]),near=(a,b,e=1)=>Math.abs(a-b)<=e,ids=Object.keys(OPT),Q=c=>({...START,...c}),same0=x=>({bL:x,bM:x,bS:x});
 let seed=11;const u=()=>(seed=seed*16807%2147483647)/2147483647,pk=(a,b)=>a+(b-a)*u(),pi=(a,b)=>Math.round(pk(a,b));
 const any=()=>Q({T:pi(6,110),minBand:Math.floor(pk(0,8)),act:pi(3,36),actW:pi(-12,24),actH:pi(-12,24),actD:pi(-12,24),rK:pi(0,24),rP:pi(0,24),xW:pi(-12,18),xH:pi(-12,18),half:pk(1,30),paceW:pk(-50,100),block:pk(2,100),vb:pk(110,200),order:u()<.5?'large':'shared',bL:pk(0,100),bM:pk(0,100),bS:pk(0,100),stay:pk(0,40),holdMode:u()<.5?'linked':'fixed',hold:pk(0,100),holdFix:pk(0,40),temp:pk(0,100),come:pk(1,60),later:pk(0,60),interim:pk(0,100),single:pk(0,100),covS:pk(0,100),covO:pk(0,100),accept:pk(0,100),defStart:pi(0,24),vis:pk(0,100),expMode:['census','free','size'][Math.floor(pk(0,3))],exp:pk(0,100),bareX:pk(0,3),rot:u()<.5?0:pk(0,80),backup:pk(0,100),backupPub:pk(0,100),backupPerm:pk(0,100),commit:pi(-20,12),use:pi(-20,12),dorm:pk(0,4)});
 const all=f=>{for(let i=0;i<N;i++){const S=any();for(const o of ids)if(!f(S,o,sim(S,o,120)))return false}return true};
 const same=(S,a,b)=>{const x=sim(S,a,120),y=sim(S,b,120);return x.every((r,i)=>Object.keys(r).every(k=>near(r[k],y[i][k],1e-3)))};
 // source data and the ledger
 T('Source data adds up to the satoshi',BANDS.reduce((a,b)=>a+b[3],DUST.sat)===TOTAL.sat&&BANDS.reduce((a,b)=>a+b[2],DUST.n)===TOTAL.n);
 T('In every size band, exposed and hidden coins can both have a possible average size',[{},{expMode:'size'},{expMode:'size',bareX:2,dorm:0},{expMode:'size',bareX:.4},{expMode:'size',dorm:3.5,bareX:3}].every(c=>{const P=pool(Q(c));return BANDS.every((b,i)=>[[P.eB[i],P.eN[i]],[P.xB[i],P.xN[i]]].every(([e,n])=>[[e,n],[1-e,1-n]].every(([x,y])=>{const v=P.bandV[i]*x,k=P.bandN[i]*y;return v<1e-6&&k<1e-6*P.bandN[i]+1e-6||(v*SAT/k>=b[0]*(1-1e-9)&&v*SAT/k<=b[1]*(1+1e-9))})))})); 
 T('Six separately calculated groups add up to every bitcoin and every output',all((S,o,R)=>{const P=pool(S);return R.every(r=>near(r.strongB+r.safeB+r.hidB+r.pubB+P.outB+DUST.sat/SAT,TOTAL.sat/SAT,1e-3)&&near(r.strongN+r.safeN+r.hidN+r.pubN+P.outN+DUST.n,TOTAL.n,1e-3))}));
 T('Nothing is negative, and at-risk BTC never exceeds BTC that k1 alone can spend',all((S,o,R)=>R.every(r=>Object.keys(r).every(k=>r[k]>=-1e-5)&&r.slowB+r.stuckB<=r.pathB+1e-3&&r.onlyB<=r.pathB+1e-3)));
 T('Block space is never overspent',all((S,o,R)=>R.over<=1e-3));
 // dates and wallets
 T('Nothing moves before activation, whatever the wallet settings',all((S,o,R)=>{const d=dates(S,o);return d.act>=0&&d.first>=d.act&&R.every(r=>r.t>d.first||near(r.movB,0,1e-6))}));
 T('Defaults never convert anyone before stronger-key wallets exist',(()=>{const S=Q({rP:18,later:0});return[12,20,28].every(t=>near(sim(S,'HX',40)[t].bareB,sim(S,'H',40)[t].bareB,1e-3))})());
 T('Owners who want stronger keys wait for them under every option',(()=>{const S=Q({rP:18,...same0(0)});return ids.every(o=>near(sim(S,o,30)[30].movB,0,1e-6)&&sim(S,o,31)[31].movB>1)})());
 T('Same final policy, same result: nobody waits for a wallet they wouldn\'t use',[6,18,30].every(rK=>{const S=Q({rK,hold:0,covS:100,covO:100,accept:100}),a=sim(S,'W',60),b=sim(S,'HX',60);return a.every((r,t)=>near(r.strongB,b[t].strongB,1e-3)&&near(b[t].bareB,0,1e-6))}));
 T('A coin created without a backup path never gains one while it stays put',(()=>{const S=Q({T:24,rP:18}),r=sim(S,'H',48);return near(r[24].safeB,0,1e-6)&&near(r[30].earlyB,r[30].bareB,1e-3)&&r[48].earlyB>1e6&&near(outcome(S,'H','fast').d,0,1e-3)})());
 T('A backup that was added early only counts once it can be spent',(()=>{const a=sim(Q({rP:18,commit:-18}),'H',30),b=sim(Q({rP:18,commit:-18,use:-18}),'H',30);return near(a[24].safeB,0,1e-6)&&a[30].safeB>1e5&&b[24].safeB>1e5})());
 T('A strict default changes nothing before it\'s offered',(()=>{for(let i=0;i<N;i++){const S={...any(),actD:0};for(const[a,b]of[['H','HX'],['D','DX']]){const e=Math.min(120,Math.floor(dates(S,b).def)),x=sim(S,a,e),y=sim(S,b,e);if(!x.every((r,t)=>Object.keys(r).every(k=>near(r[k],y[t][k],1e-3))))return false}}return true})());
 T('Same final policy, same result, even when the default comes late',near(outcome(Q({rK:18,interim:100,defStart:12,hold:0,covS:100,covO:100,accept:100}),'HX','fast').d,0,1e-3));
 // timing
 T('Every matching date found is exact, in both directions',['H','HX','D','DX'].every(o=>['slow','fast'].every(k=>['W','O'].every(dir=>[{},{actD:-6},{xW:4},{actW:-5,actH:3},{T:24,...same0(40),rK:18,bareX:2},{T:24,use:6}].every(c=>{const S=Q(c),x=match(S,o,k,dir),f=KIND[k],mv=dir==='W'?'W':o,fx=dir==='W'?o:'W',g=f(sim(S,fx,S.T)[S.T]);return x.level.every(z=>near(f(sim(S,mv,S.T,(z.after?z.to:z.from)-x.lag)[S.T]),g,.01))})))));
 T('Two separate matching dates are both reported',(()=>{const S=Q({T:24,...same0(40),rK:18,bareX:2}),x=[-12,0].map(actH=>match({...S,actH},'H','slow','O'));return x.every(z=>z.level.length===2&&near(z.level[0].from,9.617,.002)&&near(z.level[1].from,13.366,.002)&&z.earliest===10&&z.latest===13&&!z.simple)})());
 T('A sudden change in the result is not reported as a match or a tie',(()=>{const x=match(Q({T:24,use:6}),'HX','fast','O');return x.latest===18&&!x.level.length&&!x.tie.length&&!x.wholeTie.length&&x.jump.at===18&&near(x.jump.before,109230)&&near(x.jump.after,-417101)})());
 T('Two level points inside one month are both found',(()=>{const x=match(Q({T:24,block:3,rot:30,order:'shared'}),'HX','slow','O');return[18.09752,18.49933].every(m=>x.level.some(z=>near(z.from,m,1e-4)))&&x.earliest===21&&x.latest===24})());
 T('Identical policies match on exactly the same month',[0,-12].every(a=>['W','O'].every(dir=>{const x=match(Q({...same0(0),actW:a,actH:a}),'H','fast',dir);return x.latest===18+a&&x.level.length===1&&x.level[0].from===18+a})));
 // milestones
 T('A target met exactly counts in that month',['H','HX'].every(o=>milestone(START,o,'moved',50).month===27&&milestone(START,o,'moved',75).month===36));
 T('A target exactly at the ceiling is approached, not reached',milestone(Q({stay:10}),'H','moved',90).why==='approach');
 T('Very slow upgrades are found late, not called "never"',['H','HX'].every(o=>{const a=milestone(Q({later:1}),o,'strong',95);return a.why==='beyond'&&a.month>1200}));
 T('"Never" is backed by an upper limit that includes everyone still waiting',['H','HX'].every(o=>{const c=ceiling(Q({later:0}),o,'strong');return c.hi>=c.lo&&c.hi-c.lo<1e-9&&c.hi<.9})&&ceiling(Q({later:0,defStart:24}),'HX','strong').hi<ceiling(Q({later:0}),'HX','strong').lo-.05);
 // what follows from the rules or the arithmetic
 T('Under Waystone, moving and losing the bare-k1 path happen in the same month',[60,80,90].every(t=>milestone(START,'W','moved',t).month===milestone(START,'W','strong',t).month));
 T('DoubleStone equals Hashstone when it starts together and its label persuades nobody',[...Array(12)].every(()=>{const S={...any(),actD:0,vis:0};return same(S,'H','D')&&same(S,'HX','DX')}));
 T('With one public-key rate everywhere and nobody hiding keys, that rate can\'t move the slow-break match',[10,45].map(e=>match(Q({expMode:'free',exp:e}),'H','slow').level[0].from).every((x,i,a)=>near(x,a[0],.001)));
 T('Perfect defaults can still do worse than Waystone when block space is short',(()=>{const S=Q({act:12,rK:0,rP:0,half:2,block:5,vb:120,single:100,covS:100,accept:100,bL:0,bM:0,bS:50,hold:50,temp:0,later:0,T:24});return sim(S,'W',24)[24].strongB>sim(S,'HX',24)[24].strongB+1e5})());
 T('A fixed holdout group stays the same size when bare-k1 preference changes',near(people(Q({holdMode:'fixed',bL:10,bM:30,bS:60})).hold,people(Q({holdMode:'fixed',bL:0,bM:30,bS:60})).hold,1e-3)&&!people(Q({holdMode:'fixed',...same0(0)})).ok);
 T('Hiding public keys takes block space and applies to old addresses and bare k1 alike',(()=>{const a=sim(Q({rot:30}),'W',18)[18],b=sim(START,'W',18)[18];return a.vRot>0&&a.slowB<b.slowB&&near(a.movB,b.movB,1e-6)&&near(match(Q({rot:30}),'H','slow').level[0].from,match(START,'H','slow').level[0].from,.01)})());
 // saved scenarios
 T('Every named scenario survives being saved and reopened, to the last digit',SC.every(([,,c],i)=>{const S={...START,...c,fee:2+i*.7},v={riv:i%2?'HX':'H',brk:i%3?'fast':'slow'},r=unpack('#'+pack(S,v));return Object.keys(START).every(k=>r.S[k]===S[k])&&r.view.riv===v.riv&&r.view.brk===v.brk}));
 return R}
if(typeof module!=='undefined'&&module.exports)module.exports.checks=checks;
