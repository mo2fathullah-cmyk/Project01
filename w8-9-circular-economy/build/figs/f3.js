const {C,icon,page,T}=require('./lib');const fs=require('fs');
const W=1600,H=700;let b=`<rect width="${W}" height="${H}" rx="28" fill="#fff"/>`;
const P=[{t:'NARROW',s:'Use less',d:['Less material and energy','for each product made'],e:'Lighter part, less scrap, efficient motor',g:'url(#gNavy)',c:C.navy,bg:'#E6ECF5',ic:'gauge',link:'Same idea as Week 6–7 efficiency'},
{t:'SLOW',s:'Use longer',d:['Keep the product working','for many more years'],e:'Durable design, repair, refurbish',g:'url(#gTeal)',c:C.teal,bg:'#E4F3F2',ic:'timer',link:'Fewer new products needed'},
{t:'CLOSE',s:'Loop back',d:['Bring materials back','after use to make new products'],e:'Take-back, remanufacture, recycle',g:'url(#gGold)',c:'#B9832A',bg:'#FBF3E2',ic:'recycle',link:'Less new raw material mined'}];
P.forEach((p,i)=>{const x=40+i*515,y=40,w=490,h=620;
 b+=`<g filter="url(#sh)"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="26" fill="${p.bg}"/></g>`;
 b+=`<circle cx="${x+70}" cy="${y+74}" r="40" fill="${p.g}"/>`+icon(p.ic,x+50,y+54,40,'#fff',2.2);
 b+=T(x+128,y+66,30,p.t,{weight:800,color:p.c,ls:2})+T(x+128,y+98,20,p.s,{weight:600,color:C.ink});
 b+=T(x+40,y+160,18,p.d,{color:C.ink,lh:26});
 // mini diagram area
 const dx=x+30,dy=y+230,dw=w-60,dh=230;b+=`<rect x="${dx}" y="${dy}" width="${dw}" height="${dh}" rx="18" fill="#fff"/>`;
 const node=(cx,cy,lab,ic)=>`<g filter="url(#sh2)"><circle cx="${cx}" cy="${cy}" r="34" fill="${p.g}"/></g>`+icon(ic,cx-16,cy-16,32,'#fff',2)+T(cx,cy+56,15,lab,{anchor:'middle',weight:700,color:p.c});
 if(i==0){ // before/after arrow thickness
  b+=T(dx+24,dy+40,15,'Before',{weight:700,color:C.sub})+`<path d="M${dx+90},${dy+20} L${dx+270},${dy+20} L${dx+270},${dy+6} L${dx+310},${dy+35} L${dx+270},${dy+64} L${dx+270},${dy+50} L${dx+90},${dy+50} Z" fill="${C.grey}"/>`;
  b+=T(dx+24,dy+110,15,'After',{weight:700,color:p.c})+`<path d="M${dx+90},${dy+99} L${dx+280},${dy+99} L${dx+280},${dy+88} L${dx+310},${dy+105} L${dx+280},${dy+122} L${dx+280},${dy+111} L${dx+90},${dy+111} Z" fill="${C.navy}"/>`;
  b+=icon('box',dx+340,dy+40,56,p.c,2)+T(dx+368,dy+125,15,'same product',{anchor:'middle',weight:700,color:p.c});
  b+=T(dx+24,dy+175,15,['Material and energy in','(thinner arrow = less used)'],{color:C.sub,lh:20});
 } else if(i==1){
  const cx=dx+dw/2,cy=dy+105;b+=`<ellipse cx="${cx}" cy="${cy}" rx="150" ry="62" fill="none" stroke="${C.mint}" stroke-width="14"/>`;
  b+=`<path d="M${cx+12},${cy-76} L${cx-16},${cy-62} L${cx+12},${cy-48} Z" fill="${C.teal}"/>`;
  b+=`<path d="M${cx-12},${cy+48} L${cx+16},${cy+62} L${cx-12},${cy+76} Z" fill="${C.teal}"/>`;
  b+=node(cx-150,cy,'USE','user')+node(cx+150,cy,'REPAIR','wrench');
  b+=T(cx,cy+8,15,'many cycles',{anchor:'middle',weight:700,color:C.sub});
 } else {
  const pts=[[dx+80,dy+70,'MAKE','factory'],[dx+dw-80,dy+70,'USE','user'],[dx+dw/2,dy+165,'COLLECT','truck']];
  b+=`<path d="M${pts[0][0]+40},${pts[0][1]} L${pts[1][0]-44},${pts[1][1]}" stroke="${C.gold}" stroke-width="8" marker-end="url(#ahU)"/>`;
  b+=`<path d="M${pts[1][0]-20},${pts[1][1]+36} L${pts[2][0]+46},${pts[2][1]-10}" stroke="${C.gold}" stroke-width="8" marker-end="url(#ahU)"/>`;
  b+=`<path d="M${pts[2][0]-46},${pts[2][1]-10} L${pts[0][0]+20},${pts[0][1]+38}" stroke="${C.gold}" stroke-width="8" marker-end="url(#ahU)"/>`;
  pts.forEach(q=>{b+=`<g filter="url(#sh2)"><circle cx="${q[0]}" cy="${q[1]}" r="30" fill="${p.g}"/></g>`+icon(q[3],q[0]-14,q[1]-14,28,'#fff',2);});
  b+=T(pts[0][0],pts[0][1]-42,15,'MAKE',{anchor:'middle',weight:700,color:p.c})+T(pts[1][0],pts[1][1]-42,15,'USE',{anchor:'middle',weight:700,color:p.c})+T(pts[2][0]+44,pts[2][1]+44,15,'COLLECT',{anchor:'start',weight:700,color:p.c});
 }
 b+=T(x+40,y+500,15,'EXAMPLE',{weight:800,color:p.c,ls:1.5})+T(x+40,y+526,17,p.e,{color:C.ink});
 b+=`<rect x="${x+30}" y="${y+552}" width="${w-60}" height="44" rx="22" fill="${p.g}"/>`+T(x+w/2,y+580,16,p.link,{anchor:'middle',weight:700,color:'#fff'});
});
fs.writeFileSync('f3.html',page(W,H,b));
