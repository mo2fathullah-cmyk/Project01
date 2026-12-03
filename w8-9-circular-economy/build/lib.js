const D=require('/opt/node22/lib/node_modules/docx');const fs=require('fs');const path=require('path');
const {Paragraph,TextRun,Table,TableRow,TableCell,WidthType,ShadingType,BorderStyle,AlignmentType,ImageRun,HeadingLevel,VerticalAlign,TableLayoutType}=D;
const C={navy:'14284B',teal:'007373',pale:'EAF4F4',bg:'F4F7FA',gold:'D9A441',cream:'FDF8EE',red:'C0504D',redbg:'FBEDEA',ink:'232323',sub:'5F5F5F',blue:'E6ECF5',white:'FFFFFF',line:'C9D1DC'};
const CW=9461; // content width twips
const FONT='Calibri';
// inline markup: **bold**, *italic*
function runs(text,o={}){const out=[];const re=/(\*\*[^*]+\*\*|\*[^*]+\*|_\{[^}]+\}|\^\{[^}]+\})/g;let last=0,m;
 const base={font:FONT,size:o.size||21,color:o.color||C.ink,bold:o.bold,italics:o.italics};
 while((m=re.exec(text))){if(m.index>last)out.push(new TextRun({...base,text:text.slice(last,m.index)}));const t=m[0];
  if(t.startsWith('**'))out.push(new TextRun({...base,text:t.slice(2,-2),bold:true}));
  else if(t.startsWith('_{'))out.push(new TextRun({...base,text:t.slice(2,-1),subScript:true}));
  else if(t.startsWith('^{'))out.push(new TextRun({...base,text:t.slice(2,-1),superScript:true}));
  else out.push(new TextRun({...base,text:t.slice(1,-1),italics:true}));last=m.index+t.length;}
 if(last<text.length)out.push(new TextRun({...base,text:text.slice(last)}));return out;}
const P=(t,o={})=>new Paragraph({children:runs(t,o),alignment:o.align||AlignmentType.JUSTIFIED,spacing:{before:o.before||0,after:o.after??120,line:o.line||276},indent:o.indent?{left:o.indent}:undefined,keepNext:o.keepNext});
const B=(t,o={})=>new Paragraph({children:runs(t,o),numbering:{reference:o.num||'bul',level:o.level||0},spacing:{after:o.after??60,line:264},alignment:AlignmentType.LEFT});
const H1=t=>new Paragraph({children:[new TextRun({text:t.toUpperCase(),font:FONT,size:28,bold:true,color:C.navy})],heading:HeadingLevel.HEADING_1,spacing:{before:360,after:140},keepNext:true,border:{bottom:{style:BorderStyle.SINGLE,size:12,color:C.teal,space:4}}});
const H2=t=>new Paragraph({children:[new TextRun({text:t,font:FONT,size:23,bold:true,color:C.teal})],heading:HeadingLevel.HEADING_2,spacing:{before:240,after:100},keepNext:true});
const H3=t=>new Paragraph({children:[new TextRun({text:t,font:FONT,size:21,bold:true,color:C.navy})],heading:HeadingLevel.HEADING_3,spacing:{before:160,after:60},keepNext:true});
const nb={style:BorderStyle.NONE,size:0,color:'FFFFFF'};
const NB={top:nb,bottom:nb,left:nb,right:nb,insideHorizontal:nb,insideVertical:nb};
function cell(children,o={}){return new TableCell({children,width:{size:o.w,type:WidthType.DXA},shading:o.fill?{fill:o.fill,type:ShadingType.CLEAR,color:'auto'}:undefined,
 margins:{top:o.mt??100,bottom:o.mb??100,left:o.ml??140,right:o.mr??140},verticalAlign:o.va||VerticalAlign.TOP,columnSpan:o.span,borders:o.borders});}
