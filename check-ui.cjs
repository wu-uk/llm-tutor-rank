'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
class Element {
  constructor(tag){this.tag=tag;this.children=[];this.value='';this.style={};this.hidden=true;}
  append(...n){this.children.push(...n);}
  setAttribute(k,v){this[k]=v;}
  replaceChildren(...n){this.children=n;}
  showModal(){this.open=true;}
  focus(){}
}
const ids=new Map(), document={createElement:t=>new Element(t),getElementById(id){if(!ids.has(id))ids.set(id,new Element(id));return ids.get(id);}};
const ctx=vm.createContext({window:{},document,URL,Intl,Date,Set,console});
const run=f=>vm.runInContext(fs.readFileSync(path.join(__dirname,f),'utf8'),ctx);
run('rank-data.js'); run('update-data.js'); run('app.js');
const get=document.getElementById.bind(document), tbody=get('rows'),search=get('search'),vendor=get('vendor');
const facts=ctx.window.RANK_DATA.teachers;
const rankOf=tr=>Number(tr.children[0].children[0].textContent);
const expected=Array.from(facts,t=>t.rank).sort((a,b)=>a-b);
const all=()=>assert.deepEqual(tbody.children.map(rankOf),expected);
all();
search.value='唐杰';search.oninput();assert.equal(tbody.children.length,1);
const head=tbody.children[0].children[1].children[0];const t=head.children[0];assert.ok(head.children[1].children.some(n=>n.title==='学校：清华大学'));assert.ok(head.children[1].children.some(n=>n.title.startsWith('厂商代表模型：GLM')&&n.children.some(x=>x.src?.startsWith('https://zcode.z.ai/'))));assert.equal(t.textContent,'唐杰');t.onclick();
assert.equal(get('detail').open,true);assert.equal(get('detail-title').textContent,'唐杰');assert.ok(get('detail-list').children.length>0);
get('clear').onclick();all();
assert.ok(tbody.children.every(tr=>tr.children.length===5));
for(const [query,provider] of Object.entries({longcat:'美团',joyai:'京东',ling:'蚂蚁 inclusionAI',ring:'蚂蚁 inclusionAI'})){
  get('clear').onclick();
  vendor.value=provider;vendor.onchange();
  const readRows=()=>tbody.children.map(tr=>tr.children[1].children[0].children[0].textContent);
  const byProvider=readRows();
  assert.ok(byProvider.length>0,provider);
  get('clear').onclick();
  search.value=query;search.oninput();
  assert.deepEqual(readRows(),byProvider,query);
}
get('clear').onclick();
const matchesSchool=(query, institutions)=>{
  get('clear').onclick(); search.value=query;search.oninput();
  assert.equal(tbody.children.length,institutions.length);
};
const rowMarks=()=>tbody.children[0].children[1].children[0].children[1].children;
get('clear').onclick();search.value='西北大学';search.oninput();
const nu=rowMarks().find(m=>m.title==='学校：西北大学（美国）');
assert.equal(nu.children.length,1);assert.equal(nu.children[0].textContent,'NU');
get('clear').onclick();search.value='香港大学';search.oninput();
const hd=rowMarks().find(m=>m.title==='学校：香港大学');
assert.match(hd.className,/hku-mark/);
const [fb,ic]=hd.children;
assert.equal(ic.hidden,true);ic.naturalWidth=208;ic.naturalHeight=40;ic.onload();
assert.equal(ic.hidden,false);assert.equal(fb.hidden,true);
ic.onerror();assert.equal(ic.hidden,true);assert.equal(fb.hidden,false);
const sjtu=facts.filter(t=>t.org.includes('上海交通大学'));
assert.ok(sjtu.length>=3);
for(const q of ['上海交大','上交','上海交通大学','SJTU'])matchesSchool(q,sjtu);
assert.ok(sjtu.some(t=>t.name==='王瑞'));
for (const [query,size] of Object.entries({CodeFuse:3, PosterOmni:1, 'VibeVoice-ASR':2, 'Omni-Captioner':4, MobileDreamer:1, D2RO:1, PaddleOCR:1, 'X-Dub':1, Kling:facts.filter(t=>t.vendors.includes('快手')).length, 'Luna-TTS':3, MOVA:1, OpenMOSS:1, 'MOSS-TTS':1, 'MOSS-Audio':1, 'Step-Audio-R1':1, 'dots.tts.edit':2, 'MOSS-Video-Preview':1, UnityVideo:1, UniVideo:1, 'SVG-T2I':2, Vidu:8, 'Vidu S1':5, 'Vidu S2':4, 'Vidu S3':4, UniTranslator:2, WavTTS:2, 'DLLM Agent':1, 'SoulX-Duplug':3, 'Echo-Infinity':1, EchoWM:1, 'SoulX-Podcast':2, Shengshu:6, Motus:2, MotuBrain:1, 'Causal-rCM':2, TurboDiffusion:4, TurboServe:3, PixelUMM:2, ShotStream:1, ChemDFM:2, AISpeech:2, HoliTok:1, TCOD:1, 'Route-DMD':1})){
  get('clear').onclick();search.value=query;search.oninput();assert.equal(tbody.children.length,size,query);
}
get('clear').onclick();search.value='PosterOmni';search.oninput();
assert.ok(rowMarks().some(m=>m.title==='学校：香港科技大学（广州）'&&m.children[0].textContent==='港科广'));
assert.ok(!rowMarks().some(m=>m.title==='学校：香港科技大学'));
const ucas=facts.filter(t=>/中国科学院大学|国科大/.test(t.org));
matchesSchool('UCAS',ucas);
assert.ok(tbody.children.every(tr=>tr.children[1].children[0].children[1].children.some(m=>m.title.startsWith('学校：中国科学院大学')&&m.children.some(x=>x.src?.includes('Seal_of_the_Chinese_Academy_of_Sciences.png')))));
for(const [query,count] of [['GeoUG',2],['ABot-M0.5',1],['ST-WAM',2],['Vidar',2],['Motus2',1]]){
  get('clear').onclick(); search.value=query; search.oninput();
  assert.equal(tbody.children.length,count,query);
}
// Model names mentioned only in evidence titles must be searchable alongside school aliases.
const renderedNames=()=>tbody.children.filter(tr=>tr.children.length===5)
  .map(tr=>tr.children[1].children[0].children[0].textContent);
