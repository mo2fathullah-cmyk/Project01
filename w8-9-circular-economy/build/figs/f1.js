const {C,icon,page,T}=require('./lib');const fs=require('fs');
let b=`<rect x="0" y="0" width="1600" height="760" rx="28" fill="#FFFFFF"/>`;
// LEFT panel
b+=`<rect x="24" y="24" width="700" height="712" rx="24" fill="#FBF3F1"/>`;
b+=`<rect x="56" y="52" width="170" height="40" rx="20" fill="url(#gRed)"/>`+T(141,79,20,'LINEAR',{anchor:'middle',weight:800,color:'#fff',ls:2});
b+=T(56,140,30,'Take → Make → Use → Throw away',{weight:700,color:C.navy});
const L=[['pickaxe','TAKE','Mine new raw materials'],['factory','MAKE','Turn them into products'],['user','USE','Use for a short time'],['trash-2','THROW AWAY','Landfill or burning']];
L.forEach((d,i)=>{const x=56+i*166,y=220;
 b+=`<g filter="url(#sh)"><rect x="${x}" y="${y}" width="140" height="190" rx="22" fill="url(#gCard)" stroke="#EBC9C2" stroke-width="2"/></g>`;
 b+=`<circle cx="${x+70}" cy="${y+62}" r="40" fill="${i==3?'url(#gRed)':'url(#gGrey)'}"/>`+icon(d[0],x+50,y+42,40,'#fff',2);
 b+=T(x+70,y+132,i==3?17:19,d[1],{anchor:'middle',weight:800,color:i==3?C.red:C.navy});
 b+=T(x+70,y+160,15,d[2].length>16?[d[2].split(' ').slice(0,2).join(' '),d[2].split(' ').slice(2).join(' ')]:d[2],{anchor:'middle',color:C.sub,lh:19});
 if(i<3)b+=`<path d="M${x+143},${y+95} L${x+163},${y+95}" stroke="${C.red}" stroke-width="5" marker-end="url(#ah)"/>`;});
// value bar declining
b+=T(56,480,18,'Value of the material',{weight:700,color:C.navy});
b+=`<path d="M56,500 L690,500 L690,518 L56,560 Z" fill="url(#gRed)" opacity="0.85"/>`;
b+=`<path d="M56,500 L700,500" stroke="none"/>`;
b+=T(56,600,17,['Most of the value is lost at the end of one short life.','Only 6.9% of materials used by the world economy','come back as secondary materials (CGR 2025).'],{color:C.ink,lh:24});
b+=`<g filter="url(#sh2)"><rect x="490" y="640" width="200" height="64" rx="14" fill="#fff" stroke="${C.red}" stroke-width="2"/></g>`;
b+=T(590,668,28,'6.9%',{anchor:'middle',weight:800,color:C.red})+T(590,692,13,'circularity of world economy',{anchor:'middle',color:C.sub});
// RIGHT panel
b+=`<rect x="776" y="24" width="800" height="712" rx="24" fill="${C.pale}"/>`;
b+=`<rect x="808" y="52" width="190" height="40" rx="20" fill="url(#gTeal)"/>`+T(903,79,20,'CIRCULAR',{anchor:'middle',weight:800,color:'#fff',ls:2});
b+=T(808,140,30,'Keep products and materials in use',{weight:700,color:C.navy});
const cx=1196,cy=442,R=190;
b+=`<circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="url(#gMint)" stroke-width="26" opacity="0.9"/>`;
// arrows on ring
for(let k=0;k<6;k++){const a=(k*60+30-90)*Math.PI/180;const x=cx+R*Math.cos(a),y=cy+R*Math.sin(a);const deg=k*60+30;
 b+=`<g transform="translate(${x},${y}) rotate(${deg})"><path d="M-12,-16 L14,0 L-12,16 L-4,0 Z" fill="${C.teal}"/></g>`;}
const N=[['pencil-ruler','DESIGN','for long life'],['factory','MAKE','with less waste'],['user','USE','& look after it'],['wrench','REPAIR & REUSE','extend life'],['settings','REMANUFACTURE','like-new parts'],['recycle','RECYCLE','materials back']];
N.forEach((d,k)=>{const a=(k*60-90)*Math.PI/180;const x=cx+R*Math.cos(a),y=cy+R*Math.sin(a);
 b+=`<g filter="url(#sh)"><circle cx="${x}" cy="${y}" r="52" fill="url(#gNavy)" stroke="#fff" stroke-width="4"/></g>`+icon(d[0],x-21,y-21,42,'#fff',2);
 const vert=Math.abs(Math.cos(a))<0.3;
 if(vert){const ty=Math.sin(a)<0?y-68:y+84;b+=`<text x="${x}" y="${ty}" text-anchor="middle" font-size="18"><tspan font-weight="800" fill="${C.navy}">${d[1]}</tspan><tspan fill="${C.sub}" font-size="15"> ${d[2]}</tspan></text>`;}
 else{const right=Math.cos(a)>0;const tx=right?x+66:x-66;const anc=right?'start':'end';const ty=y-4;
 b+=T(tx,ty,17,d[1],{anchor:anc,weight:800,color:C.navy})+T(tx,ty+22,16,d[2],{anchor:anc,color:C.sub});}});
b+=`<circle cx="${cx}" cy="${cy}" r="112" fill="#fff" filter="url(#sh2)"/>`;
b+=T(cx,cy-14,19,'Value stays',{anchor:'middle',weight:800,color:C.teal})+T(cx,cy+12,19,'in the loop',{anchor:'middle',weight:800,color:C.teal})+T(cx,cy+42,14,'inner loops keep most value',{anchor:'middle',color:C.sub});
// inputs/outputs
b+=`<path d="M830,250 C890,250 930,260 990,300" fill="none" stroke="${C.grey}" stroke-width="4" stroke-dasharray="8 6" marker-end="url(#ah)"/>`+T(822,236,16,'small input of new material',{color:C.sub});
b+=`<path d="M1380,600 C1420,630 1470,640 1540,640" fill="none" stroke="${C.grey}" stroke-width="4" stroke-dasharray="8 6" marker-end="url(#ah)"/>`+T(1560,668,16,'small residual waste',{anchor:'end',color:C.sub});
fs.writeFileSync('f1.html',page(1600,760,b));
