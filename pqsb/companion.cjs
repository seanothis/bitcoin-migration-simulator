// External scenario analysis for 27 December 2026. Node 20+. Only writes CSVs in this folder.
// Usage: node companion.cjs /absolute/path/to/baseline/v3.2.5/model.js
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const engine=path.resolve(process.argv[2]||'model.js');
assert.equal(require('node:crypto').createHash('sha256').update(fs.readFileSync(engine)).digest('hex'),
'63ef33a76d8fe91a032d9f30f8b160d48f6dc4764922dc1b1888480fbc50366c','Supply the exact frozen file, LF line endings.');
const m=require(engine),S=m.START,P=m.pool(S),V=P.V,N=P.N,e=P.rate,L=P.g[0];
const opts=Object.keys(m.OPT),months=[6,12,18,24,36,48],fast=r=>r.slowB+r.stuckB;
const equal=(x,y)=>assert(Math.abs(x-y)<1e-5, [x,y].join(' vs '));
const csv=(f,data)=>{const cols=Object.keys(data[0]);fs.writeFileSync(path.join(__dirname,f+'.csv'),[cols.join(','),...data.map(r=>cols.map(c=>typeof r[c]==='number'?Number(r[c].toFixed(8)):r[c]).join(','))].join('\n')+'\n')};
const sim=(settings={},k=1)=>Object.fromEntries(opts.map(o=>[o,m.sim({...S,...settings},o,48,undefined,k)]));
const a=sim(), fine=sim({},16),late=sim({act:24}),slip=sim({act:18}),failed=sim({act:60});
const rate=t=>Math.min(t/18,1),s=0.05,exitVB=1192,monthly=30.4*144e6;
const dt=t=>Math.max(0,t-18),moved=t=>1-2**(-dt(t)/9),hold=.025*V;
for(let o of opts)for(let t=0;t<=48;t++){
 let r=a[o][t]; equal(fast(r)+r.strongB+r.safeB,V);equal(fast(failed[o][t]),V);
 equal(fast(a.H[t]),fast(a.D[t]));equal(fast(a.HX[t]),fast(a.DX[t]));
 assert(r.peak<.30);
 if(o!=='W')equal(r.legB,V*(1-moved(t)));
}
assert.equal(Math.round(fast(a.W[48])-fast(a.HX[48])),160009);
const rows=[];
function add(name,o,t,r,gross,ds,df,onward=0,ordinary=0){
 let afterS=r.slowB-ds,afterF=fast(r)-df;
 assert(afterF>=afterS-1e-6&&afterS>=-1e-6&&gross>=onward+ordinary-1e-6);
 rows.push({scenario:name,option:o,month:t,gross_entries_BTC:gross,exit_to_strong_BTC:onward,exit_to_old_hidden_BTC:ordinary,parked_BTC:gross-onward-ordinary,base_slow_BTC:r.slowB,base_fast_BTC:fast(r),net_slow_reduction_BTC:ds,net_fast_reduction_BTC:df,after_slow_BTC:afterS,after_hidden_stuck_BTC:afterF-afterS,after_fast_BTC:afterF});
}
for(let t=0;t<=48;t++)for(let o of opts){
 const r=a[o][t],q=rate(t),g=s*V*q;
 add('reset',o,t,r,0,0,0);
 for(let pct of [1,5,10]){let u=pct/100*q;add('uniform_'+pct,o,t,r,u*V,u*r.slowB,u*fast(r))}
 add('large_only_same_5pct',o,t,r,g,s*q*r.slowB,s*q*fast(r));
 // Cohort of 100k concealed-key institutional BTC. Assumes the same nine-month move clock to strong only.
 const c=1e5*q;
 add('custody_100k_hidden',o,t,r,c,0,c*(1-moved(t)));
 // Same common owners in each counterfactual, all strong-preferring and moving by M24.
 const early=g*Math.max(0,1-moved(t)/moved(24));
 add('early_same_5pct',o,t,r,g,early*e,early);
 // Permanent W refusers in other options only move to bare, with backupPerm on hidden keys.
 for(let pct of [40,60,100]){
  let size=hold*q*pct/100,df=size*(1-(o==='W'?0:(1-e)*S.backupPerm/100*moved(t)));
  add('permanent_refusers_'+pct,o,t,r,size,e*size,df)
 }
 for(let [label,run] of [['activation_24',late],['activation_18',slip],['no_activation',failed]]){
  const b=run[o][t];add(label+'_5',o,t,b,g,s*q*b.slowB,s*q*fast(b));
 }
 const u=Math.min(t/48,1)*.10;
 add('no_activation_ramp_10',o,t,failed[o][t],u*V,u*V*e,u*V);
 for(let dur of [6,30]){
  const out=g*Math.min(dt(t)/dur,1);add('safe_exit_'+dur+'m',o,t,r,g,s*q*r.slowB,s*q*fast(r),out);
 }
 // 20% exit to brand-new hidden traditional k1 in M24 and stay there, no recovery path.
 const leak=t>=24?.20*g:0;add('ordinary_exit_20pct',o,t,r,g,s*q*r.slowB,s*q*fast(r)-leak,0,leak);
}
// Additional sensitivity runs. All are independent of the 5% default companion example.
const sized=sim({expMode:'size'}),pSized=m.pool({...S,expMode:'size'}),eL=pSized.g[0].cut.eB;
for(let t=0;t<=48;t++) for(const o of opts){
 const q=rate(t),r=sized[o][t],g=s*q*V;
 // At zero congestion with equal behaviour, each band has identical fractions
 // left on legacy and bare paths, and its own public share. Backup rates are identical.
 add('by_size_uniform_5',o,t,r,g,s*q*r.slowB,s*q*fast(r));
 add('by_size_large_only_5',o,t,r,g,s*q*r.pathB*eL,s*q*(r.legB+r.bareB*(1-.9*(1-eL))));
 const k=a[o][t],u=s*Math.min(1,Math.max(0,t-12)/6);
 add('uniform_5_starts_M12',o,t,k,u*V,u*k.slowB,u*fast(k));
 // 1% in each of two alternative cohorts for matched amounts. Same people across designs.
 const n=.01*q*V,early=n*Math.max(0,1-moved(t)/moved(24));
 add('early_same_1pct',o,t,k,n,early*e,early);
 const cs=n*(1-moved(t));
 add('strong_hidden_1pct',o,t,k,n,0,cs);
 const cp=n*(1-moved(t));
 add('strong_exposed_1pct',o,t,k,n,cp,cp);
}
const duration=[];
for(let scenario of new Set(rows.map(r=>r.scenario)))for(let o of opts){
 const pts=rows.filter(r=>r.scenario===scenario&&r.option===o);
 assert.equal(pts.length,49);assert(pts.every((p,i)=>p.month===i));
 let accum=0;
 for(let i=1;i<=48;i++){
  accum+=(pts[i-1].net_fast_reduction_BTC+pts[i].net_fast_reduction_BTC)/2;
  if(months.includes(i))duration.push({scenario,option:o,month:i,fast_exposure_BTC_months_avoided_trapezoid:accum,mean_fast_reduction_to_date_BTC:accum/i})
 }
}
csv('duration',duration);
csv('monthly',rows);csv('checkpoints',rows.filter(r=>months.includes(r.month)));
const costs=[];
for(const [policy,btc,n] of [['uniform_5',s*V,s*N],['large_only_same_5pct',s*V,s*V/L.V*L.N],['custody_100k_10per',1e5,1e4],['custody_100k_100per',1e5,1e3],['custody_100k_1000per',1e5,100],['whole_pool',V,N]]){
 for(let f of [1,2,10,50])for(let x of [1077,1192]){
 let entry=n*S.vb,exit=n*x;costs.push({policy,BTC:btc,one_lock_per_input:n,entry_vB_each:S.vb,exit_vB_each:x,fee_sat_per_vB:f,entry_MvB:entry/1e6,exit_MvB:exit/1e6,entry_fees_BTC:entry*f/1e8,exit_fees_BTC:exit*f/1e8,both_fees_BTC:(entry+exit)*f/1e8,entry_days_at_30pct:entry/43.2e6,exit_days_at_30pct:exit/43.2e6});
 }}