for(const [query,expectedNames] of [
  ['LingBot-World 2.0',['徐英豪','姚遥']],
  ['ERNIE-Layout',['张寅']],
  ['国科大 Unified Structure Generation',['孙乐','韩先培']],
  ['PPMem',['刘永进','徐英豪']],
  ['TTS-PRISM',['吴志勇']],
  ['上海交大 LingBot-VLA',['李永露']],
  ['LingBot-Map 2.0',['徐英豪','姚遥']],
  ['厦门大学 MiLMMT-46',['苏劲松']],
  ['上海交大 Optics GPT',['义理林','胡卫生']],
  ['北大 MovieRoll',['袁粒']],
  ['香港科技大学 LingBot-Video',['徐英豪']],
  ['南开 VidEmo',['杨巨峰']],
  ['StreamHOI',['唐帆','李同益']],
  ['上海交大 DisCa',['张林峰']],
  ['上海交大 AuK',['陈谐','俞凯']],
  ['GenFirst',['张燕咏','邓家俊']],
  ['GigaSpeech 3',['俞凯','陈谐','邱锡鹏','张卫强']],
  ['VoxMel',['李琳','洪青阳','陈谐']],
  ['XTurnix',['曾星宇','邱锡鹏','陈谐']],
  ['上海交大 UI-TARS-2',['刘鹏飞']],
  ['ALAM',['马德','潘纲','马智恒']],
  ['FantasyEvo',['唐浩']],
  ['Game-TARS',['梁一韬']],
  ['Lumine',['安波','刘利斌']],
  ['SenseNova-U1.5',['林达华','Ziwei Liu']],
  ['ERNIE-ViLG 2.0',['陈黎']],
  ['上海交大 EnvACE',['张伟楠','刘卫文']],
  ['PanGu-π',['许超','陶大程']],
  ['华为 ToolACE-R',['刘卫文','汪灵芝']],
  ['ToolACE-DEV',['连德富']],
  ['快手 KAT-Coder',['张煜群','刘佳恒']],
  ['WorldSonus',['陈启峰']],
  ['米哈游 GameScaling',['李一鸣']],
  ['米哈游 Gamer',['任少卿','夏晓波']],
  ['InfiniteTalk',['赫然','罗文寒']],
  ['LLaDA2.1',['蓝振忠','赵俊博']],
  ['HunyuanOCR',['马灿','周宇']],
  ['JoyAI-Video-Edit',['齐晓娟']],
  ['清华 SGF+',['袁春']],
  ['港中大 CubeComposer',['窦琪','薛天帆']],
  ['北大 GenCompositor',['张健']],
  ['北大 SparkWan',['袁坤','崔斌']],
  ['CrossDistill',['袁坤']],
  ['港中大 TailSteer',['薛天帆']],
  ['MT Forcing',['林达华','赵昊','饶安逸']],
  ['Open Vision Reasoner',['Vishal M. Patel']],
  ['复旦 Prism',['吴祖煊','姜育刚']],
  ['浙大 OmniWeaving',['唐四亮']],
  ['清华 XEmbodied',['杨殿阁','江昆']],
  ['同济 OneVL',[]],
  ['同济 UniDriveVLA',[]],
  ['同济 ReWorld',[]],
  ['同济 DriveVA',[]],
  ['同济 UNIVERSE',[]],
  ['华科 UniDriveVLA',['刘文予','王兴刚']],
  ['清华 MiMo-Embodied',['丁文伯']],
  ['Qwen-CUA',['余涛']],
  ['中山大学 FILIP',['梁小丹']],
  ['中山大学 VidMan',['梁小丹','赵屾']],
  ['华科 TinyBERT',['王芳']],
  ['华中科技大学 Stable-DiffCoder',['魏巍']],
  ['香港大学 Cola2',['赵恒爽']],
  ['北京大学 ViSTA',['陈杰']],
  ['俄勒冈州立大学 ERNIE-SAT',['黄亮']],
  ['中国人民大学 RocketQAv2',['赵鑫','文继荣']],
]){
  get('clear').onclick();search.value=query;search.oninput();
  for(const name of expectedNames)assert.ok(renderedNames().includes(name),query+': '+name);
}
matchesSchool('港中文',facts.filter(t=>t.org.includes('香港中文大学')));
matchesSchool('PKU',facts.filter(t=>t.org==='北京大学'));
for(const [queries,school] of [
  [['浙大','ZJU'],'浙江大学'],[['南大','NJU'],'南京大学'],
  [['华科','华科大','HUST'],'华中科技大学'],[['北邮','BUPT'],'北京邮电大学'],
]){
  const expected=facts.filter(t=>t.org.normalize('NFKC').split('/').map(s=>s.trim()).includes(school));
  for(const q of queries){
    get('clear').onclick();search.value=q;search.oninput();
    assert.deepEqual(renderedNames().sort(),Array.from(expected,t=>t.name).sort(),q);
  }
}
assert.ok(facts.some(t=>t.org.includes('浙江大学／')));
assert.ok(facts.some(t=>t.org==='中南大学'));
for(const [query,names] of [
  ['浙大 ZoomGain',['尹建伟']],['华科 FVQ',['刘文予','王兴刚']],['南大 MatVerse',['符天凡']],
  ['南大 中南大学',[]],['华科 MatVerse',[]],
]){
  get('clear').onclick();search.value=query;search.oninput();
  assert.deepEqual(renderedNames().sort(),names.sort(),query);
}

