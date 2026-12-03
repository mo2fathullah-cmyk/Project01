const fs=require('fs');
const {D,C,P,B,BX,H1,H2,H3,banner,box,table,tcap}=require('./lib');
const {Document,Packer,Paragraph,TextRun,Footer,AlignmentType,PageNumber,LevelFormat,PageBreak}=D;
const out=process.argv[2]||'/home/user/Project01/w8-9-circular-economy/MMJ46102_Week8_9_Topic5_Textbook_Module-v4.docx';
const front=[
banner([{t:'UNIVERSITI MALAYSIA PERLIS (UniMAP)',s:20,b:true},{t:'FACULTY OF MECHANICAL & MANUFACTURING ENGINEERING TECHNOLOGY',s:18},{t:' ',s:10},
 {t:'MMJ46102: DESIGN FOR SUSTAINABILITY  |  WEEKS 8–9 TEXTBOOK CHAPTER (4 HOURS)',s:20,b:true,c:'64DCD2'},
 {t:'CHAPTER 5: CIRCULAR ECONOMY, SUSTAINABLE PROTOTYPING & INDUSTRIAL WASTEWATER MANAGEMENT',s:30,b:true},
 {t:'Concepts, Malaysian and Global Cases, Worked Examples and Practice',s:20,i:true,c:'DCE6F5'}]),
P('',{after:120}),
...box('LEARNING OUTCOMES: By the end of this chapter, you should be able to:',[
 P('**1. Explain** why the linear model wastes value, and use the 6R framework and 9R ladder to rank circular strategies. *(CO1 & CO2, Week 8)*',{size:20,after:60,align:AlignmentType.LEFT}),
 P('**2. Propose** circular design features (repair, disassembly, modularity, single materials, remanufacturing) for a manufactured product. *(CO2, Week 8)*',{size:20,after:60,align:AlignmentType.LEFT}),
 P('**3. Compare** prototyping methods and select a suitable one, including a simple circularity audit. *(CO2, Week 9)*',{size:20,after:60,align:AlignmentType.LEFT}),
 P('**4. Evaluate** wastewater treatment and reuse options using the wastewater hierarchy, and **calculate** simple circularity and water indicators. *(CO1, Week 9)*',{size:20,after:60,align:AlignmentType.LEFT})],'lo'),
tcap('How this chapter is organised'),
table(['Week','Sections','Main question'],[
 ['Week 8 (2 hours)','5.1 – 5.5','How do we design products and factories so that materials stay in use?'],
 ['Week 9 (2 hours)','5.6 – 5.11','How do we test circular designs, and how do we manage and reuse factory water?']],[2,2,6]),
P('',{after:60}),
P('**Look out for these boxes:** *Malaysia Spotlight* (local cases), *Common Mistake* (errors students often make), *Watch the Definition* (where numbers are often misused), *Worked Example* (step-by-step calculations), and *Pause & Try* or *Practice* (questions for you; answers are at the end of the chapter).',{size:20}),
new Paragraph({children:[new PageBreak()]}),
];
const marks=[
H1('How to Score Full Marks'),
P('Questions in this course use **command words**. Each one asks you to do something different:'),
table(['Command word','What you need to do'],[
 ['Explain','What it is, plus **why** or **how** it works'],
 ['Compare','Both options side by side, on the **same aspects**; a table often helps'],
 ['Propose / Recommend','A **named** strategy, plus **how** it solves the specific problem in the question'],
 ['Sketch / Construct','A **labelled** diagram with arrows, loops and clear stage names'],
 ['Evaluate / Justify','Benefit, plus limitation, plus your **judgement** (which is better, and why)'],
 ['Calculate','Formula, then numbers substituted, then answer **with units**, then one sentence explaining what it means']],[3,7]),
P('',{after:60}),
...box('RULE OF THUMB',['Marks are usually split between **naming** the idea and **linking** it to the product, figure or data in the question. A general answer that could apply to any product earns fewer marks. Always refer to the figure or the numbers given.'],'tip'),
];
const answers=[
H1('Answer Guide'),
H3('Pause & Try 8.1'),
P('(a) R0 Refuse. (b) R6 Remanufacture. (c) R3 Reuse. (d) R8 Recycle. (e) R1 Rethink (product-service system).'),
H3('Practice 8.1 (suggested points)'),
table(['Stage','Linear model','Circular model'],[
 ['Design','Bearing sealed inside a welded or glued drum; special parts; no service access','Bolted drum unit with a standard, replaceable bearing; service panel; parts marked by material'],
 ['Use','When the bearing fails, repair costs more than a new machine, so the owner replaces it','Spare parts and repair service are available; the machine runs for many more years'],
 ['End of life','Sent to landfill or shredded as mixed scrap; most value lost','Taken back; motor and drum remanufactured; steel, copper and plastics recycled separately']],[2,4,4]),
P('**Income under the circular model (any one):** leasing or pay-per-wash service; selling spare parts and repair services; selling remanufactured machines.',{before:80}),
H3('Practice 8.2'),
P('**(i) Any three, each with a matching redesign:** hidden snap clips that break when opened → standard screws of one type; glue holding battery cells and casing → slide-out battery pack with a mechanical latch; soldered, tangled wires → plug-in connectors; mixed, unmarked plastics → one type of plastic per part, marked with ID codes; motor brushes not reachable → access cover so brushes can be replaced.'),
P('**(ii) Flow diagram should show:** Make → Use → (fault) → **Repair** loop (replace brushes or battery) → back to Use. At the end of first life → Collect / take-back → **Remanufacture** loop (clean, test, reuse housing and gearbox, rebuild motor) → sell again → Use. Final end of life → Disassemble → **Recycle** aluminium, plastic and battery separately → small residual to disposal. Arrows and labels on every loop.'),
H3('Practice 8.3'),
P('(a) Scrap = 12 t × 0.15 = **1.8 t/month**. Regrind reused = 1.8 × 0.75 = 1.35 t, so remaining waste = 0.45 t. Waste reduction = [(1.8 − 0.45) ÷ 1.8] × 100 = **75%**.'),
P('(b) **Packaging:** returnable plastic crates or reusable trays instead of single-use cartons. **Cooling water:** closed-loop chiller or cooling tower with filtration, so water is reused. **Limitation of regrind:** plastic degrades a little each time it is heated, and regrind can be contaminated or vary in colour, so it is limited to non-cosmetic parts and a maximum percentage.'),
H3('Pause & Try 9.1'),
P('A **form-and-fit prototype**, for example a 3D-printed or cardboard mock-up of the cover and screw positions. It is quick and cheap, and strength is not the question here.'),
H3('Practice 9.1 (any three stages)'),
table(['Stage in Figure 5.8','Function','One limitation'],[
 ['Physical-chemical tank','Skims floating oil; coagulation makes metals and fine particles settle','Produces sludge to dispose of; does not remove dissolved organics'],
 ['Biological (aerated) tank','Bacteria break down organic matter, lowering BOD and COD','Bacteria can be killed by toxic metals or extreme pH; aeration uses energy'],
 ['Ultrafiltration membranes','Block bacteria and very fine particles so water can return to the machines','Membranes foul and need cleaning; pumping energy; dissolved salts pass through']],[3,4,4]),
H3('Practice 9.2'),
table(['Aspect','Desktop 3D printing','Laser sheet-metal cutting'],[
 ['Material efficiency','Uses material only where the part is, plus supports; low scrap','Parts cut from a sheet; leftover skeleton, reduced by good nesting'],
 ['Energy per part','Long print times; energy depends on machine use and idle time','Fast cutting; high power but for a short time'],
 ['Testing the snap-fit','Can make the clip shape quickly, but plastic properties differ from the final part','Cannot make plastic snap-fits; only useful if the final hatch is sheet metal'],
 ['Process scrap','Failed prints and supports are rarely recycled locally','Steel or aluminium skeleton is easy to recycle']],[2.4,4,4]),
P('**Justification (example):** start with simulation and 3D printing to test the shape and the snap-fit quickly and cheaply over several versions. Switch to the final material and process (for example laser-cut sheet metal, or a moulded plastic prototype) once the design is stable and the team needs to test strength, durability and real material behaviour.',{before:80}),
H3('Practice 9.3'),
P('(a) Water reuse rate = (420 ÷ 1,200) × 100 = **35%**. (b) Freshwater reduction = [(1,200 − 780) ÷ 1,200] × 100 = **35%**.'),
P('(c) RO feed = 420 ÷ 0.75 = 560 m³/month. Energy = 560 × 3 = **1,680 kWh/month**. Cost = 1,680 × RM0.57 = **RM957.60/month**. **Comment:** saving water costs energy. The plant should compare this cost with the money saved on fresh water and wastewater charges, and consider fit-for-purpose treatment (for example, UF only) for uses that do not need RO quality.'),
];
const refs=[
H1('References'),
...[
'Bocken, N. M. P., de Pauw, I., Bakker, C., & van der Grinten, B. (2016). Product design and business model strategies for a circular economy. *Journal of Industrial and Production Engineering, 33*(5), 308–320.',
'Circle Economy. (2025). *The Circularity Gap Report 2025*. Amsterdam: Circle Economy.',
'Dokter, G., Boks, C., Rahe, U., Jansen, B., & Thuvander, L. (2023). The role of prototyping and co-creation in circular economy-oriented innovation: A longitudinal case study in the kitchen industry. *Sustainable Production and Consumption*.',
'Dutta, D., Arya, S., & Kumar, S. (2021). Industrial wastewater treatment: Current trends, bottlenecks, and best practices. *Chemosphere, 285*, 131245.',
'Environmental Quality (Industrial Effluent) Regulations 2009, P.U.(A) 434/2009. Malaysia.',
'European Union. (2024). Regulation (EU) 2024/1781 on ecodesign requirements for sustainable products (ESPR); Directive (EU) 2024/1799 on common rules promoting the repair of goods.',
'Faludi, J., Bayley, C., Bhogal, S., & Iribarne, M. (2015). Comparing environmental impacts of additive manufacturing vs traditional machining via life-cycle assessment. *Rapid Prototyping Journal, 21*(1), 14–33.',
'Global Reporting Initiative. (2018). *GRI 303: Water and Effluents*.',
'ISO 46001:2019. *Water efficiency management systems: Requirements with guidance for use*.',
'ISO 59004:2024. *Circular economy: Vocabulary, principles and guidance for implementation*. ISO 59020:2024. *Circular economy: Measuring and assessing circularity performance*.',
'Karkou, E., Angelis-Dimakis, A., Parlapiano, M., Savvakis, N., Siddique, O., Vyrkou, A., Sgroi, M., Fatone, F., & Arampatzis, G. (2024). Process innovations and circular strategies for closing the water loop in a process industry. *Journal of Environmental Management*.',
'Kementerian Perumahan dan Kerajaan Tempatan (KPKT). (2024). *Circular Economy Blueprint for Solid Waste in Malaysia 2025–2035*.',
'Luhar, I., & Luhar, S. (2022). A comprehensive review on fly ash-based geopolymer. *Journal of Composites Science, 6*(8), 219.',
'Mannina, G., Gulhan, H., & Ni, B.-J. (2022). Water reuse from wastewater treatment: The transition towards circular economy in the water sector. *Bioresource Technology*.',
'Mecheter, A., Tarlochan, F., & Kucukvar, M. (2023). A review of conventional versus additive manufacturing for metals: Life-cycle environmental and economic analysis. *Sustainability, 15*(16), 12299.',
'Ministry of Investment, Trade and Industry (MITI). (2024). *Circular Economy Policy Framework for the Manufacturing Sector*.',
'Potting, J., Hekkert, M., Worrell, E., & Hanemaaijer, A. (2017). *Circular economy: Measuring innovation in the product chain*. The Hague: PBL Netherlands Environmental Assessment Agency.',
'Rossi, D., Lermen, F. H., & Echeveste, M. (2024). Circular product development strategies for sustainable production and consumption based on waste valorization. *Management of Environmental Quality: An International Journal*.',
'Vacchi, M., Siligardi, C., Cedillo-González, E. I., Ferrari, A., & Settembre-Blundo, D. (2021). Industry 4.0 and smart data as enablers of the circular economy in manufacturing: Product re-engineering with circular eco-design. *Sustainability*.'
].map(r=>new Paragraph({children:require('./lib').runs(r,{size:19}),spacing:{after:80},indent:{left:360,hanging:360},alignment:AlignmentType.LEFT})),
H3('Case sources (industry and news)'),
...[
'Caterpillar Inc. *Cat Reman and sustainability* (company information).',
'*Business Today* (13 February 2026). Heng Hiap Industries first recycler to achieve B Corp certification. MIDA. Heng Hiap Industries: building global circularity through integrated recycling.',
'iFixit. *Framework Laptop teardown: 10/10* (2021; re-reviewed 2026).',
'Signify (Philips Lighting). (2015). Philips provides Light as a Service to Schiphol Airport.',
'*The Edge Malaysia* (June 2024). Article on CIMA alternative fuels at the Bukit Ketri plant, Perlis.',
'*New Straits Times* and *Malay Mail* (June 2026). Malaysia to roll out national water reclamation policy.',
'*The Star* (31 December 2024). IWK to implement reclaimed water projects with data centres.',
'Top Glove Corporation (2024). Top Glove first company in Selangor to get Zero Discharge Policy licence.',
'University of Malaya (2018). Reclaiming treated semiconductor effluent as cooling tower make-up water (student thesis).',
'Studies on POME biogas in Malaysia: *Process Integration and Optimization for Sustainability* (Springer, 2020); UOB industry insight report on waste-to-energy.'
].map(r=>new Paragraph({children:require('./lib').runs(r,{size:19}),spacing:{after:80},indent:{left:360,hanging:360},alignment:AlignmentType.LEFT})),
P('*Figures 5.1, 5.2, 5.3, 5.5, 5.7 and 5.9 were drawn for this chapter. Figures 5.4, 5.6 and 5.8 are illustrative AI-generated images.*',{size:18,color:C.sub,before:120}),
];
const doc=new Document({creator:'MMJ46102',title:'Chapter 5: Circular Economy, Sustainable Prototyping & Industrial Wastewater Management',
 styles:{default:{document:{run:{font:'Calibri',size:21}}},paragraphStyles:[
  {id:'Heading1',name:'Heading 1',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:'Calibri',size:28,bold:true,color:C.navy},paragraph:{spacing:{before:360,after:140},keepNext:true,outlineLevel:0}},
  {id:'Heading2',name:'Heading 2',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:'Calibri',size:23,bold:true,color:C.teal},paragraph:{spacing:{before:240,after:100},keepNext:true,outlineLevel:1}},
  {id:'Heading3',name:'Heading 3',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:'Calibri',size:21,bold:true,color:C.navy},paragraph:{spacing:{before:160,after:60},keepNext:true,outlineLevel:2}}]},
 numbering:{config:[
  {reference:'bul',levels:[{level:0,format:LevelFormat.BULLET,text:'•',alignment:AlignmentType.LEFT,style:{paragraph:{indent:{left:440,hanging:260}},run:{color:C.teal}}}]},
  {reference:'num',levels:[{level:0,format:LevelFormat.DECIMAL,text:'%1.',alignment:AlignmentType.LEFT,style:{paragraph:{indent:{left:440,hanging:300}},run:{color:C.teal,bold:true}}}]},
  {reference:'none',levels:[{level:0,format:LevelFormat.NONE,text:'',alignment:AlignmentType.LEFT,style:{paragraph:{indent:{left:0,hanging:0}}}}]}]},
 sections:[{properties:{page:{size:{width:11909,height:16834},margin:{top:1152,right:1224,bottom:1152,left:1224}}},
  footers:{default:new Footer({children:[new Paragraph({alignment:AlignmentType.CENTER,children:[new TextRun({text:'MMJ46102 Design for Sustainability  |  Chapter 5  |  Page ',font:'Calibri',size:16,color:C.sub}),new TextRun({children:[PageNumber.CURRENT],font:'Calibri',size:16,color:C.sub})]})]})},
  children:[...front,...require('./week8')(),new Paragraph({children:[new PageBreak()]}),...require('./week9')(),...marks,...answers,...refs]}]});
Packer.toBuffer(doc).then(b=>{fs.writeFileSync(out,b);console.log('wrote',out,b.length);});
