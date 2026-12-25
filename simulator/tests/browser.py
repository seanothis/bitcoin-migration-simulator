"""Optional browser test. Needs Python Playwright and a Chromium-based browser:
     python3 tests/browser.py [path to browser]
It saves every named scenario as a link, reopens each one with empty storage, and compares the settings, the whole CSV, the milestones,
the fees and everything shown on the page. It then checks the reviews' page-level counterexamples and tries random settings.
There are no fixed waits. The page marks itself "working" as soon as a setting changes and "done" once every part of it is up to date,
and each step here waits for "done"."""
import json, os, sys
from playwright.sync_api import sync_playwright
PAGE='file://'+os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'index.html')
IDS=['bar','lead','start','hs','mile','meas','measTxt','cost','costH','pay','lab','led','perm','permTxt','overlap','tor','flat','d1','d2','d3','sc']
bad=[]; n=0
def ok(name,good,note=''):
    global n; n+=1
    if not good: bad.append(name)
    print(('  pass  ' if good else '  FAIL  ')+name+(f'  [{note}]' if note else ''))
with sync_playwright() as p:
    b=p.chromium.launch(**({'executable_path':sys.argv[1]} if len(sys.argv)>1 else {}),args=['--no-sandbox'])
    errs=[]; net=[]
    done=lambda g:g.wait_for_function("document.documentElement.dataset.state==='done'",timeout=120000)
    def page(url=PAGE,w=1240):
        c=b.new_context(viewport={'width':w,'height':1000},accept_downloads=True); g=c.new_page()
        g.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}}})")   # keeps copied text inside the test page
        g.on('pageerror',lambda e:errs.append(str(e))); g.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
        g.set_default_timeout(120000); g.goto(url); done(g); return g
    def get(g,i):
        with g.expect_download() as d: g.click('#'+i)
        return open(d.value.path(),encoding='utf-8').read()
    def copied(g):
        g.evaluate("window.copied=''"); g.click('#copy'); g.wait_for_function("window.copied!==''"); return g.evaluate('window.copied')
    seen=lambda g:g.evaluate("ids=>ids.map(i=>document.getElementById(i).innerText).join('\\n~\\n')",IDS)
    put=lambda g,q:(g.evaluate("q=>{for(const[k,v]of Object.entries(q)){const s=k==='fee'?document.getElementById('fee'):document.querySelector(`input[data-k=${k}]`);s.value=v;s.dispatchEvent(new Event('input',{bubbles:true}))}}",q),done(g))
    g=page(); names=g.evaluate("[...document.querySelectorAll('[data-sc]')].map(e=>e.innerText)")
    print('Named scenarios, saved and reopened'); worst=None
    for i,name in enumerate(names):
        g.click('#reset'); done(g); put(g,{'fee':2+i*.7}); g.click(f'[data-sc="{i}"]'); done(g)
        g.locator('[data-r=HX]').first.click(); g.locator('[data-b=fast]').first.click(); done(g)
        before=(json.loads(get(g,'json')),get(g,'csv'),seen(g)); g.click('#link'); g.wait_for_function("location.hash.length>1"); done(g); still=seen(g)==before[2]; h=page(g.url)
        after=(json.loads(get(h,'json')),get(h,'csv'),seen(h)); h.context.close()
        ok(name,still and before==after,f"half-life {after[0]['settings']['half']}, fee {after[0]['settings']['fee']}" if i==names.index('Two-year timeline') else '')
    print('Pages, state and counterexamples')
    g.click('#reset'); done(g); a=json.loads(get(g,'json')); ok('Reset clears the link, the fee and the view',g.evaluate('location.hash')=='' and g.input_value('#fee')=='2' and a['settings_code']=='s323' and a['view']=={'riv':'H','brk':'slow'})
    put(g,{'fee':20}); c=json.loads(get(g,'json')); ok('Changing the fee changes the saved file',c['settings']['fee']==20 and c['settings_code']=='s323-fee-20'); g.reload(); done(g); ok('The fee survives a reload',g.input_value('#fee')=='20')
    g.click('#reset'); put(g,{'T':12}); t=g.inner_text('[data-need]'); ok('Break in month 12: no winner claimed','equal' in t and 'leaves less' not in t,t)
    g.click('#reset'); put(g,{'bAll':0}); t=g.inner_text('#hs'); ok('No bare k1: month 18, not 17','Month 18' in t and 'Month 17' not in t and 'Exactly equal' in t and 'Exactly level in month 18.' in t)
    cell=lambda n:g.evaluate("n=>document.querySelectorAll('#hs .when')[n].children[1].innerText",n)          # Hashstone's date moves: 0 plain slow, 1 plain fast, 2 strict slow, 3 strict fast
    g.click('#reset'); put(g,{'T':24,'use':6}); t=cell(3); j=json.loads(get(g,'json'))['timing']['HX fast']['hashstone_date_moves']; ok('A backup that comes too late: month 18, a jump, no level point and no tie','Month 18' in t and 'is never level' in t and 'Exactly' not in t and 'Within' not in t and j['latest']==18 and not j['level'] and not j['tie'],t.replace('\n',' '))
    g.click('#reset'); g.evaluate("document.querySelectorAll('details').forEach(d=>{if(d.id!=='chk')d.open=true})"); put(g,{'T':24,'block':3,'rot':30}); g.click('[data-m=order][data-v=shared]'); done(g); t=cell(2); j=json.loads(get(g,'json'))['timing']['HX slow']['hashstone_date_moves']; ok('Crossings inside one month: whole months lead, and the estimates are marked as unreliable','Months 21 to 24' in t and 'too coarse to trust' in t and any(abs(z['from']-18.09752)<1e-4 for z in j['level']) and any(abs(z['from']-18.49933)<1e-4 for z in j['level']),t.replace('\n',' '))
    g.click('#reset'); put(g,{'T':24,'rK':18,'interim':100,'defStart':12}); j=json.loads(get(g,'json'))['timing']; ok('A default that isn\'t out yet changes nothing',j['HX fast']['result']=='equal' and j['HX slow']['result']=='equal')
    g.click('#reset'); done(g); t=g.inner_text('#permTxt'); ok('Holdout backups: 41% shown with its tie range','level at about 41%' in t and 'exactly' not in t and 'From 26% to 56%, the two are within 50k BTC' in t,t.replace('\n',' ')); t=g.inner_text('#start')+g.inner_text('[data-c=backupPerm]'); ok('The 90% backup rate is marked as unverified','90% backup rate, which nobody has verified' in t and 'Illustrative, not verified' in t)
    a=g.inner_text('#overlap'); put(g,{'rK':18}); c=g.inner_text('#overlap'); ok('The overlap statement follows the settings','overlap' in a and 'up to 996k BTC apart' in c,c)
    g.click('#reset'); put(g,{'T':24,'rP':18}); t=g.inner_text('#permTxt'); ok('Holdouts with no usable backup yet are still counted','134k BTC' in t and 'Nobody can spend through a backup by month 24' in t,t)
    g.click('#reset'); put(g,{'rP':12,'rot':30,'later':0,'backup':100,'backupPub':100,'backupPerm':100}); t=g.inner_text('#measTxt'); ok('Early coins spent again since are described as able to have a backup','1.34M BTC' in t and '66k BTC of that has been spent again since then' in t and 'could have one now' in t and '1.27M of the 3.26M BTC on bare k1 has no usable backup' in t,t)
    g.click('#reset'); put(g,{'hold':35,'accept':0}); t=g.inner_text('[data-need]'); ok('A lead at 0% that is inside the tie band says so','leaves less even at 0%, though it\'s within 50k BTC up to 3%' in t,t)
    g.click('#reset'); done(g); h=get(g,'csv').split('\n',1)[0]; ok('The CSV column has its new name',h.count(',')==27 and 'bare_k1_created_before_backups_btc' in h and 'no_backup_committed' not in h)
    g.click('#reset'); put(g,{'T':24,'bAll':40,'rK':18,'bareX':2}); x=[]
    for act in (-12,0): put(g,{'actH':act}); x.append(g.evaluate("document.querySelectorAll('#hs .when')[0].children[1].innerText"))
    ok('Two crossings: the same answer wherever Hashstone is set',x[0]==x[1] and 'Months 10 to 13' in x[0] and '9.6 and 13.4' in x[0],x[0].replace('\n',' '))
    g.click('#reset'); put(g,{'T':84,'actW':-12}); t=g.evaluate("document.querySelectorAll('#hs .when')[3].children[0].innerText"); ok('No exact match still shows the tie range','None' in t and 'Within 50k BTC in months 6 to 9' in t,t.replace('\n',' '))
    g.click('#reset'); put(g,{'T':20,'half':1,'hold':75,'come':1,'temp':100}); ok('Settings too fast for monthly steps show a warning',g.is_visible('#step')); g.click('#reset'); done(g); ok('and the starting point doesn\'t',not g.is_visible('#step'))
    g.evaluate("document.querySelectorAll('details').forEach(d=>{if(d.id!=='chk')d.open=true})"); g.click('[data-m=holdMode][data-v=fixed]'); put(g,{'bAll':2,'holdFix':5}); t=' '.join(json.loads(get(g,'json'))['readable']); ok('An impossible holdout size isn\'t exported as if it were used','5% requested, but only' in t)
    print('Reporting: the version 3.2 review')
    def at(code):
        z=page(PAGE+'#'+code); return z,copied(z),json.loads(get(z,'json'))
    z,c,j=at('s32-T-20-half-1-hold-75-temp-100-come-1'); w=z.inner_text('#step'); T=j['timing']; ok('The time-step warning is on the page, in the copied summary and in the JSON file, word for word',z.is_visible('#step') and w in c and any(w in x for x in j['summary']) and w in j['warnings'],w)
    ok('Only the affected comparison is marked',[k for k in T if T[k]['depends_on_time_step']]==['H fast'] and T['H fast']['result']=='W' and T['H fast']['result_16_steps']=='H' and round(T['H fast']['difference_btc_16_steps'])==-105898 and [x.split(':')[0] for x in c.split('\n') if 'This depends on the time step' in x]==['Against plain Hashstone, fast break']); z.context.close()
    z,c,j=at('s32'); ok('No warning at the starting point',not z.is_visible('#step') and 'Warning' not in c and 'depends on the time step' not in c and j['warnings']==[] and not any(j['timing'][k]['depends_on_time_step'] for k in j['timing']) and 'Dates with a decimal are estimates' in c); z.context.close()
    z,c,j=at('s32-T-24-block-3-rot-30-order-shared'); ok('Estimates too fine for monthly steps are marked in the JSON file',j['timing']['HX slow']['estimates_too_fine']=={'waystone_date_moves':False,'hashstone_date_moves':True} and any('strict defaults in a slow break' in x and "Hashstone's date moves" in x for x in j['warnings']) and 'too coarse to trust' in c); z.context.close()
    z,c,j=at('s32-T-24-hold-0-bareX-0-backup-100-use-6'); t=z.evaluate("document.querySelectorAll('#hs .when')[3].children[1].innerText"); L=[x for x in c.split('\n') if x.startswith('Against Hashstone with strict defaults, fast')][0]; ok('A jump from exact equality is reported as level',all('Exactly level in month 18.' in x and 'jumps straight to 543k BTC more' in x and 'never level' not in x and '0 BTC less' not in x for x in (t,L)) and j['timing']['HX fast']['hashstone_date_moves']['wholeLevel']==[{'from':18,'to':18}],t.replace('\n',' ')); z.context.close()
    z,c,j=at('s32-rP-12-later-0-rot-30-backup-0-backupPub-0-backupPerm-0'); t=z.inner_text('#measTxt'); ok('With no backup coverage, nothing is called backed up','could have one now' in t and 'none of the 3.26M BTC on bare k1 has a usable backup' in t and 'gained' not in t,t); z.context.close()
    z,c,j=at('s32-T-25-rP-12-rot-1'); t=z.inner_text('#measTxt'); ok('An amount under 500 BTC is not reported as none','217 BTC of that has been spent again since then' in t and 'None of it has been spent again' not in t,t); z.context.close()
    z,c,j=at('s32-T-25-rP-12'); t=z.inner_text('#measTxt'); ok('and none is still reported as none','None of it has been spent again since then' in t,t); z.context.close()
    z,c,j=at('s32-minBand-5-bL-0'); t=z.inner_text('#permTxt'); ok('No cause is given when it isn\'t certain','120k BTC' in t and "doesn't change the at-risk figures" in t and 'early' not in t,t); z.context.close()
    z,c,j=at('s32'); t=z.inner_text('body'); ok('The public-key note says what it covers',"except permanent holdouts', which follow their own rate" in t); ok('The slow-break statement has its condition','nobody pays to hide them' in t); ok('The unsupported statement about a lab is gone','one of the labs' not in t and 'made by Anthropic' in t); z.context.close()
    print('DoubleStone: the version 3.2.2 review')
    NOTE='can differ from versions 3.2 to 3.2.2'; z,c,j=at('s32-vis-20-rP-8'); t=z.inner_text('#twin'); fast=lambda g,n:g.evaluate("n=>{const r=document.querySelectorAll('#meas tr')[6].children;return r[n].innerText.split(' BTC')[0]}",n)
    ok('An old link opens with its settings kept and gets a new code',j['settings']['vis']==20 and j['settings']['rP']==8 and j['settings_code']=='s323-rP-8-vis-20' and j['version']=='3.2.5')
    ok('The page, the summary and the JSON file say its DoubleStone figures differ, word for word',NOTE in t and t in c and t in j['warnings'] and t in ' '.join(j['summary']),t)
    old=page('file://'+os.path.join(os.path.dirname(PAGE[7:]),'previous-versions','version-3.2.2.html')+'#s32-vis-20-rP-8'); was,now=[[fast(y,i) for i in range(1,6)] for y in(old,z)]
    ok('Waystone and Hashstone figures match the version 3.2.2 page, and DoubleStone\'s differ',was[:3]==now[:3] and was[3]!=now[3] and was[4]!=now[4],f'fast break, before {was}, after {now}'); old.context.close(); z.context.close()
    old=page('file://'+os.path.join(os.path.dirname(PAGE[7:]),'previous-versions','version-3.2.2.html')+'#s323-vis-20-rP-8'); ok('The version 3.2.2 page refuses a new link instead of showing it with old rules','another version' in old.inner_text('#msg') and old.input_value('input[data-k=vis]')=='0'); old.context.close()
    for code in('s32','s32-vis-20','s32-rP-8','s32-vis-20-rK-12','s323-actD-6'):
        z,c,j=at(code); ok(f'No such note where nothing differs: {code}',NOTE not in z.inner_text('body') and NOTE not in c and not any(NOTE in x for x in j['warnings'])); z.context.close()
    g.click('#reset'); done(g); put(g,{'vis':20,'rP':8}); q=g.inner_text('#twin'); put(g,{'vis':0}); ok('The note follows the settings',NOTE in q and NOTE not in g.inner_text('#twin')); t=g.evaluate("document.querySelector('[data-c=vis] small').textContent"); ok('The label setting is described as an assumption','Assumed' in t and 'Nobody has measured this' in t and 'defaults missed' not in t,t)
    z=page(); z.evaluate("localStorage.clear();localStorage.setItem('sim-v32','s32-fee-7-T-30')"); z.reload(); done(z); ok('Settings kept in the browser by version 3.2.2 are still picked up',z.input_value('#fee')=='7' and json.loads(get(z,'json'))['settings']['T']==30); z.context.close()
    print('Reporting: the version 3.2.3 review')
    FLIP='s323-T-14-actH-12-actD-m11-rP-0-rK-0-half-1-block-100-bL-100-bM-100-bS-100-hold-100-temp-100-come-1-exp-0-expMode-free'
    z,c,j=at(FLIP); w=z.inner_text('#step'); T=j['timing']; ok('A warning about DoubleStone names both kinds, the break and the direction',z.is_visible('#step') and 'against plain DoubleStone in a fast break, from Waystone 905k less to DoubleStone 710k less; and against DoubleStone with strict defaults in a fast break, from Waystone 640k less to DoubleStone 851k less.' in w and 'Hashstone' not in w,w)
    ok('It is in the copied summary and the JSON file, word for word and once each',c.count(w)==1 and j['warnings']==[w] and sum(w in x for x in j['summary'])==1)
    ok('No Hashstone comparison is marked, because none changes',not any(T[k]['depends_on_time_step'] for k in T) and sorted(T)==['H fast','H slow','HX fast','HX slow'] and 'This depends on the time step' not in c and 'both DoubleStone options' in j['timing_note']); z.context.close()
    z,c,j=at('s323-T-20-half-1-hold-75-temp-100-come-1'); w=z.inner_text('#step'); ok('A Hashstone-only warning reads as before',w=="Treat these results as rough. They depend on the size of the model's time step. With 16 steps a month instead of one, the answer changes against plain Hashstone in a fast break, from Waystone 114k less to Hashstone 106k less. The rest don't change sides, but move by up to 158k BTC.",w); z.context.close()
    z,c,j=at('s323-T-8-act-3-actW-m5-actH-m5-actD-2-half-1-hold-75-temp-100-come-1'); w=z.inner_text('#step'); ok('Where DoubleStone matches Hashstone by its dates alone, one clause covers both',w.count('in a fast break')==1 and 'with the same change against plain DoubleStone' in w,w); z.context.close()
    z,c,j=at('s323-T-15-act-8-actD-m3-rP-4-rK-5-half-2-bL-45-bM-45-bS-45-hold-60-come-3'); w=z.inner_text('#step'); ok('A change into a tie, in a slow break','against plain DoubleStone in a slow break, from Waystone 71k less to tie, 47k.' in w and w in c,w); z.context.close()
    z,c,j=at('s323-target-75-act-3-rP-0-rK-2-interim-100-half-1-block-100-bL-100-bM-100-bS-100-hold-0-later-0'); M=[z.evaluate("n=>document.querySelectorAll('#mile tr')[n].children[2].innerText",n) for n in(1,3)]; said=lambda L,n:any(l.startswith(n+': ') and l.endswith('75% with no bare-k1 path month 5') for l in L)
    ok('A limit that is reached: the page, the copied summary and the JSON file all say month 5',all(x.strip()=='Month 5' for x in M) and all(said(L,n) for n in('Hashstone','DoubleStone') for L in(c.split('\n'),j['summary'])) and all(j['milestones'][o]['strong']=={'month':5,'why':'ok','top':j['milestones'][o]['strong']['top']} for o in('H','D')),str(M)); z.context.close()
    z,c,j=at('s323-target-75-stay-25-hold-0'); t=z.evaluate("document.querySelectorAll('#mile tr')[1].children[1].innerText"); ok('A limit that is only approached still says never quite','Never quite' in t and j['milestones']['H']['moved']['why']=='approach' and '75% on new addresses never quite' in c); z.context.close()
    z,c,j=at('s323-act-3-actH-m5-actD-4-xH-6'); lab=lambda k:z.evaluate("k=>document.querySelector(`[data-c=${k}]`).textContent",k); t=[lab('actH'),lab('actD'),lab('xH')]; L=c.split('\n'); ok('Wallet timing labels, on the page and in the exports',"DoubleStone's planned activation4 months later" in t[1] and "Offset from Hashstone's planned activation. Each date is limited to month 0 or later" in t[1] and "Hashstone's planned activation5 months earlier" in t[0] and 'Extra wallet time, Hashstone and DoubleStone6 months more' in t[2] and all(x in L and x in j['readable'] for x in("Hashstone's planned activation: 5 months earlier","DoubleStone's planned activation: 4 months later",'Extra wallet time, Hashstone and DoubleStone: 6 months more')),t[1]); z.context.close()
    t=g.inner_text('#sc'); ok('The two wallet scenarios name DoubleStone',"Hashstone and DoubleStone wallets take 6 months longer" in t and "Hashstone and DoubleStone aren't affected" in t)
    print('Reporting: the version 3.2.4 review')
    NM=['Waystone','Hashstone','Hashstone + strict defaults','DoubleStone','DoubleStone + strict defaults']; KEY=['W','H','HX','D','DX']
    for code,tgt in(('s323-half-1-block-2-vb-180-stay-10-hold-0',90),('s323-target-99-half-1-block-2-stay-1-hold-0',99)):
        z,c,j=at(code); M=z.evaluate("[...document.querySelectorAll('#mile tr')].map(r=>r.children[1].innerText.split('\\n')[0])"); ok(f'Full blocks: every design says never quite, on the page, in the summary and in the JSON file ({tgt}%)',M==['Never quite']*5 and all(any(l.startswith(f'{n}: {tgt}% on new addresses never quite, ') for l in L) for n in NM for L in(c.split('\n'),j['summary'])) and all(j['milestones'][k]['moved']['month'] is None and j['milestones'][k]['moved']['why']=='approach' for k in KEY) and j['milestones']['W']['strong']['why']=='approach',str(M)); z.context.close()
    z,c,j=at('s323-bL-100-bM-100-bS-100-hold-100-temp-0'); M=z.evaluate("[...document.querySelectorAll('#mile tr')].map(r=>r.children[3].innerText.replace(/\\s+/g,' ').trim())"); w=j['milestones']['W']['willing']; ok('Nobody willing to move: N/A and why, with no month in the JSON file',M[0]=='N/A No willing BTC. Nobody would move under this option.' and w['month'] is None and w['why']=='no_willing_btc' and all(x.startswith('Month 48') for x in M[1:]),M[0]); z.context.close()
    z,c,j=at('s323-bL-100-bM-100-bS-100-hold-99p9999999-temp-0'); t=z.evaluate("document.querySelectorAll('#mile tr')[0].children[3].innerText.replace(/\\s+/g,' ').trim()"); ok('A tiny willing amount still gets its month',t=='Month 48 of under 1 BTC ever willing' and j['milestones']['W']['willing']['month']==48,t); z.context.close()
    z,c,j=at('s323-T-52-actD-m2-half-1-hold-5-temp-100-come-1-exp-0-backup-100-expMode-free'); w=z.inner_text('#step'); ok('A DoubleStone change that Hashstone doesn\'t share is shown, on the page, in the summary and in the JSON file',z.is_visible('#step') and 'against plain DoubleStone in a fast break, from equal to tie, under 1 BTC; and against DoubleStone with strict defaults in a fast break, from equal to tie, under 1 BTC.' in w and 'Hashstone' not in w and c.count(w)==1 and j['warnings']==[w] and not any(j['timing'][k]['depends_on_time_step'] for k in j['timing']),w); z.context.close()
    prev=page('file://'+os.path.join(os.path.dirname(PAGE[7:]),'previous-versions','version-3.2.4.html')); z=page(); same=0; rows=0
    for i in range(len(names)):
        got=[]
        for y in(prev,z): y.click('#reset'); done(y); y.click(f'[data-sc="{i}"]'); done(y); got.append((get(y,'csv'),[json.loads(get(y,'json'))[k] for k in('settings','settings_code','timing','milestones','view')]))
        same+=got[0]==got[1]; rows+=got[1][0].count('\n')-1
    ok('The CSV files of all 22 named scenarios are identical to version 3.2.4\'s, and so are the JSON settings, start dates and milestones',same==22 and rows==13310,f'{same} of {len(names)}, {rows} rows'); prev.context.close(); z.context.close()
    for h in('#s3-100-1n-14-5','#s31-T-24'):
        old=page(PAGE+h); ok(f'An older link explains itself: {h}','another version' in old.inner_text('#msg')); old.context.close()
    g.click('#reset'); done(g); g.evaluate("document.getElementById('chk').open=true"); g.wait_for_function("document.querySelectorAll('#checks li').length>0"); r=g.evaluate("[...document.querySelectorAll('#checks li')].map(l=>l.innerText)"); ok('Live checks',len(r)==29 and all(l.startswith('Passed') for l in r),f'{len(r)} checks')
    text=g.evaluate("""async()=>{const R=[],H=document.documentElement,ready=()=>new Promise(r=>{const t=()=>H.dataset.state==='done'?r():setTimeout(t,5);t()}),I=[...document.querySelectorAll('#sets input[data-k],#sizes input[data-k],#cMain input[data-k=T]')],B=[...document.querySelectorAll('[data-m],[data-r],[data-b]')];document.querySelectorAll('details').forEach(d=>{if(d.id!=='chk')d.open=true});let s=9;const u=()=>(s=s*16807%2147483647)/2147483647;
      for(let n=0;n<60;n++){if(n%10===0)document.getElementById('reset').click();for(const e of I)if(u()<.35){e.value=+e.min+u()*(e.max-e.min);e.dispatchEvent(new Event('input',{bubbles:true}))}B[Math.floor(u()*B.length)].click();await ready();const m=document.querySelector('main'),t=m.innerText+m.innerHTML.replace(/<pre[^]*?<\\/pre>/g,'');const k=t.match(/.{0,40}(NaN|undefined|Infinity|\\[object).{0,40}/);if(k)R.push(k[0])}return R}""")
    ok('60 random settings: no broken text',not text,str(text[:2]) if text else '')
    for w in (1366,390,320):
        q=page(w=w); o=q.evaluate('document.documentElement.scrollWidth-innerWidth'); ok(f'No sideways scrolling at {w} px',o<=0); q.context.close()
    ok('No script errors and no network requests',not errs and not net,str((errs+net)[:2]) if errs or net else '')
    print(f'\n{n-len(bad)} of {n} passed, {b.version}'); b.close()
sys.exit(1 if bad else 0)
