// Quick check for the Bitcoin Migration Simulator, engine v3.2.5.
//
// Adapted from the original quick-check.js. 33 checks, with whole script
// verification and a stop before loading any code on a digest mismatch.
//
//   node tests/quick-check.cjs index.html
//   node tests/quick-check.cjs simulator/
//
// Node 20+. Read-only. No network or packages. Exit 0 = success, 1 = failed
// checks, 2 = usage / unreadable input. For trusted project builds only.
// This checks the three reviewed scripts and selected engine results. It
// does not run the UI or verify the behaviour of other scripts on the page.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),
  crypto=require('node:crypto'),started=process.hrtime.bigint();

const FILES=[
  ["model.js","model","63ef33a76d8fe91a032d9f30f8b160d48f6dc4764922dc1b1888480fbc50366c"],
  ["state.js","state","c3855162d11437f12b591061810f09341463e0898dadf6f85f5cd79673ba32f6"],
  ["checks.js","checks-code","ed70ed5665cb01c7d6e91aeb8997b18c15ce13f63e6cec3f5bee0ee7dfa8428e"]];

const target=process.argv[2];
if(!target||!fs.existsSync(target)){
  console.error('Usage: node tests/quick-check.cjs <built index.html or source folder>');
  process.exit(2);
}
let failed=0,count=0;
const check=(name,ok,note)=>{count++;if(!ok)failed++;console.log(
  (ok?'pass':'FAIL')+'  '+name+(ok||!note?'':'  ['+note+']'))};

// 1. Hash the whole file, or the complete inline payload in the known
// v3.2.5 / 4.0-rc.5 build format. The build inserts exactly one LF after the
// opening tag. Preserve every other byte, including the final newline.
// Refuse missing, duplicated or changed wrappers rather than guessing.
const src=[];
try {
  const page=fs.statSync(target).isFile()?fs.readFileSync(target):null;
  // Latin-1 gives a reversible 1:1 byte view for locating ASCII tags.
  const html=page===null?null:page.toString('latin1');
  const scripts=html===null?[]:[...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script\s*>/gi)];
  console.log('Engine files');
  for(const [name,id,hash] of FILES) {
    let bytes;
    if(html===null) bytes=fs.readFileSync(path.join(target,name));
    else {
      const blocks=scripts.filter(m=>{
        const attr=m[1].match(/\sid\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))/i);
        return attr && (attr[1]??attr[2]??attr[3])===id;
      });
      if(blocks.length!==1 || blocks[0][1].trim()!=='id="'+id+'"' ||
         !blocks[0][2].startsWith('\n')) {
        check(name+' script block',false,'Expected one inline script with id="'+id+'" and an opening LF');
        continue;
      }
      bytes=Buffer.from(blocks[0][2].slice(1),'latin1');
    }
    const got=crypto.createHash('sha256').update(bytes).digest('hex');
    check(name+' is unchanged',got===hash,got);
    src.push(bytes);
  }
} catch(e) {console.error('Cannot read input: '+e.message);process.exit(2)}
if(failed || src.length!==FILES.length) {
  console.error('Stopped before loading engine code. Check the build and compare with the frozen reference.');
  process.exit(1);
}

// 2. Does it still give known results? BTC to the nearest whole coin, 48 months unless stated.
const box={exports:{}};
try{vm.runInThisContext('(function(module){'+src.map(b=>b.toString('utf8')).join('\n')+'\n})')(box)}
catch(e){console.log('FAIL  the engine did not load  ['+e.message+']');process.exit(1)}
const m=box.exports,set=c=>({...m.START,...c});
const near=(name,got,want)=>check(`${name}: ${want.toLocaleString('en')}`,Math.abs(got-want)<=1,'got '+got);
const at=(o,c={})=>{const s=set(c);return m.sim(s,o,s.T)[s.T]};
// Above zero means Waystone leaves less BTC at risk. Below zero means the other option does.
const gap=(c,o='HX',kind='fast',steps)=>{const s=set(c);return m.outcome(s,o,kind,s.T,steps).d};

console.log('\nStarting results: public key, hidden with no safe spend, fast total');
for(const[o,name,a,b,t]of[['W','Waystone',475502,1918261,2393763],['H','Hashstone',920851,1665987,2586838],['HX','Hashstone strict',669262,1564492,2233754],['D','DoubleStone',920851,1665987,2586838],['DX','DoubleStone strict',669262,1564492,2233754]]){
  const r=at(o);near(name+', public',r.slowB,a);near(name+', hidden',r.stuckB,b);near(name+', total',r.slowB+r.stuckB,t)}

console.log('\nWaystone against strict Hashstone, fast break');
near('14% linked refusal, just outside a tie',gap({hold:14}),50135);
near('14.01% linked refusal, just inside a tie',gap({hold:14.01}),49944);
near('Strict defaults 12 months later',gap({defStart:12}),62362);
near('3% of block space, large coins first',gap({block:3}),-64489);
near('3% of block space, shared evenly',gap({block:3,order:'shared'}),375974);
near('50% linked refusal and 47% backups, monthly',gap({hold:50,backup:47,backupPerm:47}),54801);
near('The same, 16 steps a month',gap({hold:50,backup:47,backupPerm:47},'HX','fast',16),50105);

console.log('\nDoubleStone with a 30% label effect');
near('Same start, against strict Hashstone',(r=>r.slowB+r.stuckB)(at('DX',{vis:30}))-(r=>r.slowB+r.stuckB)(at('HX',{vis:30})),-75144);
near('One month later',(r=>r.slowB+r.stuckB)(at('DX',{vis:30,actD:1}))-(r=>r.slowB+r.stuckB)(at('HX',{vis:30})),67165);

console.log('\nDates, warnings and links');
check('Defaults that start in month 30 change nothing by month 24',m.dates(set({T:24,defStart:12}),'HX').def===30&&at('H',{T:24,defStart:12}).slowB===at('HX',{T:24,defStart:12}).slowB);
check('Waystone has no migrated coins still exposed',[{block:3,order:'shared'},{rot:30}].every(c=>{const r=at('W',c);return r.bareB-r.safeB===0}));
const moves=c=>m.timeStep(set(c)).filter(x=>x.changes&&!x.same).map(x=>x.o+' '+x.k).join(', ')||'none';
check('31% linked refusal: only plain Hashstone is sensitive to the time step',moves({hold:31})==='H fast',moves({hold:31}));
check('Starting settings: no time-step warning',moves({})==='none',moves({}));
check('A shared link keeps 14.01% exactly',m.pack(set({hold:14.01}))==='s323-hold-14p01'&&m.unpack('#s323-hold-14p01').S.hold===14.01);
check('Links from versions 3.2 to 3.2.2 still open',m.unpack('#s32-hold-14').S.hold===14);

const took=Number(process.hrtime.bigint()-started)/1e9;
console.log(`\n${count-failed} of ${count} passed in ${took.toFixed(1)} seconds.`);
console.log(failed?'Stop and inspect the failed checks.':'Reviewed script hashes and selected engine checks passed. Check changed UI behaviour separately.');
process.exit(failed?1:0);
