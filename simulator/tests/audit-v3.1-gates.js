'use strict';
// Regression checks for a follow-up implementing the v3.1 model API.
// A nonzero exit is EXPECTED for the archived release candidate.
const path=require('node:path');
const m=require(path.resolve(process.argv[2]||'migration-simulator-v3.1','model.js'));
const Q=p=>({...m.START,...p}),at=(s,o)=>m.sim(s,o,s.T)[s.T],d=(s,o,k)=>m.KIND[k](at(s,o))-m.KIND[k](at(s,'W'));
let n=0,fails=0;
function test(label,pass){n++;console.log(pass?'PASS':'FAIL',label);if(!pass)fails++}
const standard=m.match(Q({T:24,bL:40,bM:40,bS:40,rK:18,bareX:2}),'H','slow','O');
test('Both old crossings are retained',standard.level.length===2&&Math.abs(standard.level[0].from-9.617)<.001&&Math.abs(standard.level[1].from-13.366)<.001);
const jump=m.match(Q({T:24,use:6}),'HX','fast','O');
test('Month 18 is the last qualifying whole month',jump.latest===18);
test('The recovery jump has no exact match',jump.level.length===0);
test('The recovery jump has no 50,000 BTC tie',jump.tie.length===0);
const both=Q({rK:18,interim:100,defStart:12,T:24});
test('Before the default is available, first-wallet adopters match under H and HX',['movB','bareB','strongB','slowB','stuckB'].every(k=>Math.abs(at(both,'H')[k]-at(both,'HX')[k])<.001));
const controlled=Q({rK:18,interim:100,defStart:12,T:48,hold:0,covS:100,covO:100,accept:100});
test('Identical policies follow identical paths with a late default',Math.abs(d(controlled,'HX','fast'))<.001);
test('No fallback credit before usability',at(Q({T:24,rP:18,commit:-12}),'H').safeB<.001);
test('Independent practical tie boundaries on the whole-percent slider',[25,26,41,56,57].map(backupPerm=>m.outcome(Q({backupPerm}),'HX','fast').lead).join('/')==='W/tie/tie/tie/HX');
console.log(n-fails,'of',n,'passed');process.exitCode=fails?1:0;
