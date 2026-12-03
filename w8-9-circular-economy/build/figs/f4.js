const {C,icon,page,T}=require('./lib');const fs=require('fs');
const W=1600,H=940;let b=`<defs><linearGradient id="shine" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.22"/><stop offset="0.5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.10"/></linearGradient></defs><rect width="${W}" height="${H}" rx="28" fill="#fff"/>`;
b+=T(60,70,30,'Wastewater management hierarchy: start at the top',{weight:800,color:C.navy});
b+=T(60,104,17,'The higher steps stop the problem early. Treatment and discharge handle what is left.',{color:C.sub});
const L=[['1','PREVENT pollution at source','Swap solvent degreaser for water-based cleaner','shield-check','#0B5C73'],
['2','REDUCE water use','Fix leaks, low-flow nozzles, counter-flow rinsing','droplet','#0A6B78'],
['3','SEPARATE the streams','Keep light rinse water apart from strong baths','split','#007373'],
['4','TREAT the wastewater','Physical, chemical, biological, membrane steps','filter','#1F8A86'],
['5','REUSE treated water','Cooling tower, floor washing, coolant mixing','repeat','#3C9F8F'],
['6','RECOVER resources','Biogas from palm oil effluent, metals, heat','flame','#B9832A'],
['7','DISCHARGE responsibly','Only what is left, within Standard A or B','waves','#8A94A6']];
const cx=530,y0=150,lh=104,topW=820,botW=300;
L.forEach((l,i)=>{const w1=topW-(topW-botW)*i/7,w2=topW-(topW-botW)*(i+1)/7;const y=y0+i*lh,h=lh-10;
 b+=`<g filter="url(#sh2)"><path d="M${cx-w1/2},${y} L${cx+w1/2},${y} L${cx+w2/2},${y+h} L${cx-w2/2},${y+h} Z" fill="${l[4]}"/></g>`;
 b+=`<path d="M${cx-w1/2},${y} L${cx+w1/2},${y} L${cx+w2/2},${y+h} L${cx-w2/2},${y+h} Z" fill="url(#shine)"/>`;
 b+=icon(l[3],cx-w2/2+26,y+h/2-16,32,'#fff',2.2);
 b+=T(cx+(i>=5?28:18),y+h/2+8,i<5?21:18,l[1],{anchor:'middle',weight:800,color:'#fff'});
 // connector + example
 b+=`<line x1="${cx+w1/2-((w1-w2)/4)+10}" y1="${y+h/2}" x2="1000" y2="${y+h/2}" stroke="${l[4]}" stroke-width="2" stroke-dasharray="4 5"/>`;
 b+=`<circle cx="1004" cy="${y+h/2}" r="18" fill="${l[4]}"/>`+T(1004,y+h/2+6,16,l[0],{anchor:'middle',weight:800,color:'#fff'});
 b+=T(1034,y+h/2+7,19,l[2],{color:C.ink});
});
b+=`<line x1="60" y1="${y0+20}" x2="60" y2="${y0+7*lh-30}" stroke="${C.teal}" stroke-width="8" stroke-linecap="round" marker-end="url(#ahU)"/>`;
b+=`<text x="40" y="${y0+170}" font-size="15" font-weight="800" fill="${C.teal}" transform="rotate(-90 40 ${y0+170})" text-anchor="middle">DO FIRST</text>`;
b+=`<text x="40" y="${y0+560}" font-size="15" font-weight="800" fill="${C.grey}" transform="rotate(-90 40 ${y0+560})" text-anchor="middle">LAST OPTION</text>`;
fs.writeFileSync('f4.html',page(W,H,b));
