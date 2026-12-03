const fs=require('fs'),path=require('path');
const IC=path.join(__dirname,'node_modules/lucide-static/icons');
const C={navy:'#14284B',navy2:'#22406F',teal:'#007373',teal2:'#0E9A94',mint:'#64DCD2',pale:'#EAF4F4',bg:'#F4F7FA',gold:'#D9A441',gold2:'#F2C75C',red:'#C0504D',red2:'#E07A5F',grey:'#8A94A6',grey2:'#C9D1DC',ink:'#232323',sub:'#5F5F5F',white:'#FFFFFF'};
function icon(name,x,y,s,color,sw=2){
  const raw=fs.readFileSync(path.join(IC,name+'.svg'),'utf8');
  const inner=raw.replace(/^[\s\S]*?<svg[^>]*>/,'').replace(/<\/svg>\s*$/,'');
  const k=s/24;
  return `<g transform="translate(${x},${y}) scale(${k})" fill="none" stroke="${color}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round">${inner}</g>`;
}
const defs=`<defs>
<filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#14284B" flood-opacity="0.18"/></filter>
<filter id="sh2" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#14284B" flood-opacity="0.22"/></filter>
<linearGradient id="gNavy" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2B4C82"/><stop offset="1" stop-color="#14284B"/></linearGradient>
<linearGradient id="gTeal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#12A39C"/><stop offset="1" stop-color="#007373"/></linearGradient>
<linearGradient id="gMint" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8EEBE2"/><stop offset="1" stop-color="#4CC7BC"/></linearGradient>
<linearGradient id="gGold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F6D27A"/><stop offset="1" stop-color="#D9A441"/></linearGradient>
<linearGradient id="gRed" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E58B74"/><stop offset="1" stop-color="#C0504D"/></linearGradient>
<linearGradient id="gGrey" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B7C0CD"/><stop offset="1" stop-color="#8A94A6"/></linearGradient>
<linearGradient id="gCard" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#F3F7FA"/></linearGradient>
<linearGradient id="gWater" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8C7A5B"/><stop offset="0.35" stop-color="#7FA9A8"/><stop offset="1" stop-color="#3FB6E8"/></linearGradient>
<marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker>
<marker id="ahU" viewBox="0 0 10 10" refX="7" refY="5" markerUnits="userSpaceOnUse" markerWidth="26" markerHeight="26" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker>
</defs>`;
function page(w,h,body){return `<!doctype html><html><head><meta charset="utf-8"><style>
body{margin:0;background:transparent;font-family:Inter,'DejaVu Sans',sans-serif}
svg text{font-family:Inter,'DejaVu Sans',sans-serif}
</style></head><body><svg id="fig" xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${defs}${body}</svg></body></html>`}
function T(x,y,s,txt,o={}){const a=o.anchor||'start',w=o.weight||400,c=o.color||C.ink,st=o.style||'';
 const lines=Array.isArray(txt)?txt:[txt];const lh=o.lh||s*1.25;
 return `<text x="${x}" y="${y}" font-size="${s}" font-weight="${w}" fill="${c}" text-anchor="${a}" ${o.italic?'font-style="italic"':''} ${o.ls?`letter-spacing="${o.ls}"`:''} style="${st}">${lines.map((l,i)=>`<tspan x="${x}" dy="${i?lh:0}">${l}</tspan>`).join('')}</text>`}
module.exports={C,icon,page,T};