const fullScope=/名次、学生数、论文数为全站统计/;
get('clear').onclick();
assert.doesNotMatch(get('result').textContent,fullScope);
search.value='上海交大 AuK';search.oninput();
assert.equal(vendor.value,'');
assert.deepEqual(renderedNames().sort(),['俞凯','陈谐'].sort());
assert.match(get('result').textContent,fullScope);
for(const tr of tbody.children){
  const name=tr.children[1].children[0].children[0].textContent;
  const teacher=facts.find(t=>t.name===name);
  assert.equal(rankOf(tr),teacher.rank);
  assert.equal(Number(tr.children[2].textContent),teacher.students);
  assert.equal(Number(tr.children[3].textContent),teacher.papers);
}
get('clear').onclick();vendor.value='腾讯';vendor.onchange();
assert.match(get('result').textContent,fullScope);
search.value='上海交大 AuK';search.oninput();
assert.deepEqual(renderedNames().sort(),['俞凯','陈谐'].sort());
assert.match(get('result').textContent,fullScope);
vendor.value='美团';vendor.onchange();
assert.deepEqual(renderedNames(),[]);
get('clear').onclick();
assert.doesNotMatch(get('result').textContent,fullScope);
// A selected provider and model terms must match the same evidence record.
for(const [query,provider,names,firstPaper] of [
  ['上海交大 AuK','字节跳动',[]],
  ['上海交大 WavTTS','腾讯',[]],
  ['Vidu S3','NVIDIA',[]],
  ['AuK WavTTS','',[]],
  ['上海交大 AuK','腾讯',['陈谐','俞凯'],'AuK'],
  ['上海交大 WavTTS','字节跳动',['陈谐','俞凯'],'WavTTS'],
  ['Vidu S3','生数科技',['朱军','陈键飞','邓志杰','赵敏'],'Vidu S3'],
]){
  get('clear').onclick();search.value=query;vendor.value=provider;vendor.onchange();
  assert.deepEqual(renderedNames().sort(),names.sort(),provider+' + '+query);
  if(firstPaper){
    const tr=tbody.children[0],name=tr.children[1].children[0].children[0];
    const teacher=facts.find(t=>t.name===name.textContent);
    assert.equal(rankOf(tr),teacher.rank);
    assert.equal(Number(tr.children[2].textContent),teacher.students);
    name.onclick();
    assert.ok(get('detail-list').children[0].children[0].textContent.includes(firstPaper),query);
    assert.equal(get('detail-list').children.length,teacher.evidence.length);
  }
}
get('clear').onclick();search.value='上海交大 Nex N3-266B-Base';search.oninput();
assert.deepEqual(renderedNames(),['刘鹏飞']);
tbody.children[0].children[1].children[0].children[0].onclick();
assert.equal(get('detail-list').children[0].children[0].href,
  'https://github.com/sii-nex/Nex-N3-266B-Base/blob/7523cb9be0e6ecd8f5832b366c1633dbcad5caf7/report.pdf');
