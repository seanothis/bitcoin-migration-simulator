// Loads the page's own model, saved-state and checks code as one module, so the tests run exactly what the page runs.
const fs=require('fs'),path=require('path'),vm=require('vm'),root=path.join(__dirname,'..'),FILES=['model.js','state.js','checks.js'];
const src=FILES.map(f=>fs.readFileSync(path.join(root,f),'utf8')).join('\n'),mod={exports:{}};vm.runInThisContext('(function(module){'+src+'\n})')(mod);module.exports=mod.exports;module.exports.FILES=FILES;
