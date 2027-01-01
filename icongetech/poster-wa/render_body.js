// Render '+(process.argv[3]||'vn-poster2.html')+' (1440x2080): the original hero with the redrawn bright body.
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:2080}});
await p.goto('file://'+path.resolve(__dirname,''+(process.argv[3]||'vn-poster2.html')+''),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
console.log((await p.evaluate(()=>report())).join('\n'));
await p.screenshot({path:path.resolve(__dirname,process.argv[2]||'IConGETech2027-poster-v2.png')});await b.close()})();
