const {C,icon,page,T}=require('./lib');const fs=require('fs');
const W=1600,H=640;let b=`<rect width="${W}" height="${H}" rx="28" fill="#fff"/>`;
b+=T(60,64,28,'Circular product design workflow: 8 stages',{weight:800,color:C.navy});
const S=[['Define','the problem','Function, users, safety, waste issues','target'],['Analyse','current product','Materials, energy, failures, end of life','search'],['Choose','circular strategies','Durability, repair, reman, recycling','list-checks'],['Generate','design options','Sketches, CAD, joining options','pencil-ruler'],
['Build & test','prototypes','Function, disassembly, repairability','drill'],['Evaluate','life-cycle impact','Resources, cost, life, emissions','gauge'],['Refine','the design','Use test results and feedback','sliders'],['Plan','recovery','Take-back, repair, reman, recycle','recycle']];
S.forEach((s,i)=>{const r=Math.floor(i/4),c=i%4;const x=60+c*378,y=110+r*250;const w=350,h=210;
 const g=r==0?'url(#gNavy)':'url(#gTeal)',col=r==0?C.navy:C.teal;
 b+=`<g filter="url(#sh)"><rect x="${x}" y="${y}" width="${w-16}" height="${h}" rx="22" fill="url(#gCard)" stroke="${r==0?'#D5DEEC':'#CBE6E3'}" stroke-width="2"/></g>`;
 b+=`<circle cx="${x+48}" cy="${y+52}" r="30" fill="${g}"/>`+T(x+48,y+61,24,String(i+1),{anchor:'middle',weight:800,color:'#fff'});
 b+=icon(s[3],x+w-74,y+26,40,col,2);
 b+=T(x+28,y+122,22,s[0],{weight:800,color:col})+T(x+28,y+148,17,s[1],{weight:600,color:C.ink})+T(x+28,y+182,15,s[2],{color:C.sub});
 if(c<3)b+=`<path d="M${x+w-10},${y+h/2} L${x+w+16},${y+h/2}" stroke="${col}" stroke-width="5" marker-end="url(#ahU)"/>`;
});
// connector from 4 to 5
b+=`<path d="M${60+3*378+167},${110+214} C${60+3*378+167},${330+20} ${60+167},${330} ${60+167},${360-4}" fill="none" stroke="${C.teal}" stroke-width="5" stroke-dasharray="10 7" marker-end="url(#ahU)"/>`;
b+=T(W-60,H-18,15,'A product is not circular just because it contains recycled material. Check its whole life.',{anchor:'end',weight:700,color:C.navy,italic:true});
fs.writeFileSync('f6.html',page(W,H,b));
