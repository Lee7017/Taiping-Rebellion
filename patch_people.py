from pathlib import Path
p=Path(__file__).parent
f=p/'index.html';s=f.read_text().replace('v3.2','v3.3').replace('V3.2','V3.3');s=s.replace('<div class="status">','<div class="person-controls"><label>模式 <select id="viewMode" aria-label="浏览模式"><option value="all">全景纪事</option><option value="people">人物志</option></select></label><label id="personFilterWrap" hidden>人物 <select id="personFilter" aria-label="选择历史人物"></select></label></div><div class="status">',1);s=s.replace('<label>前因<textarea','<label>人物志关联（多个姓名用逗号或顿号分隔；非人物事迹留空）<input id="edPeople" placeholder="如 李秀成、陈玉成、李续宾"></label><label>前因<textarea',1);s=s.replace('<h3>修改与备份</h3>','<h3>人物志</h3><p>在顶部切换人物志，地图、时间轴及事件库仅展示有明确人物事迹的记录。可选全部人物或单个姓名。战争将帅可多人共享同一事件；制度政策不因提及姓名自动纳入。编辑事件可维护人物名单。未确认参与者的战事暂留全景模式。导入旧版备份仅对正文未变且没有人物字段的原有记录补入人物关联；已有字段不覆盖。</p><h3>修改与备份</h3>');f.write_text(s)
f=p/'app.js';s=f.read_text();s=s.replace("storeKey='shanhe-atlas-v31'","storeKey='shanhe-atlas-v31'")
# normalization can execute before other declarations and preserves user custom values.
s=s.replace('validate(parsed);data=parsed','migratePeople(parsed);validate(parsed);data=parsed',1)
s=s.replace('let offsetX=','let viewMode="all",personFilter="";\nlet offsetX=',1)
s=s.replace("id.startsWith('R2_');","id.startsWith('R2_')||id.startsWith('QG_');",1)
s=s.replace('function matching(){return data.events.filter(e=>!filters.size||filters.has(e.threadId))}', '''function migratePeople(v){for(const e of v.events){if(e.personNames===undefined){const o=original.events.find(x=>x.id===e.id);const same=o&&['title','before','event','after'].every(k=>e[k]===o[k]);e.personNames=same?clone(o.personNames||[]):[];if(same&&o.personReferences){e.personReferences=clone(o.personReferences);for(const r of e.personReferences){if(!v.sources[r.sourceId])v.sources[r.sourceId]=clone(original.sources[r.sourceId]);if(!e.sources.includes(r.sourceId))e.sources.push(r.sourceId)}}}}return v}
function inMode(e){return viewMode==='all'||((e.personNames||[]).length>0&&(!personFilter||e.personNames.includes(personFilter)))}
function matching(){return data.events.filter(e=>inMode(e)&&(!filters.size||filters.has(e.threadId)))}
function syncPeople(){let names=[...new Set(data.events.flatMap(e=>e.personNames||[]))].sort((a,b)=>a.localeCompare(b,'zh-Hans-CN'));if(personFilter&&!names.includes(personFilter))personFilter='';const sel=$('personFilter');let key=JSON.stringify(names);if(sel.dataset.key!==key){sel.innerHTML='<option value="">全部人物</option>'+names.map(n=>`<option value="${esc(n)}">${esc(n)}</option>`).join('');sel.dataset.key=key}sel.value=personFilter;$('viewMode').value=viewMode;$('personFilterWrap').hidden=viewMode!=='people';$('searchBtn').textContent=viewMode==='people'?'⌕ 人物事件':'⌕ 全部事件'}
function changeMode(mode,name=''){setPlaying(false);viewMode=mode;personFilter=name;selected=null;yearSelected=false;filters.clear();render();if($('library').open)renderLibrary()}
$('viewMode').onchange=e=>changeMode(e.target.value);$('personFilter').onchange=e=>changeMode('people',e.target.value);''')
s=s.replace('if(!e)return;setPlaying(false);if(jump){','if(!e)return;setPlaying(false);if(jump&&!inMode(e)){if(viewMode===\'people\'&&(e.personNames||[]).length)personFilter="";else {viewMode="all";personFilter=""}}if(jump){',1)
s=s.replace('function render(){let m=','function render(){syncPeople();let m=',1)
s=s.replace('let related=data.events.filter(v=>v.threadId===e.threadId)','let related=data.events.filter(v=>inMode(v)&&v.threadId===e.threadId)',1)
s=s.replace('if(v&&!links.some','if(v&&inMode(v)&&!links.some',1)
s=s.replace('${sourceUI.detail(e)}','${(e.personNames||[]).length?`<div class="scene person-scene"><h3>相关人物</h3><div class="person-chips">${e.personNames.map(n=>`<button data-person="${esc(n)}">${esc(n)}</button>`).join(\'\')}</div><small>点击姓名查看其全部已收录事迹；并非完整参与者名单。</small></div>`:\'\'}${sourceUI.detail(e)}',1)
s=s.replace("sourceUI.bindDetail($('detail'));","sourceUI.bindDetail($('detail'));$('detail').querySelectorAll('[data-person]').forEach(b=>b.onclick=()=>changeMode('people',b.dataset.person));",1)
s=s.replace("const key=[...filters].sort().join('\\u0001');","const key=JSON.stringify([viewMode,personFilter,[...filters].sort()]);",1)
s=s.replace('let list=data.events.filter(v=>v.threadId===e.threadId','let list=data.events.filter(v=>inMode(v)&&v.threadId===e.threadId',1)
s=s.replace('arr=data.events.filter(e=>(!t||','arr=data.events.filter(e=>inMode(e)&&(!t||',1)
s=s.replace('e.time.originalText,data.places[e.placeId].name','e.time.originalText,...(e.personNames||[]),data.places[e.placeId].name',1)
s=s.replace('${esc(sourceUI.status(e))}</small>','${esc(sourceUI.status(e))}${e.personNames?.length?\' · \'+esc(e.personNames.join(\'、\')):\'\'}</small>',1)
s=s.replace("$('edBefore').value=e?.before||'';","$('edPeople').value=(e?.personNames||[]).join('、');$('edBefore').value=e?.before||'';",1)
s=s.replace("title:$('edTitle').value.trim(),before:","title:$('edTitle').value.trim(),personNames:[...new Set($('edPeople').value.split(/[、,，;；\\n]+/).map(n=>n.trim()).filter(Boolean))],before:",1)
s=s.replace("T.validateTime(e.time);ids.add(e.id)","if(e.personNames!==undefined&&(!Array.isArray(e.personNames)||!e.personNames.every(n=>typeof n==='string'&&n.trim())))throw Error('人物关联格式错误：'+e.id);T.validateTime(e.time);ids.add(e.id)",1)
s=s.replace('validate(v);if(!confirm(`导入','migratePeople(v);validate(v);if(!confirm(`导入',1)
s=s.replace('const next=clone(base), additions=','const next=migratePeople(clone(base)), additions=',1)
s=s.replace("id.startsWith('R2S_'))","id.startsWith('R2S_')||id.startsWith('QGS_'))",1)
f.write_text(s)
f=p/'style.css';s=f.read_text();s+='\n.person-controls{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.person-controls label{display:flex;align-items:center;gap:5px;font-size:12px;white-space:nowrap}.person-controls label[hidden]{display:none}.person-controls select{max-width:150px}.person-chips{display:flex;gap:6px;flex-wrap:wrap}.person-chips button{font-size:12px;padding:5px 9px}.person-scene small{display:block;margin-top:8px;color:var(--muted,#777)}\n@media(max-width:760px){.person-controls{width:100%}.person-controls select{max-width:200px}}\n';f.write_text(s)
