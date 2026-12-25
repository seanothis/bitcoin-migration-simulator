
// ---------- added by app/build.py, inside the reviewed interface code's own scope. See gates.json for the build-time adaptations above. ----------
// There is one settings state: the reviewed code's S. The comparison page reads it fresh and writes it here.
// Simple changes update the shared settings immediately. The full analysis waits until it is visible.
// While Advanced and Method are hidden, draw() and slow() only mark them stale (see gates.json). Function declarations,
// so they exist when the reviewed code's own start-up draw runs, above this point.
function unseen(){return[...document.querySelectorAll('[data-view=analysis],[data-view=method]')].every(e=>!e.getClientRects().length)}
function skipped(){clearTimeout(late);late=0;document.documentElement.dataset.advanced='stale';keep();busy(false)}
const stale=()=>document.documentElement.dataset.advanced==='stale';
{const reviewed=draw;let wait=0;
draw=()=>{clearTimeout(wait);wait=0;reviewed();window.SIMHOOK?.();};
const flush=()=>{if(wait)draw();};
// Called when Advanced or Method opens: redraw from the latest settings.
const rebuild=()=>{if(wait||stale())draw();};
// The copied summary and JSON read answer()'s results, so refresh just those if the analysis is out of date.
const current=()=>{flush();if(stale())answer();};
const share=()=>code();
window.SIMUI={settings:()=>({...S}),flush,rebuild,share,snapshot:()=>({S:{...S},riv,brk}),restore:x=>{S={...x.S};riv=x.riv;brk=x.brk;keep();clearTimeout(wait);wait=0;reviewed();window.SIMHOOK?.();},set:n=>{S={...n};busy(true);keep();clearTimeout(wait);wait=setTimeout(draw,250)}};
// The copied summary adds five-option results. JSON adds two fields only if
// a five-option or non-strict comparison warning applies. CSV is unchanged.
const swap=(id,fn)=>{const old=$(id),next=old.cloneNode(true);old.replaceWith(next);next.addEventListener('click',fn)};
// The same link as the Share panel's. It is never read from the address bar, which can hold a file path or a private address.
swap('link',async()=>{flush();location.hash=share();const home=window.SIMHOME,url=home.link();try{await navigator.clipboard.writeText(url);note(url[0]==='#'?'Settings code copied.':'Link copied.')}catch(e){if(url===location.href)note('Saved in the address bar.');else home.showShare()}});
swap('copy',async()=>{current();const extra=window.SIMHOME?.copyWarnings()||[];try{await navigator.clipboard.writeText([...lines(),...extra.map(t=>'Warning: '+t),'',...setts(),'Settings code: '+code(),...(window.SIMHOME?.summary()||[])].join('\n'));note('Copied.')}catch(e){note('Your browser blocked copying.')}});
swap('json',()=>{current();let text=json();const extra=window.SIMHOME?.warnings()||[];if(extra.length){const o=JSON.parse(text);o.interface_version=window.SIMHOME.version;o.five_option_time_step=extra;text=JSON.stringify(o,null,1)}save('migration-simulator-v3.2.5-settings.json',text,'application/json')});
}
