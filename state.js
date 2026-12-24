// ================= settings, saved scenarios and named scenarios. Used by the page and by the tests =================
const VERSION='3.2.3',CODE='s323',READS=['s32'];
// The code at the start of a link says which rules it was saved under. Links from versions 3.2 to 3.2.2 (s32) still open, with every setting kept.
// They give the same numbers here, except DoubleStone's when relabelled(S) is true. The page, the copied summary and the JSON file then say so.
const relabelled=S=>{const d=dates(S,'D');return S.vis>0&&d.bare<d.strong};
// [smallest, largest, slider step]. A saved value can fall between slider steps and is kept exactly.
const RANGE={T:[1,120,1],target:[50,99,1],tie:[0,250,10],minBand:[0,7,1],act:[3,48,1],actW:[-24,24,1],actH:[-24,24,1],actD:[-24,24,1],rP:[0,30,1],rK:[0,30,1],xW:[-12,24,1],xH:[-12,24,1],interim:[0,100,1],half:[1,36,1],paceW:[-50,100,5],block:[2,100,1],vb:[110,200,1],bL:[0,100,1],bM:[0,100,1],bS:[0,100,1],stay:[0,50,1],hold:[0,100,1],holdFix:[0,60,1],temp:[0,100,1],come:[1,60,1],later:[0,50,1],single:[0,100,1],covS:[0,100,1],covO:[0,100,1],accept:[0,100,1],defStart:[0,24,1],vis:[0,100,1],strictUse:[0,100,1],exp:[0,100,1],bareX:[0,3,.1],rot:[0,80,1],backup:[0,100,1],backupPub:[0,100,1],backupPerm:[0,100,1],commit:[-30,24,1],use:[-30,24,1],dorm:[0,4,.01],fee:[0,5000,.1]};
const WHOLE=['T','target','minBand','act','actW','actH','actD','rP','rK','xW','xH','defStart','commit','use'],MODES={holdMode:['linked','fixed'],expMode:['census','size','free'],order:['large','shared']},VIEW={riv:['H','HX'],brk:['slow','fast']};
const clean=v=>{const o={...START};if(v){for(const k in RANGE){const x=v[k];if(typeof x==='number'&&x>=RANGE[k][0]&&x<=RANGE[k][1]&&(!WHOLE.includes(k)||Number.isInteger(x)))o[k]=x}for(const k in MODES)if(MODES[k].includes(v[k]))o[k]=v[k]}return o};
const cleanView=v=>({riv:VIEW.riv.includes(v?.riv)?v.riv:'H',brk:VIEW.brk.includes(v?.brk)?v.brk:'slow'});
// A code lists every setting that differs from the starting point, as name-value pairs with every digit kept. Letters, digits and hyphens only:
// "m" is a minus sign and "p" a decimal point. s323-T-24-half-3p6123599479677746 means k1 breaks in month 24 and half-life 3.6123599479677746.
const word=x=>typeof x==='number'?String(x).replace('+','').replace(/-/g,'m').replace('.','p'):x,unword=x=>/^m?\d+(p\d+)?(em?\d+)?$/.test(x)?Number(x.replace(/m/g,'-').replace('p','.')):x;
const pack=(S,view)=>[CODE,...[...Object.keys(RANGE),...Object.keys(MODES)].filter(k=>S[k]!==START[k]).flatMap(k=>[k,word(S[k])]),...(view?Object.keys(VIEW).filter(k=>view[k]!==VIEW[k][0]).flatMap(k=>[k,view[k]]):[])].join('-');
// Gives {S, view}, or {old} for a link from another version, or null if it isn't a settings code at all.
const unpack=h=>{const a=(h||'').replace(/^#/,'').split('-');if(!/^s\d+$/.test(a[0]))return null;if(a[0]!==CODE&&!READS.includes(a[0]))return{old:a[0]};const o={};for(let i=1;i+1<a.length;i+=2)o[a[i]]=unword(a[i+1]);return{S:clean(o),view:cleanView(o)}};
const TWO=12/Math.log2(10);                                    // half-life at which 90% has moved after 12 months
// Named scenarios: [name, what it changes, settings]
const SC=[['Starting point','',{}],
['10/30/60 preferences','10% of large, 30% of medium and 60% of small coins prefer bare k1',{bL:10,bM:30,bS:60}],
['Key exposure by coin size','Measured by size instead of one rate',{expMode:'size'}],
['No coins left out as never moving','2.02M BTC is left out otherwise',{dorm:0}],
['Few holdouts','5% instead of 25%',{hold:5}],
['Many holdouts','60% instead of 25%',{hold:60}],
['Permanent holdouts have no backup','Everyone else keeps 90%',{backupPerm:0}],
['Hidden-key backups at 50%','Instead of 90%. Public keys stay at 90%, except permanent holdouts\', which follow their own rate',{backup:50,backupPerm:50}],
['Stronger-key wallets come 6 months later','For every option. Bare k1 created before then has no backup path',{rP:12}],
['The same, but early bare k1 includes a backup','Added at the start, usable once stronger-key wallets exist',{rP:12,commit:-6}],
['Early backups, and half take the first wallet','They use bare k1 while they wait, then pay for a second move',{rP:12,commit:-6,interim:50}],
['Bare-k1 wallets come 12 months later','Owners who prefer bare k1 wait for it',{rK:18}],
['The same, but nobody waits','They use stronger keys, which come first',{rK:18,interim:100}],
['Waystone wallets take 6 months longer','Hashstone isn\'t affected',{xW:6}],
['Hashstone wallets take 6 months longer','Waystone isn\'t affected',{xH:6}],
['Defaults cover single-signer wallets only','What the Waycover pledge asks for',{covO:0}],
['Owners hide public keys','30% a year, on old addresses and bare k1 alike',{rot:30}],
['Very little block space','3% of blocks, largest coins first',{block:3}],
['The same, but everyone shares it','3% of blocks, split evenly',{block:3,order:'shared'}],
['Two-year timeline','Nic Carter\'s adaptation of Chaincode\'s plan, with k1 breaking in month 24',{T:24,rP:0,rK:0,half:TWO}],
['Everything favours Waystone','More bare k1, few holdouts, weak defaults, fewer backups, quicker wallets',{bL:40,bM:40,bS:40,hold:5,temp:100,later:0,covS:40,covO:10,accept:60,backup:50,backupPerm:50,xW:-6}],
['Everything favours Hashstone','Little bare k1, firm holdouts, strong defaults, full backups, slower Waystone wallets',{bL:10,bM:10,bS:10,hold:60,temp:0,later:25,covS:95,covO:90,accept:95,backup:100,backupPerm:100,xW:6}]];
// The model takes one step a month. This runs the four comparisons again with 16, at the chosen dates only. changes = the answer is different: another
// design leads, or it becomes or stops being a tie. The page, the copied summary and the JSON file all warn from this one list.
const timeStep=S=>[['H','slow'],['H','fast'],['HX','slow'],['HX','fast']].map(([o,k])=>{const monthly=outcome(S,o,k),fine=outcome(S,o,k,S.T,16);return{o,k,monthly,fine,changes:monthly.lead!==fine.lead}});
// One-at-a-time ranges, chosen by hand for this page
const TR={T:[24,96],bAll:[5,50],hold:[5,60],holdFix:[1,12],temp:[0,100],come:[6,36],later:[0,25],stay:[0,20],act:[6,24],rP:[0,18],rK:[0,18],xW:[-6,12],xH:[-6,12],interim:[0,100],commit:[-12,0],half:[4,18],paceW:[-35,50],single:[25,75],covS:[40,95],covO:[0,90],accept:[50,100],defStart:[0,12],exp:[10,30],bareX:[.5,2],rot:[0,50],backup:[50,100],backupPerm:[0,100],minBand:[0,5],dorm:[0,3.5],block:[3,60],vb:[111,200]};
if(typeof module!=='undefined'&&module.exports)Object.assign(module.exports,{VERSION,CODE,READS,relabelled,RANGE,WHOLE,MODES,VIEW,clean,cleanView,pack,unpack,timeStep,SC,TR,TWO});
