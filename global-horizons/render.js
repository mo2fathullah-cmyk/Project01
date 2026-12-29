const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:3});
await p.goto('file://'+__dirname+'/poster.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.pdf({path:__dirname+'/Global-Horizons-2027-MAKUMA-MAPENA-MAPUM.pdf',format:'A4',printBackground:true,preferCSSPageSize:true});
await p.emulateMedia({media:'print'});await p.addStyleTag({content:'html,body{background:#fff}.page{margin:0}'});
const ps=await p.$$('.page');for(let i=0;i<ps.length;i++)await ps[i].screenshot({path:`${__dirname}/page${i+1}.png`});
// measure label widths
console.log(await p.evaluate(()=>[...document.querySelectorAll('.lbl,.h2l,.pn')].map(e=>{const r=e.getBoundingClientRect();return e.className+' '+(r.left*.75).toFixed(1)+'-'+(r.right*.75).toFixed(1)+' y'+(r.top*.75).toFixed(1)+'-'+(r.bottom*.75).toFixed(1)})));
console.log('visit',await p.evaluate(()=>{const r=document.querySelector('.visit').getBoundingClientRect();return [r.left*.75,r.right*.75,r.top*.75,r.bottom*.75].map(v=>v.toFixed(1))}));console.log('p3',await p.evaluate(()=>{const g=document.querySelector('.p3');const b=g.querySelector('.body');return {page:g.scrollHeight-g.clientHeight,body:b.scrollHeight-b.clientHeight,top:g.querySelector('.top').offsetHeight,foot:g.querySelector('.foot').offsetHeight,wrap:[...g.querySelectorAll('table.cmp td:first-child')].map(t=>t.offsetHeight)}}));
await b.close()})();