csv('physical_costs',costs);
// For the uniform slice, service demand and BTC both scale. Transform the capacity
// input for the remaining population. Exits have fixed priority from month 19.
// Month 1..18 funding fits even at 3%. No congestion from the entry stage.
const capRows=[];
for(let block of [3,30])for(let order of ['large','shared'])for(let k of [1,16]){
 let init=sim({block,order},k);
 for(let monthsOut of [0,30,6]){
 let reserve=monthsOut?s*N*exitVB/monthsOut:0;
 if(reserve>=block*.01*monthly||monthsOut===6&&block===3)continue;
 const eqBlock=(block-reserve/monthly*100)/(1-s);
 let result=sim({block:eqBlock,order},k);
 for(let o of opts)for(let t of months){
 let r=result[o][t],b=init[o][t],u=s*rate(t),rem=1-u;
 let exit=monthsOut?Math.min(dt(t)/monthsOut,1):0;
 let scaled=rem*fast(r),bs=rem*r.slowB;
 if(monthsOut===6)assert(r.peak<eqBlock*.01); // after month 24 even the reduced budget was ample
 if(block===30) equal(scaled,rem*fast((k===1?a:fine)[o][t]));
 assert(s*N*S.vb/18<=block*.01*monthly);
 let newvb=rem*(r.vFirst+r.vLater)+u*N*(S.vb+exitVB*exit);
 capRows.push({block_pct:block,order,steps_per_month:k,exit_duration_months_zero_means_parked:monthsOut,option:o,month:t,monthly_exit_reservation_pct_of_network:100*reserve/monthly,remaining_cohort_engine_block_pct:eqBlock,base_fast_BTC:fast(b),after_fast_BTC:scaled,net_fast_reduction_BTC:fast(b)-scaled,base_slow_BTC:b.slowB,after_slow_BTC:bs,net_slow_reduction_BTC:b.slowB-bs,all_fees_at_2_BTC:2*newvb/1e8,incremental_fees_at_2_BTC:2*(newvb-b.vFirst-b.vLater)/1e8});
 }
 }}
