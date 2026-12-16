// Shared episode frame: GSAP timeline helpers, captions, countdown, voice time-warp.
const $=s=>document.querySelector(s), $$=s=>document.querySelectorAll(s);
const clamp=v=>Math.max(0,Math.min(1,v));
const tl=gsap.timeline({paused:true,defaults:{ease:'power3.out',duration:.6}});
function hd(id,a,b){tl.fromTo(id,{opacity:0,y:30},{opacity:1,y:0,immediateRender:false},a);
  if(b!==undefined) tl.to(id,{opacity:0,y:-24,duration:.4,ease:'power2.in'},b);}
function pop(id,a,b){tl.fromTo(id,{opacity:0,scale:.8},{opacity:1,scale:1,ease:'back.out(2)',immediateRender:false},a);
  if(b!==undefined) tl.to(id,{opacity:0,duration:.35},b);}
function up(id,a,b){tl.fromTo(id,{opacity:0,y:50},{opacity:1,y:0,immediateRender:false},a);
  if(b!==undefined) tl.to(id,{opacity:0,y:-20,duration:.4,ease:'power2.in'},b);}
function drawCaps(t){const c=CAPS.find(c=>t>=c[0]&&t<c[1]);const el=$('#cap');
  if(!c){el.innerHTML='';return;}
  if(el.dataset.k!==String(c[0])){el.innerHTML='<div>'+c[2]+'</div>';el.dataset.k=c[0];}
  el.style.opacity=clamp((t-c[0])/.15)*clamp((c[1]-t)/.15);el.style.transform=`translateY(${(1-clamp((t-c[0])/.2))*14}px)`;}
function drawRing(t,t0){const k=clamp((t-t0)/5);$('#arc').setAttribute('stroke-dashoffset',String(804.25*k));
  $('#cd').textContent=t<t0?'5':String(Math.max(1,5-Math.floor(t-t0)));}
function startFrame(DUR,build,draw){
  const W=window.WARP||[[0,0],[DUR,DUR]], OUT=window.NEW_DUR||DUR;
  const unwarp=tn=>{for(let i=1;i<W.length;i++){const [o0,n0]=W[i-1],[o1,n1]=W[i];
    if(tn<=n1){return n1===n0?o0:o0+(tn-n0)*(o1-o0)/(n1-n0);}}return W[W.length-1][0];};
  window.seek=tn=>{const t=unwarp(tn);tl.seek(t,false);draw(t);drawCaps(t);};
  window.ready=document.fonts.ready.then(()=>{build();tl.set({},{},DUR);seek(0);return OUT;});
}
// label pills that follow 3D points: lab(el, ctx, [x,y,z], dx, dy)
function lab(el,ctx,p,dx=0,dy=0){const q=ctx.project(p);const o=ctx.el;el.style.left=(o.offsetLeft+q.x+dx)+'px';el.style.top=(o.offsetTop+q.y+dy)+'px';}
