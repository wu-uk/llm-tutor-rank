'use strict';
(() => {
  const d=window.RANK_DATA, el=id=>document.getElementById(id);
  const make=(tag,txt,cls)=>{const n=document.createElement(tag); if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n;};
  const ext=(txt,url)=>{try{const p=new URL(url);if(p.protocol!=='https:'||p.username||p.password)return make('span',txt);const a=make('a',txt);a.href=p.href;a.rel='noopener noreferrer';a.target='_blank';return a;}catch{return make('span',txt);}};
  const fmt=n=>new Intl.NumberFormat('zh-CN').format(n);

  // Marks identify institutions and provider model families, not authorship or endorsement.
  const schools=[
    ['清华大学','清华','https://upload.wikimedia.org/wikipedia/commons/e/ec/Tsinghua_University_Logo.svg'],
    ['浙江大学','浙大','https://www.zju.edu.cn/_upload/article/images/c3/98/1fb1d281492eb477a098ef7a2901/05966b26-ab45-470d-94c1-99b1e02d12f4.png'],
    ['香港大学','港大','https://www.hku.hk/adobe/dynamicmedia/deliver/dm-aid--afc8d43c-587a-43f0-b93c-26f8bd397e0e/logo-hku.svg.webp?preferwebp=true&width=208'],
    ['香港科技大学（广州）','港科广',null],
    ['上海科技大学','上科大',null],
    ['香港科技大学','港科','https://hkust.edu.hk/sites/default/files/2024-03/HKUST_logo_1.svg'],
    ['香港中文大学','港中大','https://www.cpr.cuhk.edu.hk/wp-content/uploads/logoR_CUHK-1.png'],
    ['南京大学','南大','https://dawww.nju.edu.cn/__local/8/D1/36/80BA42FDEAF0EFC33128F2704AE_A8B786CF_3D81E.jpg'],
    ['滑铁卢大学','UW','https://uwaterloo.ca/brand/sites/ca.brand/files/universityofwaterloo_logo_vert_rgb.png'],
    ['华盛顿大学','UW','https://cdn.uw.edu/wp-content/uploads/sites/230/2023/11/02134808/W-Logo_Purple_Hex.png'],
    ['中国人民大学','人大','https://cdn.urongda.com/images/normal/medium/renmin-university-of-china-logo-1024px.png'],
    ['苏州大学','苏大','https://cdn.urongda.com/images/normal/medium/soochow-university-logo-1024px.png'],
    ['北京大学','北大','https://upload.wikimedia.org/wikipedia/commons/f/f4/Peking_University_seal.svg'],
    ['复旦大学','复旦',null],
    ['南洋理工大学','NTU',null],
    ['新加坡国立大学','NUS','https://www.nus.edu.sg/images/default-source/base/logo.png'],
    ['西北大学（美国）','NU',null],
    ['上海交通大学','上交','https://vi.sjtu.edu.cn/uploads/files/caf2f5045c47308250fab3812dfe2003-6896b91594f238b24e67696224948251.png'],
    ['南开大学','南开','https://www.nankai.edu.cn/_upload/article/images/77/1f/a7852bfa49c3bdea0f4564630e66/c658ec37-5315-4c7c-b5d5-aee3e3e570d3.jpg'],
    ['中国科学院大学','国科大','https://thumb.wikimedia.org/wikipedia/commons/thumb/d/de/Seal_of_the_Chinese_Academy_of_Sciences.png/330px-Seal_of_the_Chinese_Academy_of_Sciences.png','沿用中国科学院院徽']
  ];
  // One representative model family for each provider present in the ranking.
  const lobe='https://unpkg.com/@lobehub/icons-static-svg@1.94.0/icons/';
  const modelByVendor={
    '智谱':['GLM','GLM','https://zcode.z.ai/favicon-192x192.png?v=20260707-transparent','官方 ZCode 标志'],
    '阿里 Qwen':['Qwen','Qwen',lobe+'qwen-color.svg'],
    '月之暗面':['Kimi','Kimi','https://raw.githubusercontent.com/MoonshotAI/Branding-Guide/main/scenarios/04-k-only/k-only-light.svg'],
    '面壁智能':['MiniCPM','CPM','https://raw.githubusercontent.com/OpenBMB/MiniCPM/main/assets/minicpm_logo.png'],
    '上海人工智能实验室':['InternLM','InternLM',lobe+'internlm-color.svg'],
    '字节跳动':['豆包','豆包',lobe+'doubao-color.svg'],
    'DeepSeek':['DeepSeek','DeepSeek','https://raw.githubusercontent.com/deepseek-ai/awesome-deepseek-integration/main/docs/_logo%20svg/ICON.svg'],
    'MiniMax':['MiniMax','MiniMax',lobe+'minimax-color.svg'],
    '阶跃星辰':['Step','Step',lobe+'stepfun-color.svg'],
    '微软研究院':['Phi','Phi',null],
    'AI2':['OLMo','OLMo',null],
    '腾讯':['混元','混元',lobe+'hunyuan-color.svg'],
    '小米':['MiMo','MiMo','https://i02.appmifile.com/i18n/scm/favicon.png','小米标志'],
    '百度':['文心','文心',null],
    '快手':['可灵','可灵',null],
    '美团':['LongCat','LongCat',null],
    '京东':['JoyAI','JoyAI',null],
    '蚂蚁 inclusionAI':['Ling/Ring','Ling/Ring',null],
    '蚂蚁 CodeFuse':['CodeFuse','CodeFuse',null],
    'VUI Labs':['Luna-TTS','Luna-TTS',null],
    '模思智能':['MOVA','MOVA',null],
    '小红书':['dots.tts','dots',null],
    '思必驰':['ChemDFM','ChemDFM',null],
    '生数科技':['Vidu','Vidu',null],
    '高德':['ABot','ABot',null],
    '米哈游':['米哈游','米哈游',null],
    'NVIDIA':['NVIDIA','NVIDIA',null]
  };
  function mark(item,kind,description){
    const [name,abbr,url,imageLabel]=item;
    const span=make('span',undefined,'brand-mark-small '+kind+(url?' has-image':''));
    span.title=description+(imageLabel?' · '+imageLabel:'');
    span.setAttribute('role','img');span.setAttribute('aria-label',description);
    const short=make('span',abbr,'mark-fallback');short.setAttribute('aria-hidden','true');
    span.append(short);
    if(url){
      const icon=make('img');icon.alt='';icon.width=36;icon.height=36;icon.referrerPolicy='no-referrer';icon.decoding='async';icon.hidden=true;
      icon.onload=()=>{
        if(icon.naturalWidth<12||icon.naturalHeight<12){icon.hidden=true;return;}
        if(icon.naturalWidth>icon.naturalHeight*1.7)span.className+=' mark-wide';
        icon.hidden=false;short.hidden=true;
      };
      icon.onerror=()=>{icon.hidden=true;short.hidden=false;};
      icon.src=url;span.append(icon);
    }
    return span;
  }
  function brands(t){
    const row=make('span',undefined,'person-marks');
    const affiliation=schools.filter(([n])=>t.org.includes(n)||(n==='中国科学院大学'&&t.org.includes('国科大')))
      .filter(([n],_,matches)=>!matches.some(([other])=>other!==n&&other.startsWith(n+'（')));
    const schoolVariants={
      '中国科学院大学':' ucas-mark',
      '浙江大学':' zju-mark',
      '香港大学':' hku-mark',
      '香港科技大学':' hkust-mark',
      '香港中文大学':' cuhk-mark',
      '新加坡国立大学':' nus-mark'
    };
    for(const item of affiliation)row.append(mark(item,'school-mark'+(schoolVariants[item[0]]||''),'学校：'+item[0]));
    for(const vendor of t.vendors){
      const geoOnly=vendor==='字节跳动'&&t.evidence.filter(e=>e.vendor===vendor).every(e=>e.id==='2610.36022');
      const model=geoOnly?['GeoUG','GeoUG',null,'Seed 与高校联合项目']:modelByVendor[vendor];
      if(model)row.append(mark(model,'model-mark','厂商代表模型：'+model[0]+'（'+vendor+'）'));
    }
    return row;
  }
  const clock=el('calendar-clock'), date=el('calendar-date'), weekday=el('calendar-weekday');
  if(clock?.tagName==='TIME'&&date&&weekday){
    const beijing=new Intl.DateTimeFormat('zh-CN',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit',weekday:'long',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'});
    function tick(){
      const p=Object.fromEntries(beijing.formatToParts(new Date()).map(({type,value})=>[type,value]));
      date.dateTime=p.year+'-'+p.month+'-'+p.day;
      date.textContent=p.year+' / '+p.month+' / '+p.day;
      const tm=p.hour+':'+p.minute+':'+p.second;
      clock.textContent=tm;clock.dateTime=tm;weekday.textContent=p.weekday;
    }
    tick();setInterval(tick,250);
  }
  const submission=el('submission-form');
  if(submission&&submission.elements)submission.addEventListener('submit',event=>{
    const fields=['name','school','vendor','evidence'].map(field=>el('submission-'+field));
    const values=fields.map(field=>field.value.trim());
    const invalid=fields.slice(0,3).find((field,i)=>!values[i]);
    if(invalid){event.preventDefault();invalid.setCustomValidity('请填写此项');invalid.reportValidity();invalid.addEventListener('input',()=>invalid.setCustomValidity(''),{once:true});return;}
    const [name,school,vendor,evidence]=values;
    if(evidence&&!/^https?:\/\//i.test(evidence)){
      event.preventDefault();fields[3].setCustomValidity('请输入 http 或 https 开头的公开链接');fields[3].reportValidity();
      fields[3].addEventListener('input',()=>fields[3].setCustomValidity(''),{once:true});return;
    }
    submission.elements.namedItem('title').value='[榜单投稿] '+name+' · '+school;
    const escape=value=>value.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/@/g,'&#64;');
    submission.elements.namedItem('body').value=[
      '<!-- llm-tutor-rank-submission -->','### 导师姓名',escape(name),'','### 学校',escape(school),'','### 模型厂商',escape(vendor),'',
      '### 公开论文 / 证明链接',evidence||'（请补充可公开核验的来源）','','### 证明截图',
      '<!-- 在此粘贴或上传截图；内容公开，请勿附个人隐私或未公开材料。 -->'
    ].join('\n');
  });
  const contributionLink=el('contribute-link');
  if(contributionLink)contributionLink.onclick=()=>{el('contribute').open=true;};
  const vendor=el('vendor'),search=el('search');
  for(const v of [...new Set(d.teachers.flatMap(t=>t.vendors))].sort((a,b)=>a.localeCompare(b,'zh-CN'))){
    const o=make('option',v);o.value=v;vendor.append(o);
  }
  function detail(t,matching){
    const selected=new Set(matching);
    const ordered=[...matching,...t.evidence.filter(e=>!selected.has(e))];
    el('detail-title').textContent=t.name;
    el('detail-meta').textContent=t.org+' · '+t.students+' 位共同署名学生 · '+t.papers+' 篇相关论文';
    el('detail-source').replaceChildren(ext('查看教职来源 ↗',t.source));
    el('detail-list').replaceChildren(...ordered.map(e=>{
      const li=make('li');li.append(ext(e.title,e.url),make('small',[e.vendor,e.date,e.count+' 位共同署名学生'].filter(Boolean).join(' · ')));return li;
    }));
    el('detail').showModal();
  }
  const normalize=s=>s.normalize('NFKC').toLocaleLowerCase().trim();
  const evidenceAliases={'2507.08801':'达摩院 DAMO Lumos-1','2603.20192':'达摩院 DAMO LumosX','2602.11858':'ZwZ-8B ZoomBench 初代','2506.14168':'Ming-VideoMAR','2609.24981':'GAE-D64-1B','2509.25161':'RollingForcing','2607.13460':'Large Preprocessing Model 视频修复','2511.10555':'CoTyle Kolors 可图','2506.04225':'HunyuanWorld-Voyager','2512.14614':'HY-World 1.5 HY-WorldPlay','2612.12494':'LoFT','2510.10726':'WorldMirror HunyuanWorld-Mirror 腾讯混元','2609.23153':'SparkWan Wan2.1 万相','2609.06712':'SparkWan 万相','2609.14725':'SparkWan 万相','2606.03784':'ERVLA','2602.19710':'PoseVLA','2504.10485':'Nexus','2610.37662':'FVQ','2611.13004':'G-STAR','2602.22801':'HDP Hyper Diffusion Planner','2506.09800':'R2SE','2609.22068':'MiMo','2606.30406':'MiMo','2302.14042':'KAD','2611.34575':'Sage-Med-Preview','2510.23691':'Game-TARS ByteDance Seed','2511.08892':'Lumine ByteDance Seed','2611.18397':'Gamer miHoYo','2610.28698':'GameScaling miHoYo','2509.02544':'UI-TARS-2 UITARS ByteDance Seed','2605.10819':'ALAM ABot Amap','2611.37090':'FantasyEvo ABot-World-0.5 Amap','2507.12898':'Vidar Shengshu','2608.30237':'Motus2 Shengshu','2610.36022':'GeoUG ByteDance Seed','2607.00678':'ABot-M0.5 Amap','2602.11236':'ABot-M0 Amap','2603.23376':'ABot-PhysWorld Amap','2607.28993':'ST-WAM Amap','2405.04233':'Vidu Shengshu','2512.13030':'Motus Shengshu','2604.27792':'MotuBrain Shengshu','2606.25473':'Causal-rCM Cosmos3','2512.16093':'TurboDiffusion Vidu','2606.19271':'TurboServe Vidu','2607.03118':'Vidu S1 Shengshu','2609.11638':'Vidu S2 Shengshu','2510.08377':'UniVideo','2512.11749':'SVG-T2I','2609.38597':'PixelUMM','2401.14818':'ChemDFM AISpeech','2603.25746':'ShotStream','2605.29948':'HoliTok','2612.03383':'D²RO D2RO PaddleOCR','2512.25066':'X-Dub','2512.07831':'UnityVideo','2608.11593':'Luna-TTS 宇生月伴','2602.08794':'MOVA OpenMOSS MOSI','2603.18090':'MOSS-TTS OpenMOSS','2606.01802':'MOSS-Audio OpenMOSS','2511.15848':'Step-Audio-R1','2608.02673':'dots.tts.edit RedNote','2606.07639':'MOSS-Video-Preview OpenMOSS','2608.15045':'MOSS-VL OpenMOSS','2601.01554':'MOSS-Transcribe-Diarize OpenMOSS'};
  const schoolTokens=new Map([
    ['浙大','浙江大学'],['zju','浙江大学'],
    ['南大','南京大学'],['nju','南京大学'],
    ['华科','华中科技大学'],['华科大','华中科技大学'],['hust','华中科技大学'],
    ['北邮','北京邮电大学'],['bupt','北京邮电大学'],
  ]);
  const schoolAliases=org=>org.includes('上海交通大学')?'上海交大 上交 SJTU':org==='北京航空航天大学'?'北航 BUAA':org==='北京大学'?'北大 PKU':org==='香港中文大学'?'港中大 港中文 CUHK':/中国科学院大学|国科大/.test(org)?'国科大 中国科学院大学 UCAS':'';
  function render(){
    const terms=normalize(search.value).split(/\s+/).filter(Boolean);
    const selectedVendor=vendor.value;
    const ts=d.teachers.flatMap(t=>{
      const identity=normalize([t.name,t.org,schoolAliases(t.org)].join(' '));
      const affiliations=normalize(t.org).split('/').map(part=>part.trim());
      const matching=t.evidence.filter(e=>{
        if(selectedVendor&&e.vendor!==selectedVendor)return false;
        // These providers cover distinct families; their badge labels are not paper aliases.
        const badgeAlias=['小米','微软研究院','上海人工智能实验室','快手'].includes(e.vendor)?'':(modelByVendor[e.vendor]?.[0]||'');
        const paper=normalize([e.title,evidenceAliases[e.id]||'',e.vendor,badgeAlias].join(' '));
        return terms.every(q=>{
          const school=schoolTokens.get(q);
          if(school)return affiliations.includes(normalize(school));
          if(q==='kling'||q==='可灵')return e.vendor==='快手'&&(terms.length===1||/kling|可灵/.test(normalize([e.title,evidenceAliases[e.id]||''].join(' '))));
          return q==='ling'||q==='ring'?e.vendor==='蚂蚁 inclusionAI':identity.includes(q)||paper.includes(q);
        });
      });
      return matching.length?[[t,matching]]:[];
    });
    ts.sort(([a],[b])=>a.rank-b.rank);
    el('result').textContent='显示 '+ts.length+' / '+d.teachers.length+' 位教师'+(terms.length===1&&['kling','可灵'].includes(terms[0])?' · 按快手厂商筛选':'')+((terms.length||selectedVendor)?' · 名次、学生数、论文数为全站统计':'');
    const rows=ts.map(([t,matching])=>{
      const tr=make('tr'),r=make('td'),n=make('td'),pub=make('td'),b=make('button',t.name,'teacher'),tags=make('div',undefined,'tags');
      r.append(make('span',String(t.rank),'badge'+(t.rank<=3?' lead':'')));
      b.type='button';b.onclick=()=>detail(t,matching);const nameLine=make('span',undefined,'identity-head');nameLine.append(b,brands(t));n.append(nameLine,make('span',t.org,'org'));
      tags.append(...t.vendors.map(v=>make('span',v,'tag')));pub.append(tags);
      tr.append(r,n,make('td',String(t.students),'num score'),make('td',String(t.papers),'num papers'),pub);return tr;
    });
    if(!rows.length){const tr=make('tr'),td=make('td','没有符合条件的教师。');td.colSpan=5;tr.append(td);rows.push(tr);}
    el('rows').replaceChildren(...rows);
  }
  search.oninput=render; vendor.onchange=render;
  el('clear').onclick=()=>{search.value='';vendor.value='';render();search.focus();};
  render();
})();


