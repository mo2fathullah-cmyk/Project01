const {C,icon,page,T}=require('./lib');const fs=require('fs');
const rows=[
['R0','Refuse','Make the product or part unnecessary','No plastic sleeve on every spare part','ban',0,0],
['R1','Rethink','Use the product more intensively','Rent machines as a service (PSS)','lightbulb',0,1],
['R2','Reduce','Use less material and energy per product','Lighter bracket, less scrap','gauge',0,1],
['R3','Reuse','Another user uses it again, as it is','Returnable steel pallets and crates','repeat',1,1],
['R4','Repair','Fix it so it works as before','Replace worn motor brushes in a drill','wrench',1,0],
['R5','Refurbish','Restore and update an old product','Refurbished laptops and machine tools','sparkles',1,0],
['R6','Remanufacture','Rebuild used parts into a "like-new" product','Remanufactured engines and alternators','settings',1,1],
['R7','Repurpose','Use it for a different job','Old EV battery reused for solar storage','shuffle',1,0],
['R8','Recycle','Turn it back into raw material','Aluminium offcuts remelted into billets','recycle',2,1],
['R9','Recover','Burn it to recover energy','Rice husk burnt as kiln fuel (Perlis)','flame',2,1]];
const G=[['url(#gNavy)','#14284B','#E6ECF5'],['url(#gTeal)','#007373','#E4F3F2'],['url(#gGold)','#B9832A','#FBF3E2']];
const W=1600,H=1110;let b=`<rect width="${W}" height="${H}" rx="28" fill="#fff"/>`;
b+=T(60,70,30,'The 9R ladder: higher rungs keep more value',{weight:800,color:C.navy});
b+=T(60,104,17,'Adapted from Potting et al. (2017). Tag "6R" = the six Rs used in your course notes.',{color:C.sub});
const y0=140,rh=88,x0=330;
// group brackets
const groups=[[0,2,'Smarter use','and making'],[3,7,'Make product','and parts last longer'],[8,9,'Get value back','from materials']];
groups.forEach((g,i)=>{const ya=y0+g[0]*rh+6,yb=y0+(g[1]+1)*rh-12;
 b+=`<g filter="url(#sh2)"><rect x="60" y="${ya}" width="230" height="${yb-ya}" rx="18" fill="${G[i][0]}"/></g>`;
 const ym=(ya+yb)/2;b+=T(175,ym-6,20,g[2],{anchor:'middle',weight:800,color:'#fff'})+T(175,ym+20,15,g[3],{anchor:'middle',color:'#fff'});
 b+=T(175,ym+48,13,`${rows[g[0]][0]}–${rows[g[1]][0]}`,{anchor:'middle',weight:700,color:'#fff',ls:1});});
rows.forEach((r,i)=>{const y=y0+i*rh,g=G[r[5]];const x=x0+i*10;const w=1150-i*10;
 // 3D block: side
 b+=`<g filter="url(#sh2)"><path d="M${x},${y+8} h${w} a14,14 0 0 1 14,14 v${rh-30} a14,14 0 0 1 -14,14 h-${w} a14,14 0 0 1 -14,-14 v-${rh-30} a14,14 0 0 1 14,-14 z" fill="${g[2]}"/></g>`;
 b+=`<rect x="${x-14}" y="${y+8}" width="120" height="${rh-16}" rx="14" fill="${g[0]}"/>`;
 b+=`<rect x="${x-14}" y="${y+rh-16}" width="120" height="8" rx="4" fill="#000" opacity="0.12"/>`;
 b+=T(x+18,y+rh/2+10,28,r[0],{weight:800,color:'#fff'});
 b+=icon(r[4]==='sparkles'?'sparkles':r[4],x+64,y+rh/2-15,30,'#fff',2.2);
 b+=T(x+128,y+38,21,r[1],{weight:800,color:g[1]})+T(x+128,y+64,16,r[2],{color:C.ink});
 b+=icon('factory',x+640,y+rh/2-12,22,g[1],2)+T(x+672,y+rh/2+6,16,r[3],{color:C.sub,italic:true});
 if(r[6])b+=`<rect x="${x+w-64}" y="${y+18}" width="52" height="24" rx="12" fill="#fff" stroke="${g[1]}" stroke-width="2"/>`+T(x+w-38,y+35,13,'6R',{anchor:'middle',weight:800,color:g[1]});
});
// right arrow
const ax=1566;b+=`<line x1="${ax}" y1="${y0+10*rh-10}" x2="${ax}" y2="${y0+14}" stroke="#0E9A94" stroke-width="10" stroke-linecap="round"/>`;
b+=`<path d="M${ax-18},${y0+30} L${ax},${y0} L${ax+18},${y0+30} Z" fill="${C.teal}"/>`;
b+=`<text x="${ax-28}" y="${y0+300}" font-size="16" font-weight="800" fill="${C.teal}" transform="rotate(-90 ${ax-28} ${y0+300})" text-anchor="middle">MORE CIRCULAR</text>`;
b+=`<text x="${ax-28}" y="${y0+760}" font-size="16" font-weight="800" fill="${C.grey}" transform="rotate(-90 ${ax-28} ${y0+760})" text-anchor="middle">LESS CIRCULAR</text>`;
b+=T(60,H-28,16,'Rule of thumb: try the highest rung that is safe, practical and affordable. Recycling and energy recovery are the last options, not the first.',{color:C.navy,weight:600});
fs.writeFileSync('f2.html',page(W,H,b));