csv('capacity',capRows);
// Resolution-specific delay tests. Each comparison uses matched substeps.
const sens=[],delayRows=[];
for (const [k,run] of [[1,a],[16,fine]]) {
  const lag6=k===1?slip:sim({act:18},k), lag12=k===1?late:sim({act:24},k);
  for(const t of months) {
    const b=fast(run.W[t])-fast(run.HX[t]),factor=(1-e)*.9*moved(t);
    const f=z=>factor>0?Math.max(0,(b+z)/factor):'NA';
    const cost=delayed=>(1-s)*(fast(delayed.W[t])-fast(run.W[t]));
    sens.push({
      month:t, steps_per_month:k, baseline_HX_lead_BTC:b, uniform_5_HX_lead_BTC:b*(1-s),
      permanent_W_refusal_pool_BTC:hold,difference_per_refuser_BTC:factor,
      break_even_refuser_BTC:f(0),to_W_lead_of_50000_BTC:f(50000),
      permanent_60pct_HX_lead_BTC:b-.6*hold*factor,
      uniform_5_W_6m_delay_cost_vs_W_BTC:cost(lag6),uniform_5_W_12m_delay_cost_vs_W_BTC:cost(lag12)
    });
  }
  // With no queues and uniform uptake by M18, exposure at M48 is (1-q)*F.
  // Compare a delayed upgrade WITH the voluntary route to the same upgrade
  // on time WITHOUT the route. This is a different comparator from cost().
  for (const [d,r] of [[1,sim({act:13},k)],[3,sim({act:15},k)],[6,lag6],[12,lag12],[null, k===1?failed:sim({act:60},k)]]) {
    for (const o of ['W','HX']) {
      const onTime=fast(run[o][48]),delayed=fast(r[o][48]);
      assert(run[o][48].peak<S.block/100 && r[o][48].peak<S.block/100);
      assert(delayed >= onTime && onTime>0);
      if (d===null) equal(delayed,V);
      const q=1-onTime/delayed;
      equal((1-q)*delayed,onTime);
      assert(q*N*S.vb/18 <= S.block/100*monthly);
      delayRows.push({
        option:o,month:48,steps_per_month:k,activation_delay_months:d??'no_activation_by_48',
        on_time_no_PQSB_fast_BTC:onTime,delayed_no_PQSB_fast_BTC:delayed,
        delayed_5pct_fast_BTC:(1-s)*delayed,
        extra_fast_delayed_5pct_vs_on_time_none_BTC:(1-s)*delayed-onTime,
        extra_fast_delayed_5pct_vs_on_time_5pct_BTC:(1-s)*(delayed-onTime),
        uniform_pct_for_equality_vs_on_time_none:100*q,uniform_BTC_for_equality_vs_on_time_none:q*V
      });
    }
  }
}
csv('thresholds',sens);
csv('delay-comparison',delayRows);
console.log('Verified frozen source, balance identities, complementary cohorts, default capacity and duplicate designs.');
console.table(sens.filter(r=>r.month===48));
console.table(capRows.filter(x=>x.month===48&&x.order==='large'&&x.steps_per_month===1&&['HX','W'].includes(x.option)).map(x=>[x.block_pct,x.exit_duration_months_zero_means_parked,x.option,Math.round(x.net_fast_reduction_BTC),Math.round(x.after_fast_BTC),x.incremental_fees_at_2_BTC.toFixed(2)]));

