// Render vn-overlay.html (1440x2080) to the Vietnam-edition poster PNG and report text boxes.
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:2080}});
await p.goto('file://'+path.resolve(__dirname,'vn-overlay.html'),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
console.log(JSON.stringify(await p.evaluate(()=>[...document.querySelectorAll('.a')].map(e=>{const r=e.getBoundingClientRect();return [e.className,Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)]}))));
await p.screenshot({path:path.resolve(__dirname,process.argv[2]||'IConGETech2027-poster.png')});await b.close()})();
