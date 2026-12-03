const {C,icon,page,T}=require('./lib');const fs=require('fs');
const W=1600,H=760;let b=`<rect width="${W}" height="${H}" rx="28" fill="#fff"/>`;
b+=T(60,70,30,'Fit-for-purpose reuse: clean the water only as much as the job needs',{weight:800,color:C.navy});
b+=T(60,104,17,'Each extra treatment step gives cleaner water, but costs more energy, chemicals and money.',{color:C.sub});
const S=[['Factory','wastewater','factory','#7A6A50'],['1 Physical','screens, oil separator','filter','#7D7E62'],['2 Chemical','pH, coagulation','flask-conical','#6E8F80'],['3 Biological','bacteria eat organics','sprout','#4FA08F'],['4 Ultrafiltration','UF membrane','layers','#3A9FC0'],['5 Reverse osmosis','RO membrane','droplets','#2D8BD8']];
const y=210,bw=216,gap=40,x0=60;
// pipe
b+=`<rect x="${x0+60}" y="${y+58}" width="${(bw+gap)*5}" height="22" rx="11" fill="url(#gWater)"/>`;
S.forEach((s,i)=>{const x=x0+i*(bw+gap);
 b+=`<g filter="url(#sh)"><rect x="${x}" y="${y}" width="${bw}" height="140" rx="22" fill="#fff" stroke="${s[3]}" stroke-width="3"/></g>`;
 
 b+=`<circle cx="${x+42}" cy="${y+62}" r="26" fill="${s[3]}"/>`+icon(s[2],x+28,y+48,28,'#fff',2);
 b+=T(x+78,y+58,16,s[0].split(' ')[0]==='Factory'?'Factory':s[0].split(' ')[0],{weight:800,color:s[3]});
 b+=T(x+78,y+80,15,s[0].split(' ').slice(1).join(' ')||'',{weight:800,color:C.navy});
 b+=T(x+20,y+120,16,s[1],{color:C.sub});
 if(i<5)b+=`<path d="M${x+bw+6},${y+70} L${x+bw+gap-8},${y+70}" stroke="${S[i+1][3]}" stroke-width="5" marker-end="url(#ahU)"/>`;});
// uses
const U=[[3,'Floor washing,','toilet flushing, landscape','brush-cleaning','Lower quality is fine'],[4,'Cooling tower,','coolant make-up','fan','Medium quality'],[5,'Boiler feed,','final product rinse','flame-kindling','High purity needed']];
U.forEach(u=>{const sx=x0+u[0]*(bw+gap)+bw/2;const cy=y+260;
 b+=`<path d="M${sx},${y+146} L${sx},${cy-14}" stroke="${S[u[0]][3]}" stroke-width="5" stroke-dasharray="10 7" marker-end="url(#ahU)"/>`;
 b+=`<g filter="url(#sh)"><rect x="${sx-112}" y="${cy}" width="224" height="150" rx="20" fill="${C.pale}"/></g>`;
 b+=icon(u[3],sx-16,cy+16,32,S[u[0]][3],2.2);
 b+=T(sx,cy+78,16,u[1],{anchor:'middle',weight:800,color:C.navy})+T(sx,cy+100,16,u[2],{anchor:'middle',color:C.ink});
 b+=T(sx,cy+130,16,u[4],{anchor:'middle',weight:700,color:S[u[0]][3]});});
// residuals
b+=`<path d="M${x0+2*(bw+gap)+bw/2},${y+146} L${x0+2*(bw+gap)+bw/2},${y+214}" stroke="${C.grey}" stroke-width="4" marker-end="url(#ahU)"/>`+T(x0+2*(bw+gap)+bw/2,y+240,16,'sludge to manage',{anchor:'middle',weight:700,color:C.grey});
b+=`<path d="M${x0+5*(bw+gap)+bw/2},${y-6} L${x0+5*(bw+gap)+bw/2},${y-44}" stroke="${C.grey}" stroke-width="4" marker-end="url(#ahU)"/>`+T(x0+5*(bw+gap)+bw/2-20,y-54,16,'salty brine to manage',{anchor:'end',weight:700,color:C.grey});
b+=`<g filter="url(#sh2)"><rect x="60" y="${y+250}" width="560" height="150" rx="20" fill="#FBF3E2"/></g>`+icon('lightbulb',84,y+272,30,'#B9832A',2.2)+T(128,y+294,17,'Tip for engineers',{weight:800,color:'#B9832A'})+T(84,y+330,18,['Not every stream needs every step. A light','rinse stream may skip the biological stage','and go straight to filtration, saving energy.'],{color:C.ink,lh:25});
// energy bar
const by=H-66;b+=`<defs><linearGradient id="gE" x1="0" x2="1"><stop offset="0" stop-color="#F6D27A"/><stop offset="1" stop-color="#C0504D"/></linearGradient></defs>`;
b+=`<path d="M${x0},${by} L${W-110},${by} L${W-110},${by-14} L${W-60},${by+12} L${W-110},${by+38} L${W-110},${by+24} L${x0},${by+24} Z" fill="url(#gE)"/>`;
b+=T(x0+16,by+19,17,'More treatment = more energy, chemicals and cost (the water–energy link from Week 6)',{weight:800,color:C.navy});
fs.writeFileSync('f5.html',page(W,H,b));