// Additional pace sensitivity at M48. Use independent engine runs, not the
// nine-month cohort shortcuts in the other tables. Only the half-life and
// activation date vary. Under both schedules early entries finish by M18.
const paceRows = [];
const sampleBTC = 5_000_000;
const sampleShare = sampleBTC / V;
for (const k of [1, 16, 256]) {
  for (const half of [9, 18, 36]) {
    for (const o of ['W', 'HX']) {
      const score = act => {
        const row = m.sim({...S, half, act}, o, 48, undefined, k).at(-1);
        assert(row.peak < S.block / 100);
        equal(fast(row) + row.strongB + row.safeB, V);
        return fast(row);
      };
      const onTime = score(12);
      for (const d of [6, null]) {
        const lateScore = score(d === null ? 60 : 12+d);
        if (d === null) equal(lateScore, V);
        const share = (lateScore - onTime) / lateScore;
        assert(share >= 0 && share <= 1);
        equal((1-share) * lateScore, onTime);
        assert(Math.max(share,sampleShare) * N * S.vb / 18 < S.block/100 * monthly);
        if (half === 9 && k !== 256) {
          const ref = delayRows.find(r => r.option === o && r.steps_per_month === k &&
            r.activation_delay_months === (d ?? 'no_activation_by_48'));
          equal(share*100, ref.uniform_pct_for_equality_vs_on_time_none);
        }
        const onTimeWithEarly = (1-sampleShare)*onTime;
        const lateWithEarly = (1-sampleShare)*lateScore;
        paceRows.push({
          option:o, month:48, steps_per_month:k, move_half_life_months:half,
          activation_delay_months:d ?? 'no_activation_by_48',
          on_time_no_PQSB_fast_BTC:onTime, delayed_no_PQSB_fast_BTC:lateScore,
          uptake_pct_for_equality_vs_on_time_none:share*100,
          uptake_BTC_for_equality_vs_on_time_none:share*V,
          illustrative_early_BTC:sampleBTC, illustrative_early_pct:sampleShare*100,
          on_time_with_5m_fast_BTC:onTimeWithEarly, delayed_with_5m_fast_BTC:lateWithEarly,
          extra_fast_delayed_5m_vs_on_time_none_BTC:lateWithEarly-onTime,
          extra_fast_delayed_5m_vs_on_time_5m_BTC:lateWithEarly-onTimeWithEarly
        });
      }
    }
  }
}
assert.equal(paceRows.length, 36);
csv('pace-comparison', paceRows);
console.log('Verified 36 timing comparisons at three migration speeds and three resolutions.');
