'use strict';
(() => {
  const d=window.RANK_DATA, u=window.RANK_UPDATE, el=id=>document.getElementById(id);
  const make=(tag,txt,cls)=>{const n=document.createElement(tag); if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n;};
  const ext=(txt,url)=>{try{const p=new URL(url);if(p.protocol!=='https:'||p.username||p.password)return make('span',txt);const a=make('a',txt);a.href=p.href;a.rel='noopener noreferrer';a.target='_blank';return a;}catch{return make('span',txt);}};
  const fmt=n=>new Intl.NumberFormat('zh-CN').format(n);

  // Icons identify a listed affiliation or a model named by a scored paper, not endorsement.
  const schools=[
    ['清华大学','清华','https://upload.wikimedia.org/wikipedia/commons/e/ec/Tsinghua_University_Logo.svg'],
    ['浙江大学','浙大','https://www.zju.edu.cn/favicon.ico'],
    ['香港大学','港大','https://www.hku.hk/favicon.ico'],
    ['香港科技大学','港科','https://hkust.edu.hk/favicon.ico'],
    ['香港中文大学','港中大','https://www.cuhk.edu.hk/favicon.ico'],
    ['南京大学','南大','https://www.nju.edu.cn/favicon.ico'],
    ['滑铁卢大学','UW','https://uwaterloo.ca/favicon.ico'],
    ['华盛顿大学','UW','https://www.washington.edu/favicon.ico'],
    ['中国人民大学','人大','https://www.ruc.edu.cn/favicon.ico'],
    ['苏州大学','苏大','https://www.suda.edu.cn/favicon.ico'],
    ['北京大学','北大','https://upload.wikimedia.org/wikipedia/commons/f/f4/Peking_University_seal.svg'],
    ['新加坡国立大学','NUS','https://nus.edu.sg/favicon.ico'],
    ['西北大学（美国）','NU','https://www.northwestern.edu/favicon.ico'],
    ['南开大学','南开','https://www.nankai.edu.cn/favicon.ico'],
    ['国科大','国科大','https://www.ucas.ac.cn/favicon.ico']
  ];
  // One representative model family for each provider present in the ranking.
  const lobe='https://unpkg.com/@lobehub/icons-static-svg@1.94.0/icons/';
  const modelByVendor={
    '智谱':['GLM','GLM',lobe+'chatglm-color.svg'],
    '阿里 Qwen':['Qwen','Qwen',lobe+'qwen-color.svg'],
    '月之暗面':['Kimi','Kimi','https://raw.githubusercontent.com/MoonshotAI/Branding-Guide/main/scenarios/04-k-only/k-only-color.svg'],
    '面壁智能':['MiniCPM','CPM','https://raw.githubusercontent.com/OpenBMB/MiniCPM/main/assets/minicpm_logo.png'],
    '上海人工智能实验室':['InternLM','InternLM',lobe+'internlm-color.svg'],
    '字节跳动':['豆包','豆包',lobe+'doubao-color.svg'],
    'DeepSeek':['DeepSeek','DeepSeek','https://raw.githubusercontent.com/deepseek-ai/awesome-deepseek-integration/main/docs/_logo%20svg/ICON.svg'],
    'MiniMax':['MiniMax','MiniMax',lobe+'minimax-color.svg'],
    '阶跃星辰':['Step','Step',lobe+'stepfun-color.svg'],
    '微软研究院':['Phi','Phi',null],
    'AI2':['OLMo','OLMo',null],
    '腾讯':['混元','混元',lobe+'hunyuan-color.svg']
  };
  function mark(item,kind,description){
    const [name,abbr,url]=item;
    const span=make('span',undefined,'brand-mark-small '+kind+(url?' has-image':''));
    span.title=description;
    span.setAttribute('role','img');span.setAttribute('aria-label',description);
    const short=make('span',abbr,'mark-fallback');short.setAttribute('aria-hidden','true');
    span.append(short);
    if(url){
      const icon=make('img');icon.alt='';icon.width=19;icon.height=19;icon.referrerPolicy='no-referrer';icon.decoding='async';
      icon.onload=()=>{short.hidden=true;};
      icon.onerror=()=>{icon.hidden=true;};
      icon.src=url;span.append(icon);
    }
    return span;
  }
  function brands(t){
    const row=make('span',undefined,'person-marks');
    const affiliation=schools.filter(([n])=>t.org.includes(n));
    for(const item of affiliation)row.append(mark(item,'school-mark','学校：'+item[0]));
    for(const vendor of t.vendors){
      const model=modelByVendor[vendor];
      if(model)row.append(mark(model,'model-mark','厂商代表模型：'+model[0]+'（'+vendor+'）'));
    }
    return row;
  }
  el('snapshot').dateTime=d.asOf;el('snapshot').textContent=d.asOf;
  for(const [n,label] of [[d.counts.teachers,'计分教师'],[d.counts.pairs,'去重师生组合'],[d.counts.scored_papers,'计分论文'],[d.counts.eligible,'纳入论文']]){
    const x=make('div',undefined,'metric');x.append(make('strong',fmt(n)),make('span',label));el('stats').append(x);
  }
  const vendor=el('vendor'),search=el('search'),sort=el('sort');
  for(const v of [...new Set(d.teachers.flatMap(t=>t.vendors))].sort((a,b)=>a.localeCompare(b,'zh-CN'))){
    const o=make('option',v);o.value=v;vendor.append(o);
  }
  function detail(t){
    el('detail-title').textContent=t.name;
    el('detail-meta').textContent=t.org+' · '+t.students+' 位不同学生 · '+t.papers+' 篇计分论文';
    el('detail-source').replaceChildren(ext('查看教职来源 ↗',t.source));
    el('detail-list').replaceChildren(...t.evidence.map(e=>{
      const li=make('li');li.append(ext(e.title,e.url),make('small',[e.vendor,e.date,e.count+' 位已核对学生'].filter(Boolean).join(' · ')));return li;
    }));
    el('detail').showModal();
  }
  const top = d.teachers.slice(0,3);
  const tieCounts = new Map();
  for (const t of d.teachers) tieCounts.set(t.rank,(tieCounts.get(t.rank)||0)+1);
  for (const t of top) {
    const tile=make('button',undefined,'leader'+(t.rank===1?' is-first':''));
    tile.type='button';
    tile.setAttribute('aria-label',t.name+'，第 '+t.rank+' 名，'+t.students+' 位共同署名学生，查看论文');
    const kicker=make('span',undefined,'leader-rank');
    kicker.append(make('span','NO. '+String(t.rank).padStart(2,'0')),make('span',tieCounts.get(t.rank)>1?'并列':'','tie'));
    const identity=make('span',undefined,'leader-identity');
    const head=make('span',undefined,'identity-head leader-head');head.append(make('strong',t.name),brands(t));
    identity.append(head,make('span',t.org,'leader-org'));
    const score=make('span',undefined,'leader-score');
    score.append(make('strong',String(t.students)),make('span','位学生'));
    tile.append(kicker,identity,score,make('span','↗','leader-arrow'));
    tile.onclick=()=>detail(t);
    el('leaders').append(tile);
  }
  const normalize=s=>s.normalize('NFKC').toLocaleLowerCase().trim();
  function render(){
    const terms=normalize(search.value).split(/\s+/).filter(Boolean);
    const ts=d.teachers.filter(t=>(!vendor.value||t.vendors.includes(vendor.value))&&terms.every(q=>normalize([t.name,t.org,...t.vendors].join(' ')).includes(q)));
    const rank=(a,b)=>a.rank-b.rank, gain=t=>t.students-t.baseline;
    const sorter={rank,papers:(a,b)=>b.papers-a.papers||rank(a,b),gain:(a,b)=>gain(b)-gain(a)||rank(a,b),name:(a,b)=>a.name.localeCompare(b.name,'zh-CN')};
    ts.sort(sorter[sort.value]||rank);
    el('result').textContent='显示 '+ts.length+' / '+d.teachers.length+' 位教师'+(vendor.value?' · 保留全榜分数':'');
    const rows=ts.map(t=>{
      const tr=make('tr'),r=make('td'),n=make('td'),pub=make('td'),b=make('button',t.name,'teacher'),tags=make('div',undefined,'tags');
      r.append(make('span',String(t.rank),'badge'+(t.rank<=3?' lead':'')));
      b.type='button';b.onclick=()=>detail(t);const nameLine=make('span',undefined,'identity-head');nameLine.append(b,brands(t));n.append(nameLine,make('span',t.org,'org'));
      tags.append(...t.vendors.map(v=>make('span',v,'tag')));pub.append(tags);
      const delta=gain(t),g=make('td',(delta>0?'+':'')+delta,'num delta');g.append(make('small',' / 基线 '+t.baseline));
      tr.append(r,n,make('td',String(t.students),'num score'),make('td',String(t.papers),'num papers'),g,pub);return tr;
    });
    if(!rows.length){const tr=make('tr'),td=make('td','没有符合条件的教师。');td.colSpan=6;tr.append(td);rows.push(tr);}
    el('rows').replaceChildren(...rows);
  }
  search.oninput=render; vendor.onchange=render; sort.onchange=render;
  el('clear').onclick=()=>{search.value='';vendor.value='';sort.value='rank';render();search.focus();};
  render();
  for(const x of d.coverage){
    const div=make('div',undefined,'cover'),bar=make('span',undefined,'bar'),fill=make('i');bar.title='计分论文 / 纳入论文';fill.style.width=(100*x.scored/x.eligible)+'%';bar.append(fill);
    div.append(make('strong',x.vendor),make('small',x.scored+' / '+x.eligible),bar);el('vendors').append(div);
  }
  const officialSources=[
    ['小米 MiMo',[
      ['官方更新日志','https://mimo.mi.com/docs/updates/model'],
      ['MiMo-V2.5 开源公告','https://mimo.mi.com/docs/en-US/news/latest/v2.5-open-sourced'],
      ['MiMo-V2.6 模型卡合集','https://huggingface.co/collections/XiaomiMiMo/mimo-v26'],
      ['MiMo-V2-Flash 技术资料','https://github.com/XiaomiMiMo/MiMo-V2-Flash']]],
    ['腾讯混元',[
      ['Hy3 官方发布','https://www.tencent.com/en-us/articles/2202386.html'],
      ['Hy3 官方仓库','https://github.com/Tencent-Hunyuan/Hy3'],
      ['Hunyuan-A13B 技术报告','https://arxiv.org/abs/2609.27284'],
      ['HunyuanOCR 模型卡','https://huggingface.co/tencent/HunyuanOCR']]],
    ['百度文心 ERNIE',[
      ['ERNIE 5.0 技术报告','https://arxiv.org/abs/2602.04705'],
      ['ERNIE 4.5 模型卡','https://huggingface.co/baidu/ERNIE-4.5-300B-A47B-Paddle']]],
    ['华为 openPangu',[
      ['昇腾官方开源社区','https://gitcode.com/ascend-tribe'],
      ['openPangu 模型卡','https://huggingface.co/openpangu/openPangu-Embedded-1B-V1.1']]],
    ['快手 KAT',[
      ['KAT-Coder 技术报告','https://arxiv.org/abs/2603.27703'],
      ['KAT-Coder-V2.5-Dev 模型卡','https://huggingface.co/Kwaipilot/KAT-Coder-V2.5-Dev']]],
    ['美团 LongCat',[
      ['LongCat-2.0 官方博客','https://tech.meituan.com/2026/07/12/LongCat-2.0-Open-source.html'],
      ['LongCat-2.0 官方仓库','https://github.com/meituan-longcat/longcat-2.0'],
      ['LongCat 模型卡目录','https://huggingface.co/meituan-longcat']]],
    ['蚂蚁 inclusionAI',[
      ['Ling-V2 官方仓库','https://github.com/inclusionAI/Ling-V2'],
      ['Ring-V2 官方仓库','https://github.com/inclusionAI/Ring-V2'],
      ['Ring-flash-2.0 模型卡','https://huggingface.co/inclusionAI/Ring-flash-2.0']]]
  ];
  el('official-list').append(...officialSources.map(([name,links])=>{
    const box=make('article'), ul=make('ul');box.append(make('h3',name),ul);
    for(const [label,url] of links){const li=make('li');li.append(ext(label,url));ul.append(li);}
    return box;
  }));
  if(u&&Array.isArray(u.modelCards)){
    const missed=Array.isArray(u.modelSourceFailures)?u.modelSourceFailures.length:0;
    el('model-feed-status').textContent='本轮检查 '+(u.modelSources-missed)+' / '+u.modelSources+' 家官方账号，展示近 45 天登记的模型卡（每家最多 2 项）。这些记录不计分。'+(u.modelCards.length?'':' 暂无符合筛选的模型卡。');
    el('model-feed').append(...u.modelCards.map(x=>{const li=make('li');li.append(ext(x.title,x.url),make('small',x.vendor+' · '+x.date));return li;}));
  }
  if(u&&u.checkedAt&&Array.isArray(u.items)){
    const t=new Date(u.checkedAt);
    el('fresh').textContent='上次成功检查：'+new Intl.DateTimeFormat('zh-CN',{dateStyle:'medium',timeStyle:'short',timeZone:'Asia/Shanghai'}).format(t)+'（北京时间）。近 7 天公开来源发现 '+u.items.length+' 条未纳入的主题线索，仅供核查，不参与计分。';
    if(u.items.length){
      el('candidate-panel').hidden=false;
      el('candidates').replaceChildren(...u.items.map(x=>{const li=make('li');li.append(ext(x.title,x.url));return li;}));
    }
  }
})();