get('clear').onclick();search.value='上海交大 Sage-Med-Preview';search.oninput();
assert.deepEqual(renderedNames(),[]);
get('clear').onclick();search.value='帝国理工 UniMedVL';search.oninput();
assert.deepEqual(renderedNames(),['Guang Yang']);
tbody.children[0].children[1].children[0].children[0].onclick();
assert.equal(get('detail-list').children[0].children[0].href,'https://arxiv.org/abs/2510.15710v3');
get('clear').onclick();search.value='上海交大 SWAM';search.oninput();
assert.deepEqual(renderedNames().sort(),['卢策吾','李彦玮'].sort());
get('clear').onclick();search.value='Qwen-Drive';search.oninput();
assert.deepEqual(renderedNames().sort(),['白翔','梁定康'].sort());
get('clear').onclick();search.value='上海交大 PMC-LLaMA';search.oninput();
assert.deepEqual(renderedNames().sort(),['王延峰','张娅','谢伟迪'].sort());
get('clear').onclick();search.value='WebWorld';search.oninput();
assert.deepEqual(renderedNames(),['刘佐珠']);
get('clear').onclick();search.value='MiMo';search.oninput();
assert.ok(tbody.children.every(tr=>tr.children[1].children[0].children[1].children.some(m=>m.title.startsWith('厂商代表模型：MiMo')&&m.children.some(x=>x.src?.startsWith('https://i02.appmifile.com/')))));
get('clear').onclick();
const tencent=facts.filter(t=>t.vendors.includes('腾讯')).length;
search.value='混元';search.oninput();assert.equal(tbody.children.length,tencent);
get('clear').onclick();
vendor.value='DeepSeek';vendor.onchange();assert.equal(tbody.children.length,facts.filter(t=>t.vendors.includes('DeepSeek')).length);
assert.ok(tbody.children.every(tr=>tr.children[4].children[0].children.some(x=>x.textContent==='DeepSeek')));
vendor.value='腾讯';vendor.onchange();assert.equal(tbody.children.length,tencent);
assert.ok(tbody.children.every(tr=>tr.children[1].children[0].children[1].children.some(n=>n.title==='厂商代表模型：混元（腾讯）')));
search.value='no-match-1367';search.oninput();assert.match(tbody.children[0].children[0].textContent,/没有/);assert.equal(tbody.children[0].children[0].colSpan,5);
console.log('Render, ties, search (including model), vendor, reset, empty results, and evidence dialog passed');



// Automotive and joint-release title tokens return only the teachers with matching paper evidence.
for(const [query,names] of [
  ['ORION',['白翔']],['MindDrive',['白翔']],['LoRKD',['姚江超','王延峰','张娅','谢伟迪']],
  ['LUVE',['张凯','杨健','邰颖']]
]){
  get('clear').onclick();search.value=query;search.oninput();
  assert.deepEqual(tbody.children.map(tr=>tr.children[1].children[0].children[0].textContent).sort(),names.sort(),query);
}
get('clear').onclick();all();

