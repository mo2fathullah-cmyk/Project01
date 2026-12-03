const {chromium}=require('/opt/node22/lib/node_modules/playwright');
const fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2,viewport:{width:1800,height:1400}});
for(const f of process.argv.slice(2)){await p.goto('file://'+path.resolve(f));await p.waitForTimeout(300);
const el=await p.$('#fig');await el.screenshot({path:f.replace(/\.html$/,'.png'),omitBackground:false});console.log('ok',f);}
await b.close();})();