// Week banner
function banner(lines){return new Table({width:{size:CW,type:WidthType.DXA},columnWidths:[CW],borders:NB,rows:[new TableRow({children:[cell(lines.map((l,i)=>new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:i==lines.length-1?0:60},children:[new TextRun({text:l.t,font:FONT,size:l.s,bold:l.b,italics:l.i,color:l.c||C.white})]})),{w:CW,fill:C.navy,mt:240,mb:240,ml:300,mr:300})]})]});}
const STY={lo:[C.pale,C.teal],case:[C.cream,C.gold],we:[C.pale,C.teal],pause:[C.bg,C.navy],mistake:[C.redbg,C.red],my:[C.blue,C.navy],def:[C.bg,C.teal],tip:[C.cream,C.gold]};
// box: title + array of paragraphs (strings or Paragraph objects)
function box(title,items,kind='we'){const [fill,col]=STY[kind];const short=items.length<=6&&items.filter(i=>typeof i==='string').join('').length<1100;
 const kids=[new Paragraph({spacing:{after:100},children:[new TextRun({text:title,font:FONT,size:21,bold:true,color:col})]})];
 items.forEach(it=>kids.push(typeof it==='string'?P(it,{size:20,after:80,align:AlignmentType.LEFT}):it));
 return [new Table({width:{size:CW,type:WidthType.DXA},columnWidths:[CW],borders:{...NB,left:{style:BorderStyle.SINGLE,size:24,color:col}},rows:[new TableRow({cantSplit:short,children:[cell(kids,{w:CW,fill,mt:140,mb:100,ml:220,mr:200})]})]}),new Paragraph({spacing:{after:120},children:[]})];}
const BX=(t,o={})=>B(t,{size:20,...o});
// data table
function table(head,rows,widths,o={}){const tot=widths.reduce((a,b)=>a+b,0);const W=widths.map(w=>Math.round(w*CW/tot));W[W.length-1]+=CW-W.reduce((a,b)=>a+b,0);
 const bd={style:BorderStyle.SINGLE,size:4,color:C.line};const borders={top:bd,bottom:bd,left:bd,right:bd};
 const hr=new TableRow({tableHeader:true,cantSplit:true,children:head.map((h,i)=>cell([new Paragraph({children:runs(h,{size:19,bold:true,color:C.white}),alignment:AlignmentType.LEFT})],{w:W[i],fill:C.navy,borders,mt:80,mb:80,ml:100,mr:100}))});
 const rr=rows.map((r,ri)=>new TableRow({cantSplit:true,children:r.map((c,i)=>cell((Array.isArray(c)?c:[c]).map(t=>new Paragraph({children:runs(t,{size:19,bold:i==0&&o.boldFirst!==false}),alignment:AlignmentType.LEFT,spacing:{after:40}})),{w:W[i],fill:ri%2?C.bg:C.white,borders,mt:70,mb:70,ml:100,mr:100}))}));
 return new Table({width:{size:CW,type:WidthType.DXA},columnWidths:W,rows:[hr,...rr]});}
const cap=(t,o={})=>new Paragraph({alignment:AlignmentType.CENTER,spacing:{before:60,after:200},children:runs(t,{size:18,italics:true,color:C.sub,bold:false}),keepNext:o.keepNext});
const tcap=t=>new Paragraph({alignment:AlignmentType.LEFT,spacing:{before:120,after:80},keepNext:true,children:runs(t,{size:19,bold:true,color:C.navy})});
function fig(file,caption,wIn=6.4){const buf=fs.readFileSync(file);const sz=require('/home/user/Project01/w8-9-circular-economy/build/node_modules/image-size').imageSize?require('/home/user/Project01/w8-9-circular-economy/build/node_modules/image-size').imageSize(buf):null;
 const w=Math.round(wIn*96),h=Math.round(w*sz.height/sz.width);
 return [new Paragraph({alignment:AlignmentType.CENTER,spacing:{before:120,after:40},keepNext:true,children:[new ImageRun({data:buf,type:path.extname(file).slice(1)==='jpg'?'jpg':'png',transformation:{width:w,height:h},altText:{title:caption,description:caption,name:path.basename(file)}})]}),cap(caption)];}
function eq(text,n){const W=[Math.round(CW*0.9),CW-Math.round(CW*0.9)];return [new Table({width:{size:CW,type:WidthType.DXA},columnWidths:W,borders:NB,rows:[new TableRow({children:[
 cell([new Paragraph({alignment:AlignmentType.CENTER,children:runs(text,{size:20,bold:true,color:C.navy})})],{w:W[0],fill:C.bg,mt:120,mb:120}),
 cell([new Paragraph({alignment:AlignmentType.RIGHT,children:runs(`(${n})`,{size:21,bold:true,color:C.teal})})],{w:W[1],fill:C.bg,mt:120,mb:120,va:VerticalAlign.CENTER})]})]}),new Paragraph({spacing:{after:100},children:[]})];}
module.exports={D,C,CW,P,B,BX,H1,H2,H3,banner,box,table,cap,tcap,fig,eq,runs,FONT};