// Provider labels are not substitutes for Xiaomi/Microsoft evidence names.
for(const [q, expected, firstTitle] of [
  ['MiMo',['丁文伯','董谨豪','孔令鹏','刘琦','杨仝','穗志方']],
  ['华中科技大学 MiMo',[]],
  ['华中科技大学 小米',Array.from(facts.filter(t=>t.org==='华中科技大学'&&t.vendors.includes('小米')),t=>t.name)],
  ['华中科技大学 MindDrive',['白翔'],/MindDrive/],
  ['上海交大 Phi',[]],
  ['南京大学 Phi',[]],
  ['上海交大 VibeVoice-ASR',['陈谐'],/VibeVoice-ASR/i],
  ['上海交大 KAD',['王延峰','张娅','谢伟迪'],/Knowledge-enhanced visual-language pre-training/i],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
  if(firstTitle){
    tbody.children[0].children[1].children[0].children[0].onclick();
    assert.match(get('detail-list').children[0].children[0].textContent,firstTitle,q);
  }
}
get('clear').onclick();all();

for(const [q,expected] of [
  ['上海交大 DriveMoE',['严骏驰']],
  ['国科大 MeanFuser',['张启超']],
  ['国科大 SimScale',['张彰','王亮','谭铁牛']],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick();all();

for(const [q,expected] of [
  ['清华 HDP',['刘菁菁','张亚勤','詹仙园']],
  ['南洋理工 R2SE',['吕辰']],
  ['香港大学 R2SE',['李弘扬']],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick();all();

for(const [q,expected] of [
  ['上海交大 Nexus',['朱弘恣']],
  ['上海交大 Kairos3.2',['黄涛']],
  ['上海交大 ACE-Brain-0.5',['严骏驰','杨学']],
  ['华中科技 FVQ',['刘文予','王兴刚']],
  ['北京大学 G-STAR',['周大权']],
  ['北京交通 Puffin-World',['林春雨','赵耀']],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick();all();

for(const [q,expected] of [
  ['上海交大 ImageWAM',['穆尧','杨小康']],
  ['复旦 PoseVLA',['薛向阳','付彦伟']],
  ['清华 X-Tokenizer',['詹仙园','苏航']],
  ['南洋理工 Mundo',['Chen Change Loy','潘新钢']],
  ['香港中文 Mundo',['王晓刚']],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick();all();

for(const [q,expected] of [
  ['厦门大学 TimePLE',['纪家沂','郑侠武']],
  ['港科 MaskWAM',['谭平']],
  ['清华 Wall-OSS-0.5',['苏航']],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick();all();

for(const [q,expected] of [
  ['国科大 PhysVLM',['王金桥','郭海云','唐明']],
  ['北京交通 PhysVLM',['董宏辉']],
  ['香港大学 MemFlow',['赵恒爽']],
  ['Apexio',[]],
  ['上海交大 SAC',['陈谐']],
  ['上海交大 Habibi',['俞凯','陈谐']],
  ['上海交大 MatVerse',['俞凯','陈露']],
  ['南京大学 MatVerse',['符天凡']],
  ['上海交大 X-Voice',['俞凯','陈谐']],
  ['上海交大 ChemDFM-R',['俞凯','陈露']],
  ['上海交大 Cross-Lingual F5-TTS 2',['俞凯','陈谐']],
  ['上海交大 WavCube',['陈谐']],
  ['西北工业大学 MeanVC 2',['谢磊']],
  ['西北工业大学 MSVAE',['谢磊']],
  ['西北工业大学 SemBridge',['谢磊']],
  ['上海交大 SemBridge',[]],
  ['西湖大学 Code World Model 2.0',['张驰','蓝振忠']],
  ['西湖大学 Duo',['张驰','蓝振忠']],
  ['浙江大学 ZoomGain',['尹建伟']],
  ['北京大学 RotVLA',['周嘉欢','穆亚东']],
  ['统一世界模型 CrossWAM',[]],
  ['北京大学 CrossWAM',['周嘉欢','穆亚东']],
  ['清华大学 Asynchronous Denoising',['刘华平']],
  ['香港中文大学 Always-On Understanding',['李鸿升']],
  ['香港科技大学 Beyond Answering',['陈隆']],
  ['香港中文大学 Beyond Answering',['李鸿升']],
  ['南开大学 WaDi',['程明明']],
  ['南京大学 WaDi',['杨健']],
  ['吉林大学 WaDi',['王亚星']],
  ['WeMM-Embedding-Omni',[]],
  ['清华 Xiaomi-Robotics-U0',['刘华平']],
  ['清华 Xiaomi-Robotics-U1',['刘华平']],
  ['上海交大 GROW',['陈谐']],
  ['复旦 Ego4WAM',['吴祖煊']],
  ['CogWAM',['周三平','王杰']],
  ['北大 DeepSeekMoE',['穗志方']],
  ['HoloBrain-0',[]],
  ['北大 Auxiliary-Loss-Free',['孙栩']],
  ['上海交大 CogWAM',[]],
  ['北京大学 DSpark',['张辉帅','赵东岩']],
  ['北京大学 Conditional Memory',['张辉帅','赵东岩']],
  ['ERNIE-Code',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick();all();

for(const [q,expected] of [
  ['国科大 BridgeVLA',['王亮','谭铁牛','黄岩']],
  ['清华 ERVLA',['刘华平']],
  ['上海交大 BridgeVLA',[]],
  ['Confucius4-R2T2',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for(const [q,expected] of [
  ['上海交大 AHA-WAM',['张伟楠','杨小康','穆尧']],
  ['上海交大 WAVE-0',['张志鹏']],
  ['上海交大 VInO',[]],
  ['小米 Xiaomi-Robotics-1',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for(const [q,expected] of [
  ['西湖大学 latent evolving',['齐国君']],
  ['VGR-Searcher',['左旺孟','张磊']],
  ['上海交大 VGR-Searcher',[]],
  ['HyFF',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

// A lab badge is for display, not evidence that every report is about InternLM.
get('clear').onclick();
search.value='上海交大 InternLM MatVerse'; search.oninput();
assert.deepEqual(renderedNames(), [], 'MatVerse must not match InternLM by its publisher badge');
get('clear').onclick();
search.value='上海交大 MatVerse'; search.oninput();
assert.deepEqual(renderedNames().sort(), ['俞凯','陈露'].sort());
assert.ok(tbody.children[0].children[1].children[0].children[1].children
  .some(n=>n.title.startsWith('厂商代表模型：InternLM')), 'the displayed representative badge is still available');
get('clear').onclick();
search.value='上海交大';
vendor.value='上海人工智能实验室'; vendor.onchange();
assert.deepEqual(renderedNames().sort(), Array.from(facts).filter(t=>t.org==='上海交通大学'
  && t.evidence.some(e=>e.vendor==='上海人工智能实验室')).map(t=>t.name).sort(),
  'the Shanghai AI Lab vendor filter remains a distinct operation');
get('clear').onclick(); all();

for(const [q,expected] of [
  ['南京大学 KAT-V1',['刘佳恒']],
  ['HiPO',['刘佳恒','张煜群','张兆翔']],
  ['Xing-Audio DialectASR',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for(const [q,expected] of [
  ['上海交大 Domino',['张林峰']],
  ['MotionControl',['吴志勇']],
  ['Xing-Audio4.0-ASR',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();


for(const [q,expected] of [
  ['上海交大 Dasheng AudioGen',['吴梦玥']],
  ['OneReason',['徐君','张岸','王翔','连德富','赵翔宇']],
  ['OmniShotCut',['Zezhou Cheng']],
  ['DreamX-Creator',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();


for(const [q,expected] of [
  ['北航 Meituan-Robotics-0',['刘偲','黄林江']],
  ['BUAA Meituan-Robotics-0',['刘偲','黄林江']],
  ['北京交通大学 Meituan-Robotics-0',[]],
  ['Foley-Omni',['王帅','秦颖']],
  ['AnyTalker',['秦颖','李环','罗文寒']],
  ['LongCat-AudioDiT2',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();


for(const [q,expected] of [
  ['Spark-TTS',['陈谐','谢磊','郭毅可','雪巍']],
  ['上交 Spark-TTS',['陈谐']],
  ['Keye-VL-2.0',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();


for(const [q,expected] of [
  ['IndexCache',['唐杰','李涓子']],
  ['PixArt',['卢湖川','罗平','郭天佑']],
  ['香港科技大学 PixArt',['郭天佑']],
  ['VideoTemp-o3',['刘萌','尉寅玮','宋雪萌']],
  ['Thyme',['傅朝友','王亮','张彰']],
  ['华东师范大学 LightGTS',['郭晨娟','杨彬','树扬']],
  ['哈尔滨工业大学 Xing4',['白雪峰','陈科海','户保田','李东方','覃立波','张民']],
  ['Spark-Audio 1.0',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for(const [q,expected] of [
  ['上海交大 PRTS',['张伟楠']],
  ['浙江大学 SMART',['朱世强']],
  ['TimeChat-Online',['孙栩','孔令鹏','刘琦']],
  ['R1-Reward',['傅朝友','王亮','张彰']],
  ['北大 R1-Reward',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for(const [q,expected] of [
  ['AmphionLive',['武执政']],
  ['上交 Zooming without Zooming v2',['黄维然','张倬胜','孔令和']],
  ['复旦 AssemLM',['姜育刚']],
  ['LingSante-3.1-flash',[]],
  ['Realtime-Venus',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for(const [q,expected] of [
  ['AssemLM',['姜育刚','邱爽','许华哲']],
  ['清华 AssemLM',['许华哲']],
  ['香港城市大学 AssemLM',['邱爽']],
  ['Qwen-Audio-3.1-Captioner',[]],
  ['Unlimited OCR Works 2',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for(const [q,expected] of [
  ['小鹏 GroundingPI',['罗平']],
  ['小鹏 CodingDINO',['罗平','李昊昂']],
  ['ZoomLynx',['罗平','李昊昂']],
  ['内蒙古大学 Eureka-Audio',['刘瑞']],
  ['小鹏 Eureka-Audio',[]],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for(const [q,expected] of [
  ['Uni3R',['刘文予','王兴刚','Eunbyung Park']],
  ['NoDrift3R',['Eunbyung Park']],
  ['地平线 LoFT',['张鼎文']],
  ['腾讯 Looking Ahead',['王利民']],
  ['腾讯 WorldMirror',['袁奕萱','罗亚威']],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for(const [q,expected] of [
  ['腾讯 HunyuanWorld-Voyager',['左旺孟','Rynson W. H. Lau']],
  ['HY-WorldPlay',['张军','王云红']],
  ['腾讯 Multics',['刘希慧']],
  ['快手 CoTyle',['康国梁']],
]){
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for (const [q, expected] of [
  ['腾讯 GAE-D64-1B',['刘缘','杨世杰']],
  ['腾讯 RollingForcing',['Shijian Lu']],
  ['腾讯 WorldCompass',['赵恒爽','赵洲']],
  ['快手 LPM',['王斌']],
  ['WorldCrafter',[]],
  ['Ming-UniAudio',[]],
]) {
  get('clear').onclick(); search.value=q; search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for (const [q, expected] of [
  ['上海交大 ZwZ-8B',['黄维然','张倬胜','孔令和']],
  ['Ming-VideoMAR',['赵峰']],
  ['Ming-Flash-Omni',[]],
  ['LongCat-2.5',[]],
]) {
  get('clear').onclick(); search.value=q; search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for (const [q, expected] of [
  ['达摩院 Lumos-1',['杨易']],
  ['阿里巴巴 LumosX',['刘勇']],
  ['Lumos-Nexus',[]],
]) {
  get('clear').onclick(); search.value=q; search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for (const [q, expected] of [
  ['阿里巴巴 RynnUnify',['Shijian Lu','Jianfei Yang','刘成菊','梁小丹']],
  ['RynnBrain 1.1',['Shijian Lu','Jianfei Yang','刘成菊']],
  ['浙江大学 RynnBrain',['张文桥']],
  ['HoloCT',[]],
]) {
  get('clear').onclick(); search.value=q; search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for (const [q, expected] of [
  ['香港中文大学 RynnVLA-Latent',['李钟毓']],
  ['RynnWorld-Latent',['李钟毓']],
  ['RynnVLA-002',['Hao Chen']],
  ['MolinX Neso',[]],
]) {
  get('clear').onclick(); search.value=q; search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

for(const [q, expected] of [
  ['阶跃星辰 NextStep-1',['夏树涛']],
  ['阿里巴巴 RynnValue',['Jianfei Yang','王东林','彭佩玺']],
  ['RynnWorld-Teleop',[]],
  ['RynnEC',[]],
  ['Step 5 Preview',[]],
]){
  get('clear').onclick(); search.value=q; search.oninput();
  assert.deepEqual(renderedNames().sort(),expected.sort(),q);
}
get('clear').onclick(); all();

// Collective-only covers stay out of individual evidence after the score audit.
const teamOnly = new Set(['2609.15818','2602.08794','2611.21072','2611.34575']);
assert.ok(facts.every(t=>t.evidence.every(e=>!teamOnly.has(e.id))));
assert.equal(facts.flatMap(t=>t.evidence).filter(e=>e.id==='2611.05036')
  .reduce((n,e)=>n+e.count,0),48);

const vlaFacts=facts.flatMap(t=>t.evidence.map(e=>[t.name,e])).filter(([,e])=>e.id==='2601.18692'||e.id==='2607.06403');
assert.deepEqual(Array.from(vlaFacts,([name,e])=>[name,e.id,e.count,e.url]),[['李永露','2601.18692',1,'https://arxiv.org/abs/2601.18692v1']]);
assert.ok(facts.every(t=>t.evidence.every(e=>e.id!=='2610.11156')));

assert.ok(facts.every(t=>t.evidence.every(e=>!['2601.20540','2601.21998','2601.17895'].includes(e.id))));

const adaFacts=facts.flatMap(t=>t.evidence.filter(e=>e.id==='2609.32472').map(e=>t.name+'|'+e.count+'|'+e.url));
assert.deepEqual(Array.from(adaFacts).sort(),['刘磊','李斌'].map(n=>n+'|1|https://arxiv.org/abs/2609.32472v1').sort());
assert.ok(facts.every(t=>t.evidence.every(e=>!['2512.06266','2607.22083'].includes(e.id))));

const newAudioIDs=['2609.31525','2603.11661','2508.06098'];
assert.deepEqual(Array.from(facts.flatMap(t=>t.evidence.filter(e=>newAudioIDs.includes(e.id)).map(e=>t.name+'|'+e.id+'|'+e.count))),['陈谐|2609.31525|6','陈谐|2603.11661|4','陈谐|2508.06098|5']);
assert.ok(facts.every(t=>t.evidence.every(e=>!['2406.06992','2602.23765'].includes(e.id))));
const newXLive=facts.flatMap(t=>t.evidence.filter(e=>e.id==='2612.14829').map(e=>t.name+'|'+e.count+'|'+e.vendor));
assert.deepEqual(Array.from(newXLive),['陈谐|1|X-LANCE']);
assert.ok(facts.every(t=>t.evidence.every(e=>!['2506.14731','2608.11804','2508.03983'].includes(e.id))));
const ganderFacts=facts.flatMap(t=>t.evidence.filter(e=>e.id==='2609.08977').map(e=>t.name+'|'+e.count+'|'+e.url));
assert.deepEqual(Array.from(ganderFacts).sort(),['赵洲','沈晓宇'].map(n=>n+'|7|https://arxiv.org/abs/2609.08977v3').sort());
assert.ok(facts.every(t=>t.evidence.every(e=>!['meituan-longcat-2.0','2510.19338'].includes(e.id))));
for (const [q, expectedNames] of [
  ['浙江大学 HAP: Structure-Aware',['况琨','林兰芬','吴飞']],
  ['新加坡国立大学 VINCIE',['蔡达昇']],
]) {
  get('clear').onclick();search.value=q;search.oninput();
  assert.deepEqual(renderedNames().sort(),expectedNames.sort(),q);
}
get('clear').onclick();all();
get('clear').onclick();search.value='香港科技大学（广州） StereoPilot';search.oninput();
assert.deepEqual(renderedNames(),['陈颖聪']);
assert.ok(facts.every(t=>t.evidence.every(e=>e.id!=='2610.12104')));
get('clear').onclick();all();
get('clear').onclick();search.value='香港城市大学 Video-as-Answer';search.oninput();
assert.deepEqual(renderedNames(),['廖菁']);
get('clear').onclick();all();
get('clear').onclick();search.value='香港科技大学 StyleMaster';search.oninput();
assert.deepEqual(renderedNames(),['罗文寒']);
get('clear').onclick();all();
assert.ok(facts.every(t=>t.evidence.every(e=>!['2512.20156','2506.09349'].includes(e.id))));
// Preserve the Dec 27 identity correction without excluding a faculty member
// from every future independently verified report. These holds apply only to
// the exact Tongji faculty record, not the same papers' other verified authors.
const tongjiChenReportHolds=new Map([
  ['2606.27504','identity conflict (ReWorld)'],
  ['2604.04198','unverified identity (DriveVA)'],
  ['2607.05133','unverified identity (UNIVERSE)'],
  ['2604.02190','unverified identity (UniDriveVLA)'],
  ['2511.16518','unverified identity (MiMo-Embodied)'],
  ['2604.18486','team-only byline (OneVL)'],
  ['2512.23421','unverified identity (DriveLaW; separate negative fixture)'],
]);
const anArxivID=id=>id.replace(/^(\d{4}\.\d{4,5})v\d+$/,'$1');
const disputedTongjiEvidence=t=>t.name==='陈广' && t.org==='同济大学'
  ? Array.from(t.evidence,e=>anArxivID(e.id)).filter(id=>tongjiChenReportHolds.has(id))
  : [];
for (const t of facts) {
  const held=disputedTongjiEvidence(t);
  assert.deepEqual(held,[],held.map(id=>id+': '+tongjiChenReportHolds.get(id)).join('; '));
}
// Synthetic fixtures: unrelated evidence may pass the scoped guard; both
// bare and versioned disputed IDs must fail it without censoring other faculty.
const tongjiFixture={name:'陈广',org:'同济大学'};
assert.deepEqual(disputedTongjiEvidence({...tongjiFixture,evidence:[{id:'2612.99999'}]}),[]);
for(const id of tongjiChenReportHolds.keys()){
  assert.deepEqual(disputedTongjiEvidence({...tongjiFixture,evidence:[{id}]}),[id]);
  assert.deepEqual(disputedTongjiEvidence({...tongjiFixture,evidence:[{id:id+'v2'}]}),[id]);
  assert.deepEqual(disputedTongjiEvidence({name:'陈广',org:'其他学校',evidence:[{id:id+'v2'}]}),[]);
  assert.deepEqual(disputedTongjiEvidence({name:'其他教师',org:'同济大学',evidence:[{id:id+'v2'}]}),[]);
}
for(const name of ['刘文予','王兴刚']){
  const record=facts.find(t=>t.name===name && t.org==='华中科技大学');
  assert.ok(record?.evidence.some(e=>anArxivID(e.id)==='2606.27504' && e.count>=2),'Preserve independently verified ReWorld evidence: '+name);
}
assert.ok(facts.every(t=>t.evidence.every(e=>!['2407.05407','2412.10117','2505.17589','2608.11650'].includes(e.id))));
assert.ok(facts.every(t=>t.evidence.every(e=>!['2612.11484','2612.07395','2612.09588','2609.13356','2612.09708'].includes(e.id))));
assert.ok(facts.every(t=>t.evidence.every(e=>!['2612.16864','minimax-m31-flash-20261019'].includes(e.id))));
assert.ok(facts.every(t=>t.evidence.every(e=>!['2611.27365','2612.24780'].includes(e.id))));
let orthus=facts.flatMap(t=>t.evidence.filter(e=>e.id==='2412.00127').map(e=>t.name+'|'+e.count+'|'+e.url));
assert.deepEqual(Array.from(orthus),['邓志杰|1|https://arxiv.org/abs/2412.00127v2']);
assert.ok(facts.every(t=>t.evidence.every(e=>!['2407.03168','ant-ling32-air-20261123'].includes(e.id))));
const t2g=facts.flatMap(t=>t.evidence.filter(e=>e.id==='2601.10332').map(e=>t.name+'|'+e.count+'|'+e.url));
assert.deepEqual(Array.from(t2g).sort(),['俞凯','朱军','邓志杰'].map(t=>t+'|3|https://arxiv.org/abs/2601.10332v1').sort());
const recam=facts.flatMap(t=>t.evidence.filter(e=>e.id==='2503.11647').map(e=>t.name+'|'+e.count+'|'+e.url));
assert.deepEqual(Array.from(recam).sort(),['白翔','刘佐珠','胡浩基'].map(t=>t+'|3|https://arxiv.org/abs/2503.11647v2').sort());
assert.ok(facts.every(t=>t.evidence.every(e=>e.id!=='2402.05783')));
assert.ok(facts.every(t=>t.evidence.every(e=>!['2010.12148','2012.15688','2012.15674','2012.15409','2209.15270','huawei-openpangu-vl-7b'].includes(e.id))));
assert.ok(facts.every(t=>t.evidence.every(e=>!['2006.16934','2107.02137','seed-seeduplex-20260409'].includes(e.id))));
assert.ok(facts.every(t=>t.evidence.every(e=>!['2109.09519','2006.16779','1910.07931','2001.11314','huawei-openpangu-21-pro-20261120'].includes(e.id))));
assert.ok(facts.every(t=>t.evidence.every(e=>!['1904.09223','1907.12412','doubao-seedance-2-6-261215','doubao-seed-2-2-turbo-261215','coze-2-2-turbo-261215'].includes(e.id))));

for(const [query,n] of Object.entries({'Kling KAT-Coder':0,'可灵 KAT-Coder':0,'上海交大 Kling Habibi':0,'快手 KAT-Coder':2,'上海交大 Habibi':2,'Kling MotionControl':1,'可灵 MotionControl':1,'上海交大 AuK':2})){
 get('clear').onclick();search.value=query;search.oninput();
 assert.ok(get('result').textContent.startsWith('显示 '+n+' /'),query);
 if(n===0)assert.equal(tbody.children[0].children[0].textContent,'没有符合条件的教师。');
 if(query.includes('MotionControl')){tbody.children[0].children[1].children[0].children[0].onclick();assert.match(get('detail-list').children[0].children[0].textContent,/Kling-MotionControl/);}
}
for(const query of ['Kling','可灵']){
 get('clear').onclick();search.value=query;search.oninput();
 assert.ok(get('result').textContent.startsWith('显示 '+facts.filter(t=>t.vendors.includes('快手')).length+' /'));
 assert.match(get('result').textContent,/按快手厂商筛选/);
}
get('clear').onclick();all();
