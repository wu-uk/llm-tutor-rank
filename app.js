'use strict';
(() => {
  const d=window.RANK_DATA, u=window.RANK_UPDATE, el=id=>document.getElementById(id);
  const make=(tag,txt,cls)=>{const n=document.createElement(tag); if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n;};
  const ext=(txt,url)=>{try{const p=new URL(url);if(p.protocol!=='https:'||p.username||p.password)return make('span',txt);const a=make('a',txt);a.href=p.href;a.rel='noopener noreferrer';a.target='_blank';return a;}catch{return make('span',txt);}};
  const fmt=n=>new Intl.NumberFormat('zh-CN').format(n);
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
    identity.append(make('strong',t.name),make('span',t.org,'leader-org'));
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
      b.type='button';b.onclick=()=>detail(t);n.append(b,make('span',t.org,'org'));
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
  if(u&&u.checkedAt&&Array.isArray(u.items)){
    const t=new Date(u.checkedAt);
    el('fresh').textContent='上次成功检查：'+new Intl.DateTimeFormat('zh-CN',{dateStyle:'medium',timeStyle:'short',timeZone:'Asia/Shanghai'}).format(t)+'（北京时间）。近 7 天公开来源发现 '+u.items.length+' 条未纳入的主题线索，仅供核查，不参与计分。';
    if(u.items.length){
      el('candidate-panel').hidden=false;
      el('candidates').replaceChildren(...u.items.map(x=>{const li=make('li');li.append(ext(x.title,x.url));return li;}));
    }
  }
})();
