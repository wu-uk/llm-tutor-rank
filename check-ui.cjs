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
run('rank-data.js'); run('update-data.js'); document.getElementById('sort').value='rank'; run('app.js');
const get=document.getElementById.bind(document), tbody=get('rows'),search=get('search'),sort=get('sort'),vendor=get('vendor');
assert.equal(tbody.children.length,48);
assert.equal(get("leaders").children.length,3);
assert.equal(tbody.children[0].children[0].children[0].textContent,'1');
assert.equal(tbody.children[1].children[0].children[0].textContent,'1');
search.value='唐杰';search.oninput();assert.equal(tbody.children.length,1);
const head=tbody.children[0].children[1].children[0];const t=head.children[0];assert.ok(head.children[1].children.some(n=>n.title==='学校：清华大学'));assert.ok(head.children[1].children.some(n=>n.title.startsWith('厂商代表模型：GLM')&&n.children.some(x=>x.src?.startsWith('https://zcode.z.ai/'))));assert.equal(t.textContent,'唐杰');t.onclick();
assert.equal(get('detail').open,true);assert.equal(get('detail-title').textContent,'唐杰');assert.ok(get('detail-list').children.length>0);
get('clear').onclick();assert.equal(tbody.children.length,48);
assert.equal(get("leaders").children.length,3);
sort.value='papers';sort.onchange();const papers=tbody.children.map(tr=>+tr.children[3].textContent);
assert.ok(papers.every((x,i)=>!i||papers[i-1]>=x));
vendor.value='DeepSeek';vendor.onchange();assert.ok(tbody.children.length<48);
assert.ok(tbody.children.every(tr=>tr.children[5].children[0].children.some(x=>x.textContent==='DeepSeek')));
vendor.value='腾讯';vendor.onchange();assert.equal(tbody.children.length,2);
assert.ok(tbody.children.every(tr=>tr.children[1].children[0].children[1].children.some(n=>n.title==='厂商代表模型：混元（腾讯）')));
search.value='no-match-1367';search.oninput();assert.match(tbody.children[0].children[0].textContent,/没有/);
console.log('Render, ties, search, sort, vendor, reset, empty results, and evidence dialog passed');
