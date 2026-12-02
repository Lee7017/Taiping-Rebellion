'use strict';
const $=id=>document.getElementById(id), clone=x=>JSON.parse(JSON.stringify(x));
const T=window.AtlasTime, S=window.AtlasSources, original=S.migrate(T.migrate(clone(window.ATLAS_DATA))), storeKey='shanhe-atlas-v31';
let data=clone(original), storageOK=true;
function mergeV312Sources(v){
 const e=v.events.find(x=>x.id==='E004'),o=original.events.find(x=>x.id==='E004'),sid='TY_YONGAN_EDICT',pid=sid+'-p001';
 if(!e||!o||!original.sources[sid]||!original.passages[pid])return;
 if(!['title','before','after','placeId','threadId','time'].every(k=>JSON.stringify(e[k])===JSON.stringify(o[k])))return;
 if(e.event!=='杨秀清、萧朝贵、冯云山、韦昌辉、石达开等受封，初步确定权力层级。'&&e.event!==o.event)return;
 if(v.sources[sid]&&JSON.stringify(v.sources[sid])!==JSON.stringify(original.sources[sid]))return;
 if(v.passages[pid]&&JSON.stringify(v.passages[pid])!==JSON.stringify(original.passages[pid]))return;
 v.sources[sid]??=clone(original.sources[sid]);v.passages[pid]??=clone(original.passages[pid]);
 if(!e.sources.includes(sid))e.sources.push(sid);
 if(!e.citations.some(c=>c.passageId===pid))e.citations.push(clone(o.citations.find(c=>c.passageId===pid)));
 e.event=o.event;if(e.researchStatus==='pending')e.researchStatus='partial';
}

const months=[];for(let y=1851;y<=1864;y++)for(let m=1;m<=12;m++){if(y===1864&&m>11)break;months.push(`${y}-${String(m).padStart(2,'0')}`)}
function categoryOf(e){return original.categories?.[e.category]?e.category:'unknown'}
function normalizeTaxonomy(v){v.categorySchemaVersion=1;v.categories=clone(original.categories);v.mainlineStorylines={...clone(original.mainlineStorylines),...(v.mainlineStorylines||{})};for(const e of v.events){const o=original.events.find(x=>x.id===e.id);const same=o&&['title','before','event','after','threadId'].every(k=>e[k]===o[k]);if(!v.categories[e.category])e.category=same?o.category:'unknown';if(typeof e.subcategory!=='string')e.subcategory=same?o.subcategory:'';if(!Array.isArray(e.mainline.storylines))e.mainline.storylines=same?clone(o.mainline.storylines||[]):[];e.mainline.storylines=[...new Set(e.mainline.storylines.filter(k=>Object.hasOwn(v.mainlineStorylines,k)))];e.tags=(['direct','context'].includes(e.mainline.relation)?['主线']:[]).concat(e.personNames?.length?['人物志']:[])}return v}
try{let v=localStorage.getItem(storeKey)||localStorage.getItem('shanhe-atlas-v3')||localStorage.getItem('shanhe-atlas-v2')||localStorage.getItem('shanhe-atlas-v1'); if(v){let parsed=S.migrate(T.migrate(JSON.parse(v)),original);migratePeople(parsed);migrateMainline(parsed);normalizeTaxonomy(parsed);mergeV312Sources(parsed);validate(parsed);data=parsed}}catch(e){storageOK=false}
let index=0,playing=true,timer=null,selected=null,yearSelected=false,showLabels=true,showChain=true,filters=new Set(),editing=null;
let viewMode="all",personFilter="",mainFaction="",mainStory="";
let offsetX=0,offsetY=0,scale=1,drag=null;
const dims=window.QING_MAP.dimensions;
const colors=e=>data.categories[categoryOf(e)]?.color||'#888888', thread=e=>data.threads[e.threadId]?.name||'未分类';
const safeColor=x=>/^#[0-9a-f]{6}$/i.test(x)?x:'#777777';
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const isSupplement=id=>id.startsWith('CULT_')||id.startsWith('R2_')||id.startsWith('QG_')||id.startsWith('ML_');
const currentMonth=()=>months[index];
const dateKey=e=>e.time.start?T.bounds(e.time.start).lo:'9999-12-31';
const sortKey=e=>e.time.start?(['year','half','season','yearPart','month','monthPart'].includes(e.time.start.precision)?T.bounds(e.time.start).hi:dateKey(e)):dateKey(e);
const order=(a,b)=>sortKey(a).localeCompare(sortKey(b))||((a.sequence??999999)-(b.sequence??999999))||a.id.localeCompare(b.id);
function placeName(p,date=currentMonth()){if(!p)return '未知地点';return p.aliases?.find(a=>date.slice(0,7)>=a.from&&date.slice(0,7)<=a.until)?.name||p.name}
const labelDate=e=>T.label(e.time);
const state=(e,m=currentMonth())=>T.state(e.time,m);
function migratePeople(v){for(const e of v.events){if(e.personNames===undefined){const o=original.events.find(x=>x.id===e.id);const same=o&&['title','before','event','after'].every(k=>e[k]===o[k]);e.personNames=same?clone(o.personNames||[]):[];if(same&&o.personRoles)e.personRoles=clone(o.personRoles);if(same&&o.personReferences){e.personReferences=clone(o.personReferences);for(const r of e.personReferences){if(!v.sources[r.sourceId])v.sources[r.sourceId]=clone(original.sources[r.sourceId]);if(!e.sources.includes(r.sourceId))e.sources.push(r.sourceId)}}}}return v}
const mainLabels={direct:'直接相关',context:'间接相关',pending:'待判断',none:'暂不纳入'};
function mainInfo(e){return e.mainline||{relation:'pending',reason:'尚未归类，请审核。',factions:[],review:'pending'}}
function isMain(e){return ['direct','context'].includes(mainInfo(e).relation)}
function mainBadge(e,compact=false){return `<span class="event-tags">${isMain(e)?'<span class="event-tag">#主线</span>':''}${e.personNames?.length?'<span class="event-tag">#人物志</span>':''}</span>`}
function migrateMainline(v){v.mainlineSchemaVersion=1;for(const e of v.events){if(e.mainline!==undefined)continue;const o=original.events.find(x=>x.id===e.id);const same=o&&['title','before','event','after','placeId','threadId','time'].every(k=>JSON.stringify(e[k])===JSON.stringify(o[k]));e.mainline=same?clone(o.mainline):{relation:'pending',reason:'新增或修改过的旧版事件，待人工归类。',factions:[],review:'pending'}}return v}
function inMode(e){if(viewMode==='all')return true;if(viewMode==='main')return isMain(e)&&(!mainFaction||mainInfo(e).factions.includes(mainFaction))&&(!mainStory||mainInfo(e).storylines?.includes(mainStory));return (e.personNames||[]).length>0&&(!personFilter||e.personNames.includes(personFilter))}
function matchMainAudit(e,r){const m=mainInfo(e);return !r||(r==='included'?isMain(e):r==='unconfirmed'?m.review!=='confirmed':r==='confirmed'?m.review==='confirmed':m.relation===r)}
function syncMain(){const names=[...new Set(data.events.filter(isMain).flatMap(e=>mainInfo(e).factions))].sort((a,b)=>a.localeCompare(b,'zh-Hans-CN'));if(mainFaction&&!names.includes(mainFaction))mainFaction='';let sel=$('mainFaction'),key=JSON.stringify(names);if(sel.dataset.key!==key){sel.innerHTML='<option value="">全部相关势力</option>'+names.map(n=>`<option value="${esc(n)}">${esc(n)}</option>`).join('');sel.dataset.key=key}sel.value=mainFaction;$('mainFactionWrap').hidden=true;let stories=[...new Set(data.events.filter(isMain).flatMap(e=>mainInfo(e).storylines||[]))];if(!stories.includes(mainStory))mainStory='';let st=$('mainStory');let sk=JSON.stringify(stories);if(st.dataset.key!==sk){st.innerHTML='<option value="">全部脉络</option>'+stories.map(k=>`<option value="${esc(k)}">${esc(data.mainlineStorylines[k]?.name||k)}</option>`).join('');st.dataset.key=sk}st.value=mainStory;$('mainStoryWrap').hidden=true}
function matching(){return data.events.filter(e=>inMode(e)&&(!filters.size||filters.has(categoryOf(e))))}
function syncPeople(){let names=[...new Set(data.events.flatMap(e=>e.personNames||[]))].sort((a,b)=>a.localeCompare(b,'zh-Hans-CN'));if(personFilter&&!names.includes(personFilter))personFilter='';const sel=$('personFilter');let key=JSON.stringify(names);if(sel.dataset.key!==key){sel.innerHTML='<option value="">全部人物</option>'+names.map(n=>`<option value="${esc(n)}">${esc(n)}</option>`).join('');sel.dataset.key=key}sel.value=personFilter;$('viewMode').value=viewMode;document.querySelectorAll('[data-mode]').forEach(b=>{b.classList.toggle('active',b.dataset.mode===viewMode);b.setAttribute('aria-pressed',String(b.dataset.mode===viewMode))});$('personFilterWrap').hidden=true;$('searchBtn').textContent=viewMode==='people'?'人物事件':viewMode==='main'?'主线事件':'全部事件';syncMain()}
function anchorIntoScope(){for(let d=0;d<months.length;d++){const a=index-d,b=index+d;if(a>=0&&changeCount(months[a])){if(a!==index){index=a;selected=null;yearSelected=false;}return}if(b<months.length&&changeCount(months[b])){if(b!==index){index=b;selected=null;yearSelected=false;}return}}}
function changeMode(mode,name=''){setPlaying(false);viewMode=mode;personFilter=mode==='people'?name:'';mainFaction=mode==='main'?name:'';mainStory='';selected=null;yearSelected=false;filters.clear();anchorIntoScope();render();if($('library').open){$('libMain').value='';renderLibrary()}}
$('viewMode').onchange=e=>changeMode(e.target.value);$('personFilter').onchange=e=>changeMode('people',e.target.value);$('mainFaction').onchange=e=>{setPlaying(false);mainFaction=e.target.value;selected=null;yearSelected=false;anchorIntoScope();render()};$('mainStory').onchange=e=>{setPlaying(false);mainStory=e.target.value;selected=null;yearSelected=false;anchorIntoScope();render()};document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>changeMode(b.dataset.mode));
function monthEvents(m=currentMonth()){return matching().filter(e=>state(e,m)).sort(order)}
function changeCount(m){let prev=months[months.indexOf(m)-1];return matching().filter(e=>{let a=state(e,m),b=prev?state(e,prev):null;return a==='new'||(a!==b&&(a!==null||b!=='new'))}).length}
function timeStatus(e){let a=state(e),w=T.windowOf(e.time),t=e.time,monthKnown=p=>p&&['day','month','monthPart'].includes(p.precision)&&t.certainty==='certain';if(a==='new'&&t.certainty!=='certain')return t.certainty==='approximate'?'估计本月发生':'发生时间存疑';if(a==='ending'){if(w.startMonth===currentMonth()&&monthKnown(t.start)&&monthKnown(t.end))return '本月开始并结束';return monthKnown(t.end)?'本月结束':'展示到期 · 结束月份未定'}if(a==='ongoing'){if(w.startMonth===currentMonth())return monthKnown(t.start)?'本月开始 · 进行中':'进入展示区间 · 起始月份未定';return '正在进行'}return ({new:'本月发生',background:'月份未定'})[a]||'不参与当前月播放'}
function progressMarkup(e){return e.time.type==='duration'&&state(e)?`<span class="period-progress"><i style="width:${T.progress(e.time,currentMonth())*100}%"></i></span><small>展示区间进度 · ${esc(timeStatus(e))}</small>`:''}
function getEvent(id){return data.events.find(e=>e.id===id)}
function save(){normalizeTaxonomy(data);rulerCountsKey=null;try{localStorage.setItem(storeKey,JSON.stringify(data));storageOK=true}catch(e){storageOK=false}updateStorage()}
function updateStorage(){$('storage').textContent=(storageOK?'浏览器本地保存 · 建议导出备份':'本地存储不可用 · 请导出备份')+(original.events.some(e=>isSupplement(e.id)&&!data.events.some(v=>v.id===e.id))?' · 历史补编未全部收录，可点击补入':'')}
function setPlaying(value){playing=value;$('play').textContent=playing?'❚❚ 暂停':'▶ 播放';$('live').classList.toggle('on',playing);$('status').textContent=playing?'自动播放中':'已暂停';clearTimeout(timer);if(playing)timer=setTimeout(()=>step(1,true),3000)}
function step(dir,auto=false){let j=index+dir;while(j>=0&&j<months.length&&!changeCount(months[j]))j+=dir;if(j<0||j>=months.length){if(auto)setPlaying(false);return}go(j,false);if(auto)setPlaying(true)}
function go(j,pause=true){if(pause)setPlaying(false);index=Math.min(months.length-1,Math.max(0,j));selected=null;yearSelected=false;render();}
function focus(id,jump=false){const e=getEvent(id);if(!e)return;setPlaying(false);if(jump&&!inMode(e)){if(viewMode==='people'&&(e.personNames||[]).length)personFilter='';else if(viewMode==='main'&&isMain(e)){mainFaction='';mainStory='';}else {viewMode='all';personFilter='';mainFaction='';mainStory=''}}if(jump){let w=T.windowOf(e.time),j=w?months.findIndex(m=>m>=w.startMonth&&m<=w.endMonth):-1;if(j>=0)index=j;filters.clear()}
 selected=id;yearSelected=!state(e);let p=data.places[e.placeId];
 render();if(project(p)){let q=project(p),px=offsetX+q[0]*scale,py=offsetY+q[1]*scale;let v=$('viewport');if(px<20||px>v.clientWidth-20||py<20||py>v.clientHeight-20){offsetX=v.clientWidth/2-q[0]*scale;offsetY=v.clientHeight/2-q[1]*scale;renderMap()}}}
function render(){syncPeople();let m=currentMonth(),[y,mm]=m.split('-').map(Number),arr=monthEvents();if(!selected||!getEvent(selected)||(!yearSelected&&!arr.some(e=>e.id===selected))){selected=(arr.find(e=>state(e)==='new')||arr[0])?.id||null;yearSelected=false}
 $('monthCount').textContent=`${arr.length} 条展示纪事`;$('monthTitle').textContent=`${y} 年 ${mm} 月`;$('monthSummary').textContent=`${arr.filter(e=>state(e)==='new').length} 条本月发生 · ${arr.length} 条展示事件 · ${arr.filter(isMain).length} 条主线`;
 $('eventList').innerHTML=[['new','本月发生'],['ongoing','正在进行'],['background','月份未定'],['ending','本月结束 / 展示到期']].map(([key,title])=>{let es=arr.filter(e=>state(e)===key);if(!es.length)return '';return `<section class="time-group"><div class="group-heading">${title}<span>${es.length}</span></div>${es.map(e=>`<button class="event-row ${state(e)==='background'?'month-undetermined':''} ${T.visual(e.time)} ${e.id===selected?'selected':''}" data-event="${esc(e.id)}" style="--c:${safeColor(colors(e))}"><div><strong>${esc(e.title)}${mainBadge(e)}</strong><small>${esc(labelDate(e))} · ${esc(placeName(data.places[e.placeId]))} · ${esc(timeStatus(e))}${viewMode==='people'?' · '+esc((e.personNames||[]).slice(0,3).join('、'))+((e.personNames||[]).length>3?' 等':''):''}</small>${progressMarkup(e)}</div><span class="arrow">›</span></button>`).join('')||'<div class="group-empty">暂无</div>'}</section>`}).join('')||'<div class="empty">本月没有符合筛选条件的事件。</div>';
 $('eventList').querySelectorAll('[data-event]').forEach(b=>b.onclick=()=>focus(b.dataset.event));
 let unscheduled=matching().filter(e=>!T.windowOf(e.time)||!months.some(m=>state(e,m)));$('yearNotes').innerHTML=unscheduled.length?`<div class="eyebrow">未排入时间轴 · ${unscheduled.length} 条</div>${unscheduled.map(e=>`<button class="year-item" data-id="${esc(e.id)}">${esc(e.title)}${mainBadge(e)} · ${esc(labelDate(e))}</button>`).join('')}`:'';$('yearNotes').querySelectorAll('button').forEach(b=>b.onclick=()=>focus(b.dataset.id,true));$('yearNotes').hidden=!unscheduled.length;
 renderDetail();renderLegend();renderTimeline();renderMap();}
function renderDetail(){
 let e=getEvent(selected);
 if(!e){$('detail').innerHTML='<div class="empty"><strong>还没有选中事件</strong><span>点地图上的圆点，或左侧当月的条目，这里会展开它的前因、经过与后果。</span></div>';return}
 let p=data.places[e.placeId],c=safeColor(colors(e));
 let related=data.events.filter(v=>inMode(v)&&(viewMode==='people'&&personFilter||v.threadId===e.threadId)).sort(order),i=related.findIndex(v=>v.id===e.id),
     links=[['上一条',related[i-1]],['下一条',related[i+1]]].filter(v=>v[1]);
 for(let id of e.relatedEventIds||[]){let v=getEvent(id);if(v&&inMode(v)&&!links.some(x=>x[1].id===id))links.push(['关联节点',v])}
 let sources=(e.sources||[]).map(s=>data.sources[s]||{title:s,url:s.startsWith('https://')||s.startsWith('http://')?s:''});
 const m=mainInfo(e),sep='<span class="fact-sep">·</span>';
 const facts=[
  ['时间',`<b>${esc(labelDate(e))}</b>${sep}${esc(T.types[e.time.type])}${sep}<em class="fact-state">${esc(timeStatus(e))}</em>`],
  ['史料日期',`${esc(e.time.originalText||'未记录')}${sep}${esc(T.calendars[e.time.calendar])}${sep}${esc(T.certainties[e.time.certainty])}`],
  ...(e.time.conversionBasis?[['换算',esc(e.time.conversionBasis)]]:[]),
  ['地点',`<b>${esc(placeName(p,yearSelected&&e.time.start?dateKey(e):currentMonth()))}</b><span class="fact-sub">${esc(p.modern)}</span>`],
  ['定位',esc(p.precision||'近似')]
 ];
 const prog=progressMarkup(e);
 const chip=(kind,n,label)=>`<button type="button" class="subtag" data-${kind}="${esc(n)}">#${esc(label||n)}</button>`;
 const tagRows=[];
 if(isMain(e)){
  tagRows.push(['势力',m.factions.map(n=>chip('faction',n)).join('')||'<span class="tag-none">未录入</span>']);
  tagRows.push(['脉络',(m.storylines||[]).map(n=>chip('story',n,data.mainlineStorylines[n]?.name||n)).join('')||'<span class="tag-none">未录入</span>']);
 }
 if(e.personNames?.length)tagRows.push(['人物',e.personNames.map(n=>chip('person',n)).join('')]);
 const scenes=[['一','前因',e.before],['二','经过',e.event],['三','后果',e.after]].filter(s=>s[2]&&String(s[2]).trim());
 $('detail').innerHTML=`<div class="detail-body" style="--c:${c}">
  <div class="detail-head">
   <div class="detail-kicker"><i></i><span class="kicker-text">${esc(data.categories[categoryOf(e)].name)} · ${esc(e.subcategory||thread(e))}</span>${mainBadge(e)}</div>
   <h2 class="detail-title">${esc(e.title)}</h2>
  </div>
  <dl class="detail-facts">${facts.map(([k,v])=>`<div class="fact"><dt>${k}</dt><dd>${v}</dd></div>`).join('')}${prog?`<div class="fact"><dt>展示</dt><dd class="fact-progress">${prog}</dd></div>`:''}</dl>
  ${tagRows.length?`<div class="detail-tags">${tagRows.map(([k,v])=>`<div class="tag-row"><span class="tag-key">${k}</span><div class="tag-list">${v}</div></div>`).join('')}</div>`:''}

  ${(e.personNames||[]).length?`<details class="person-scene"><summary>人物角色与说明</summary>${e.personRoles?`<div class="person-roles">${Object.entries(e.personRoles).map(([n,r])=>`<div>${esc(n)} · ${esc(r)}</div>`).join('')}</div>`:''}<small>点击姓名查看其全部已收录事迹；并非完整参与者名单。</small></details>`:''}
  ${scenes.length?`<section class="scenes">${scenes.map(([no,h,t])=>`<article class="scene"><span class="scene-no">${no}</span><h3>${h}</h3><p>${esc(t)}</p></article>`).join('')}</section>`:''}
  ${sourceUI.detail(e)}
  <section class="related"><h3>${viewMode==='people'&&personFilter?esc(personFilter)+' · 前后事迹':'同一历史脉络（先后关联，非必然因果）'}</h3><div class="related-list">${links.map(([s,v])=>`<button type="button" class="rel-item" data-related="${esc(v.id)}"><span class="rel-top"><span class="rel-kind">${s}</span><span class="rel-date">${esc(labelDate(v))}</span></span><span class="rel-title">${esc(v.title)}</span></button>`).join('')||'<p class="rel-none">暂无其他事件</p>'}</div></section>

  <div class="detail-actions"><button type="button" id="detailEdit">编辑此事件</button><button type="button" id="detailLocate" class="solid">定位 / 放大</button></div>
 </div>`;
 sourceUI.bindDetail($('detail'));
 $('detail').querySelectorAll('[data-faction]').forEach(b=>b.onclick=()=>changeMode('main',b.dataset.faction));
 $('detail').querySelectorAll('[data-story]').forEach(b=>b.onclick=()=>{changeMode('main');mainStory=b.dataset.story;selected=null;render()});
 $('detail').querySelectorAll('[data-person]').forEach(b=>b.onclick=()=>changeMode('people',b.dataset.person));
 $('detail').querySelectorAll('[data-related]').forEach(b=>b.onclick=()=>focus(b.dataset.related,true));
 $('detailEdit').onclick=()=>openEditor(e.id);
 $('detailLocate').onclick=()=>{let q=project(p);if(!q){alert('该地点不在当前底图范围或尚无配准坐标。');return}scale=Math.max(scale,fitScale()*2.2);offsetX=$('viewport').clientWidth/2-q[0]*scale;offsetY=$('viewport').clientHeight/2-q[1]*scale;renderMap()}
}
function renderLegend(){$('legend').innerHTML=Object.entries(data.categories).map(([k,t])=>`<button data-thread="${esc(k)}" title="${esc(t.description||'')}" aria-pressed="${filters.has(k)}" class="${filters.size&&!filters.has(k)?'off':''}" style="--c:${safeColor(t.color)}"><i></i>${esc(t.name)}</button>`).join('')+(filters.size?'<button id="clearFilters">清除筛选</button>':'');$('legend').querySelectorAll('[data-thread]').forEach(b=>b.onclick=()=>{setPlaying(false);let k=b.dataset.thread;if(filters.has(k))filters.delete(k);else filters.add(k);selected=null;render()});if($('clearFilters'))$('clearFilters').onclick=()=>{filters.clear();selected=null;render()}}
// Date picker shares the canonical months array and go() navigation path.
function updateJumpMonths(year,preferred){
 const available=months.filter(m=>m.startsWith(year+'-')).map(m=>m.slice(5));
 $('jumpMonth').innerHTML=available.map(m=>`<option value="${m}">${Number(m)} 月</option>`).join('');
 // 换年后尽量停在原月份；该月不存在时取不超过它的最近月份，再不行取该年最后一月
 $('jumpMonth').value=available.includes(preferred)?preferred
  :(available.filter(m=>m<=preferred).pop()||available[available.length-1]||'');
}
// 选中即跳转：不设确认按钮，年月任一变更都直接定位
function jumpToPicked(){
 const target=months.indexOf(`${$('jumpYear').value}-${$('jumpMonth').value}`);
 if(target>=0)go(target,true);
}
function syncDateJump(){
 const [year,month]=currentMonth().split('-');
 $('jumpYear').value=year;
 updateJumpMonths(year,month);
}
$('jumpYear').innerHTML=[...new Set(months.map(m=>m.slice(0,4)))].map(y=>`<option value="${y}">${y} 年</option>`).join('');
// Freeze playback while choosing a date, so automatic rendering cannot reset the selection.
for(const id of ['jumpYear','jumpMonth']) $(id).addEventListener('focus',()=>setPlaying(false));
$('jumpYear').onchange=()=>{setPlaying(false);updateJumpMonths($('jumpYear').value,$('jumpMonth').value);jumpToPicked()};
$('jumpMonth').onchange=()=>{setPlaying(false);jumpToPicked()};
// The indicator never moves. All navigation uses the same month index.
const ruler=$('ruler'), rulerTrack=$('rulerTrack'), rulerStep=48;
let rulerDrag=null,rulerCountsKey=null,rulerCounts=[],rulerSlots=[],rulerPrevious=-1;
// 刻度尺只保留「当前视角下当月有纪事」的月份；rulerSlots 存的是这些月份在 months 里的下标。
const slotOf=i=>rulerSlots.indexOf(i);
function nearestSlot(i){let k=0;for(let j=1;j<rulerSlots.length;j++)if(Math.abs(rulerSlots[j]-i)<Math.abs(rulerSlots[k]-i))k=j;return k;}
const currentSlot=()=>{const c=slotOf(index);return c>=0?c:nearestSlot(index);};
const clampSlot=n=>Math.max(0,Math.min(rulerSlots.length-1,n));
function positionRuler(slot){rulerTrack.style.transform=`translate3d(${-slot*rulerStep-rulerStep/2}px,0,0)`;}
// 每个月在尺子上留一格，只有当月「有新动静」（事件开始 / 结束 / 状态变化）时才保留
function rulerScan(){return months.map(changeCount);}
function renderTimeline(){
 syncDateJump();
 const key=JSON.stringify([viewMode,personFilter,mainFaction,mainStory,[...filters].sort()]);
 if(rulerCountsKey!==key){
  rulerCountsKey=key;
  rulerCounts=rulerScan();
  rulerSlots=[];
  for(let i=0;i<months.length;i++)if(rulerCounts[i])rulerSlots.push(i);
  // 该视角下一条事件都没有时退回完整月份，免得尺子整条空掉
  if(!rulerSlots.length)rulerSlots=months.map((_,i)=>i);
  let lastYear=null;
  rulerTrack.innerHTML=rulerSlots.map((mi,j)=>{
   const [y,mm]=months[mi].split('-'),n=rulerCounts[mi],yearTag=y===lastYear?'':y+' 年';
   lastYear=y;
   // 与上一格不是相邻月份时标一道虚线，提示这里跳过了一段空月
   const gap=j>0&&mi-rulerSlots[j-1]>1?' gap':'';
   return `<div class="ruler-month${gap}" data-month="${mi}" data-slot="${j}" title="${months[mi]} · ${n} 条变化"><span class="ruler-year">${yearTag}</span><span class="ruler-month-label">${Number(mm)}月</span></div>`;
  }).join('');
  rulerPrevious=-1;
 }
 const cur=slotOf(index),shown=rulerDrag?rulerDrag.position:(cur>=0?cur:nearestSlot(index));
 if(rulerPrevious!==cur){rulerTrack.children[rulerPrevious]?.classList.remove('current');if(cur>=0)rulerTrack.children[cur]?.classList.add('current');rulerPrevious=cur;}
 positionRuler(shown);
 const [y,m]=currentMonth().split('-');$('rulerDate').textContent=`${y} 年 ${Number(m)} 月`;
 ruler.setAttribute('aria-valuemax',String(Math.max(0,rulerSlots.length-1)));
 ruler.setAttribute('aria-valuenow',String(shown|0));
 ruler.setAttribute('aria-valuetext',`${y} 年 ${Number(m)} 月，第 ${(shown|0)+1} 个（共 ${rulerSlots.length} 个有变化的月份）`);
 $('rangeText').textContent=`${(cur>=0?cur:nearestSlot(index))+1} / ${rulerSlots.length} 月`;
 $('coverage').textContent=`${matching().length} 条事件 · ${rulerSlots.length} 个有变化月份 · ${matching().filter(e=>!T.windowOf(e.time)).length} 条未排期`;
}
function moveRuler(position){
 rulerDrag.position=Math.max(-0.5,Math.min(rulerSlots.length-0.5,position));
 const j=clampSlot(Math.round(rulerDrag.position));
 if(rulerSlots[j]!==index)go(rulerSlots[j],false);else positionRuler(rulerDrag.position);
}
ruler.addEventListener('pointerdown',e=>{
 if(!e.isPrimary||e.button!==0||rulerDrag)return;
 setPlaying(false);ruler.focus({preventScroll:true});ruler.classList.add('dragging');
 const s0=currentSlot();
 rulerDrag={id:e.pointerId,x:e.clientX,start:index,startSlot:s0,position:s0,moved:false};positionRuler(s0);
 ruler.setPointerCapture(e.pointerId);e.preventDefault();
});
ruler.addEventListener('pointermove',e=>{
 if(!rulerDrag||e.pointerId!==rulerDrag.id)return;
 const dx=e.clientX-rulerDrag.x;if(Math.abs(dx)>4)rulerDrag.moved=true;
 if(rulerDrag.moved)moveRuler(rulerDrag.startSlot-dx/rulerStep);
});
function finishRuler(e,clicked=false){
 if(!rulerDrag||e.pointerId!==rulerDrag.id)return;
 const d=rulerDrag;
 if(clicked){const dx=e.clientX-d.x;if(Math.abs(dx)>4)d.moved=true;if(d.moved)moveRuler(d.startSlot-dx/rulerStep);}
 const rect=ruler.getBoundingClientRect();
 const target=clicked&&!d.moved?clampSlot(Math.round(d.startSlot+(e.clientX-rect.left-rect.width/2)/rulerStep)):currentSlot();
 rulerDrag=null;ruler.classList.remove('dragging');
 if(ruler.hasPointerCapture(e.pointerId))ruler.releasePointerCapture(e.pointerId);
 if(rulerSlots[target]!==index)go(rulerSlots[target],false);else positionRuler(target);
}
ruler.addEventListener('pointerup',e=>finishRuler(e,true));
ruler.addEventListener('pointercancel',e=>finishRuler(e));
ruler.addEventListener('lostpointercapture',e=>finishRuler(e));
ruler.addEventListener('keydown',e=>{
 const c=currentSlot();
 const targets={ArrowLeft:c-1,ArrowDown:c-1,ArrowRight:c+1,ArrowUp:c+1,PageUp:c-6,PageDown:c+6,Home:0,End:rulerSlots.length-1};
 if(Object.hasOwn(targets,e.key)){e.preventDefault();e.stopPropagation();go(rulerSlots[clampSlot(targets[e.key])],true);}
 else if(e.code==='Space'){e.preventDefault();e.stopPropagation();$('play').click();}
});
ruler.addEventListener('wheel',e=>{e.preventDefault();setPlaying(false);const d=Math.abs(e.deltaY)>=Math.abs(e.deltaX)?e.deltaY:e.deltaX;if(d)go(rulerSlots[clampSlot(currentSlot()+(d>0?1:-1))],false)},{passive:false});
function project(p){if(!p)return null;if(!Number.isFinite(p.lon)||!Number.isFinite(p.lat)||p.lon<65||p.lon>150||p.lat<15||p.lat>58)return null;let [x0,y0,lon0,n,r0,b]=window.QING_MAP.params,a=(p.lon-lon0)*Math.PI/180*n,r=r0*Math.sqrt(Math.max(.01,1-b*Math.sin(p.lat*Math.PI/180))),x=x0+r*Math.sin(a),yy=y0+r*Math.cos(a);return x>=0&&x<=dims[0]&&yy>=0&&yy<=dims[1]?[x,yy]:null;}
function mapFrame(){return [0,0,...dims]}
function fitScale(){const v=$('viewport'),[x,y,w,h]=mapFrame();return Math.min(Math.max(1,v.clientWidth-12)/w,Math.max(1,v.clientHeight-12)/h)||.5}
function fit(){scale=fitScale();let [x,y,w,h]=mapFrame();offsetX=($('viewport').clientWidth-w*scale)/2-x*scale;offsetY=($('viewport').clientHeight-h*scale)/2-y*scale;renderMap()}
function initMap(){fit()}
function screen(p){let q=project(p);return q?[offsetX+q[0]*scale,offsetY+q[1]*scale]:null}
const major=['beijing','tianjin','nanjing','wuchang','anqing','shanghai','suzhou','hangzhou','ningbo','changsha','guilin','guangzhou','jintian','jiujiang','nanchang','luzhou','kaifeng','xian','chengdu','kunming','dali','chongqing','fujian','xiamen','yuezhou','yangzhou','zhenjiang','yongan'];
function renderMap(){let vp=$('viewport'),w=vp.clientWidth,h=vp.clientHeight;if(!w||!h)return;const mw=dims[0]*scale,mh=dims[1]*scale;offsetX=mw<=w?(w-mw)/2:Math.min(0,Math.max(w-mw,offsetX));offsetY=mh<=h?(h-mh)/2:Math.min(0,Math.max(h-mh,offsetY));let [dw,dh]=dims,base=$('baseMap');base.style.width=dw+'px';base.style.height=dh+'px';base.style.transform=`translate(${offsetX}px,${offsetY}px) scale(${scale})`;let arr=monthEvents();let present=[],outside=[];for(let e of arr){let p=data.places[e.placeId],q=screen(p);if(q)present.push({e,p,q});else outside.push(e)}

 $('offmap').innerHTML=outside.map(e=>`<button data-off="${esc(e.id)}" style="--c:${safeColor(colors(e))}">${esc(e.title)}${mainBadge(e,true)} · ${esc(placeName(data.places[e.placeId]))}<br>超出底图范围或无法定位</button>`).join('');$('offmap').querySelectorAll('button').forEach(b=>b.onclick=()=>focus(b.dataset.off));
 let markup='',lines='',labels='',used=[],eventPlaces=new Set(arr.map(e=>e.placeId));if(showLabels){{for(let [name,lon,lat] of window.QING_MAP.regions){let q=screen({lon,lat});if(!q||q[0]<18||q[0]>w-18||q[1]<12||q[1]>h-12)continue;let fs=Math.min(16,Math.max(10,11*scale/fitScale())),bw=name.length*fs+6,box=[q[0]-bw/2,q[1]-fs/2,bw,fs+2];if(used.some(b=>overlap(b,box)))continue;used.push(box);labels+=`<span class="region-label" style="left:${q[0]}px;top:${q[1]}px;font-size:${fs}px">${esc(name)}</span>`;}}let ids=scale>fitScale()*3?Object.keys(data.places):scale>fitScale()*1.6?major:[];for(let id of ids){if(eventPlaces.has(id))continue;let p=data.places[id],q=screen(p);if(!q||q[0]<10||q[0]>w-10||q[1]<10||q[1]>h-10)continue;let name=placeName(p),bw=name.length*11+8;let box=[q[0]-bw/2,q[1]-8,bw,16];if(used.some(b=>overlap(b,box)))continue;used.push(box);labels+=`<span class="city" style="left:${q[0]}px;top:${q[1]}px">${esc(name)}</span>`}}
 $('mapLabels').innerHTML=labels;used=[];
 // Every monthly event gets a separate rectangular bubble. Offset overlapping labels, connect with leader lines.
 present.sort((a,b)=>Number(b.e.id===selected)-Number(a.e.id===selected));for(let {e,p,q} of present){let [x,y]=q,c=safeColor(colors(e)),name=placeName(p),bw=Math.min(210,Math.max(56,e.title.length*12+20)),bh=e.time.type==='duration'?34:27;let tries=[[x+14,y-bh-8],[x-bw-14,y-bh-8],[x+14,y+12],[x-bw-14,y+12]];for(let r=1;r<=8;r++){tries.push([x+14,y-bh-8-r*62],[x-bw-14,y+12+r*62],[x+14+r*45,y+12],[x-bw-14-r*45,y-bh-8])}{for(let r=1;r<=10;r++){let d=r*34;for(let a=0;a<16;a++){let t=a*Math.PI/8;tries.push([x+Math.cos(t)*(bw/2+d)-bw/2,y+Math.sin(t)*(bh/2+d)-bh/2])}}}let boxes=tries.map(([bx,by])=>[Math.max(5,Math.min(w-bw-5,bx)),Math.max(5,Math.min(h-bh-5,by)),bw,bh]);{const distance=b=>Math.hypot(x-Math.max(b[0],Math.min(x,b[0]+bw)),y-Math.max(b[1],Math.min(y,b[1]+bh)))+(x>=b[0]&&x<=b[0]+bw&&y>=b[1]&&y<=b[1]+bh?30:0)+(b[0]+bw>w-52&&b[1]+bh>h-184?70:0)+(b[1]+bh>h-30?40:0);boxes.sort((a,b)=>distance(a)-distance(b))}let b=boxes.find(v=>!used.some(u=>overlap(v,u)))||boxes.reduce((a,b)=>used.filter(u=>overlap(u,a)).length<=used.filter(u=>overlap(u,b)).length?a:b);used.push(b);let [bx,by]=b;let ex=Math.max(bx,Math.min(bx+bw,x)),ey=Math.max(by,Math.min(by+bh,y));lines+=`<line x1="${x}" y1="${y}" x2="${ex}" y2="${ey}" stroke="${c}" stroke-width="${e.id===selected?2.4:1.4}" opacity="${e.id===selected?1:.9}"/>`;markup+=`<div class="pin${state(e)==='background'?' month-undetermined':''}${e.id===selected?' sel':''}" style="left:${x}px;top:${y}px;--c:${c}"></div><button class="bubble ${state(e)==='background'?'month-undetermined':''} ${T.visual(e.time)} ${e.id===selected?'selected':''}" data-pin="${esc(e.id)}" style="left:${bx}px;top:${by}px;width:${bw}px;--c:${c}" title="${esc(e.title)} · ${esc(name)} · ${esc(timeStatus(e))}${e.time.certainty!=='certain'?' · '+esc(T.certainties[e.time.certainty]):''}">${esc(e.title)}${e.time.type==='duration'&&state(e)?`<span class="period-progress"><i style="width:${T.progress(e.time,currentMonth())*100}%"></i></span>`:''}</button>`;}
 if(showChain){let e=getEvent(selected);if(e){let q=screen(data.places[e.placeId]);if(q){let list=data.events.filter(v=>inMode(v)&&v.id!==e.id&&((e.relatedEventIds||[]).includes(v.id)||(v.relatedEventIds||[]).includes(e.id)));for(let v of list){let r=screen(data.places[v.placeId]);if(r)lines=`<line x1="${q[0]}" y1="${q[1]}" x2="${r[0]}" y2="${r[1]}" stroke="${safeColor(colors(e))}" stroke-width="2" stroke-dasharray="6 5" opacity=".85"/>`+lines}}}}
 $('mapMarkers').innerHTML=markup;$('lines').innerHTML=lines;$('mapMarkers').querySelectorAll('button').forEach(b=>b.onclick=()=>focus(b.dataset.pin));}
function overlap(a,b){return a[0]<b[0]+b[2]+3&&a[0]+a[2]+3>b[0]&&a[1]<b[1]+b[3]+3&&a[1]+a[3]+3>b[1]}
function zoom(f,x=$('viewport').clientWidth/2,y=$('viewport').clientHeight/2){setPlaying(false);let old=scale;scale=Math.min(fitScale()*12,Math.max(fitScale()*.65,scale*f));offsetX=x-(x-offsetX)*scale/old;offsetY=y-(y-offsetY)*scale/old;renderMap()}
const vp=$('viewport');vp.addEventListener('wheel',e=>{e.preventDefault();let r=vp.getBoundingClientRect();zoom(Math.exp(-e.deltaY*.0018),e.clientX-r.left,e.clientY-r.top)},{passive:false});vp.addEventListener('pointerdown',e=>{if(e.target.closest('button')||e.button!==0)return;drag={x:e.clientX,y:e.clientY,ox:offsetX,oy:offsetY};vp.setPointerCapture(e.pointerId);vp.classList.add('dragging');setPlaying(false)});vp.addEventListener('pointermove',e=>{if(!drag)return;offsetX=drag.ox+e.clientX-drag.x;offsetY=drag.oy+e.clientY-drag.y;renderMap()});for(let n of ['pointerup','pointercancel'])vp.addEventListener(n,()=>{drag=null;vp.classList.remove('dragging')});new ResizeObserver(()=>fit()).observe(vp);
$('zoomIn').onclick=()=>zoom(1.35);$('zoomOut').onclick=()=>zoom(1/1.35);$('fit').onclick=()=>{setPlaying(false);fit()};$('play').onclick=()=>{if(!playing&&index===months.length-1){go(0,false)}setPlaying(!playing)};
// Database dialog and editing. No fetch() is used: works from file://.
function options(obj,label){return Object.entries(obj).map(([k,v])=>`<option value="${esc(k)}">${esc(label(v))}</option>`).join('')}
function openLibrary(){setPlaying(false);$('libThread').innerHTML='<option value="">全部脉络</option>'+options(data.threads,v=>v.name);$('libCategory').innerHTML='<option value="">全部分类</option>'+options(data.categories,v=>v.name);$('libYear').innerHTML='<option value="">全部年份</option>'+Array.from({length:14},(_,i)=>`<option>${1851+i}</option>`).join('');$('library').showModal();updateStorage();renderLibrary()}
function renderLibrary(){let q=S.searchNorm($('query').value),cat=$('libCategory').value,t=$('libThread').value,y=$('libYear').value,r=$('libMain').value,arr=data.events.filter(e=>inMode(e)&&(!cat||categoryOf(e)===cat)&&matchMainAudit(e,r)&&(!t||e.threadId===t)&&(!y||(T.windowOf(e.time)?T.windowOf(e.time).startMonth.slice(0,4)<=y&&T.windowOf(e.time).endMonth.slice(0,4)>=y:e.time.start?.year===Number(y)))&&(!q||S.searchNorm([e.title,e.before,e.event,e.after,labelDate(e),e.time.originalText,...(e.personNames||[]),data.places[e.placeId].name,data.places[e.placeId].modern,thread(e),...(e.citations||[]).flatMap(c=>[data.passages[c.passageId]?.originalText,data.passages[c.passageId]?.modernChinese]),...e.sources.map(id=>data.sources[id]?.title),mainInfo(e).reason,...mainInfo(e).factions,...(mainInfo(e).storylines||[]).map(k=>data.mainlineStorylines[k]?.name),data.categories[categoryOf(e)].name,e.subcategory,...(e.tags||[])].join(' ')).includes(q))).sort(order);$('libResults').innerHTML=
`<div class="lib-stats"><span><b>${arr.length}</b> 条记录</span><span>主线 <b>${arr.filter(isMain).length}</b></span><span>待人工审核 <b>${arr.filter(e=>mainInfo(e).review!=='confirmed').length}</b></span><span>有变化月份 <b>${rulerSlots.length}</b></span><span>未排期 <b>${arr.filter(e=>!T.windowOf(e.time)).length}</b></span></div>`+
(arr.map(e=>{const rel=mainInfo(e).relation,rev=mainInfo(e).review==='confirmed',pp=e.personNames||[];
 return `<div class="lib-row" style="--c:${safeColor(colors(e))}"><span class="lib-date">${esc(labelDate(e)).replace('—','<br>至 ')}</span><div class="lib-body"><div class="lib-title">${esc(e.title)}${mainBadge(e)}</div><div class="lib-facts"><span>${esc(placeName(data.places[e.placeId]))}</span><span>${esc(data.categories[categoryOf(e)].name)}</span><span>${esc(thread(e))}</span>${pp.length?`<span>人物 ${esc(pp.join('、'))}</span>`:''}</div><div class="lib-tags"><span class="lib-tag${rel==='pending'?' is-warn':''}">主线 · ${esc(mainLabels[rel])}</span><span class="lib-tag ${rev?'is-ok':'is-warn'}">${rev?'已人工审核':'待人工审核'}</span><span class="lib-tag">${esc(sourceUI.status(e))}</span></div></div><div class="lib-row-acts"><button data-view="${esc(e.id)}">查看</button><button data-edit="${esc(e.id)}">编辑</button></div></div>`}).join('')||'<div class="lib-empty"><strong>没有符合条件的记录</strong><span>换个关键词，或把筛选改回「全部」。</span></div>');
$('libResults').querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{$('library').close();focus(b.dataset.view,true)});$('libResults').querySelectorAll('[data-edit]').forEach(b=>b.onclick=()=>openEditor(b.dataset.edit))}
function openEditor(id=null){setPlaying(false);editing=id;let e=getEvent(id);$('editorTitle').textContent=id?'编辑事件':'新增事件';$('edThread').innerHTML=options(data.threads,v=>v.name);$('edCategory').innerHTML=options(data.categories,v=>v.name);$('edCategory').value=e?categoryOf(e):'unknown';$('edSubcategory').value=e?.subcategory||'';$('edMainStories').innerHTML=Object.entries(data.mainlineStorylines).map(([k,v])=>`<option value="${esc(k)}" ${(e?.mainline?.storylines||[]).includes(k)?'selected':''}>${esc(v.name)}</option>`).join('');$('edPlace').innerHTML=options(data.places,v=>v.name+' · '+v.modern);loadTimeEditor(e?.time);$('edTitle').value=e?.title||'';$('edThread').value=e?.threadId||Object.keys(data.threads)[0];$('edPlace').value=e?.placeId||Object.keys(data.places)[0];$('edPeople').value=(e?.personNames||[]).join('、');let ml=mainInfo(e||{});$('edMainRelation').value=ml.relation;$('edMainReason').value=e?ml.reason:'';$('edMainFactions').value=ml.factions.join('、');$('edMainReviewed').checked=ml.review==='confirmed';$('edBefore').value=e?.before||'';$('edEvent').value=e?.event||'';$('edAfter').value=e?.after||'';sourceUI.editEvent(e);$('edNotes').value=e?.notes||'';$('formError').textContent='';$('deleteEvent').hidden=!id;$('newPlace').open=false;for(let x of ['newName','newModern','newLon','newLat'])$(x).value='';$('editor').showModal()}
function selectOptions(obj){return Object.entries(obj).map(([k,v])=>`<option value="${esc(k)}">${esc(v)}</option>`).join('')}
const endpointOptions={season:{spring:'春',summer:'夏',autumn:'秋',winter:'冬'},halfYear:{first:'上半年',second:'下半年'},part:{early:'初/上旬',middle:'中/中旬',late:'末/下旬'}};
function endpointHTML(id,title){return `<div class="endpoint" id="${id}Group"><strong>${title}</strong><div class="form-grid"><label>精度<select id="${id}Precision">${selectOptions(T.precisions)}</select></label><label>年份<input type="number" id="${id}Year" min="1000" max="9998"></label><label id="${id}MonthRow">月份<input type="number" id="${id}Month" min="1" max="12"></label><label id="${id}DayRow">日期<input type="number" id="${id}Day" min="1" max="31"></label>${Object.entries(endpointOptions).map(([k,o])=>`<label id="${id}${k}Row">${k==='season'?'季节':k==='halfYear'?'半年':'时段'}<select id="${id}${k}">${selectOptions(o)}</select></label>`).join('')}</div></div>`}
$('timeType').innerHTML=selectOptions(T.types);$('timeCertainty').innerHTML=selectOptions(T.certainties);$('timeCalendar').innerHTML=selectOptions(T.calendars);$('timeEndpoints').innerHTML=endpointHTML('start','发生时间 / 起点')+endpointHTML('end','结束时间 / 区间上限');
function loadPoint(id,p){p=p||{year:Number(currentMonth().slice(0,4)),month:Number(currentMonth().slice(5)),precision:'month'};for(let [k,v] of Object.entries({Precision:p.precision,Year:p.year,Month:p.month??1,Day:p.day??1,season:p.season??'spring',halfYear:p.halfYear??'first',part:p.part??'early'}))$(id+k).value=v;}
function readPoint(id){let precision=$(id+'Precision').value,p={year:Number($(id+'Year').value),precision};if(['month','monthPart','day'].includes(precision))p.month=Number($(id+'Month').value);if(precision==='day')p.day=Number($(id+'Day').value);if(precision==='season')p.season=$(id+'season').value;if(precision==='half')p.halfYear=$(id+'halfYear').value;if(['yearPart','monthPart'].includes(precision))p.part=$(id+'part').value;return p}
function readTime(){let type=$('timeType').value,calendar=$('timeCalendar').value,unconverted=calendar!=='gregorian'&&$('unconverted').checked,has=type!=='unknown'&&!unconverted;let t={type,calendar,certainty:$('timeCertainty').value,originalText:$('timeOriginal').value.trim(),conversionBasis:calendar==='gregorian'?'':$('timeBasis').value.trim(),start:has?readPoint('start'):null,end:has&&['duration','uncertainRange'].includes(type)?readPoint('end'):null};T.validateTime(t);return t}
function refreshTimeEditor(){let type=$('timeType').value,other=$('timeCalendar').value!=='gregorian',unconverted=other&&$('unconverted').checked,has=type!=='unknown'&&!unconverted;$('unconvertedRow').hidden=!other||type==='unknown';$('conversionRow').hidden=!other||!has;$('startGroup').hidden=!has;$('endGroup').hidden=!has||!['duration','uncertainRange'].includes(type);for(let id of ['start','end']){let p=$(id+'Precision').value;for(let [k,show] of Object.entries({Month:['month','monthPart','day'].includes(p),Day:p==='day',season:p==='season',halfYear:p==='half',part:['yearPart','monthPart'].includes(p)}))$(id+k+'Row').hidden=!show;for(let input of $(id+'Group').querySelectorAll('input,select'))input.disabled=$(id+'Group').hidden||!!input.closest('label[hidden]');}try{let t=readTime(),w=T.windowOf(t);$('timePreview').textContent=T.label(t)+(w?` · 展示 ${w.startMonth} 至 ${w.endMonth}`:' · 不参与自动播放');$('timePreview').classList.remove('invalid')}catch(e){$('timePreview').textContent=e.message;$('timePreview').classList.add('invalid')}}
function loadTimeEditor(t){t=t||{type:'instant',calendar:'gregorian',certainty:'certain',originalText:'',conversionBasis:''};$('timeType').value=t.type;$('timeCalendar').value=t.calendar;$('timeCertainty').value=t.certainty;$('timeOriginal').value=t.originalText;$('timeBasis').value=t.conversionBasis;$('unconverted').checked=t.calendar!=='gregorian'&&!t.start;loadPoint('start',t.start);loadPoint('end',t.end);refreshTimeEditor()}
$('eventForm').addEventListener('input',refreshTimeEditor);$('eventForm').addEventListener('change',refreshTimeEditor);
function idGen(prefix){return prefix+Date.now().toString(36)+Math.random().toString(36).slice(2,8)}
$('addPlace').onclick=()=>{let name=$('newName').value.trim(),lon=Number($('newLon').value),lat=Number($('newLat').value);if(!name||!$('newLon').value||!$('newLat').value||!Number.isFinite(lon)||!Number.isFinite(lat)||Math.abs(lon)>180||Math.abs(lat)>90){$('formError').textContent='请填写有效的地点名称与经纬度。';return}let id=idGen('P');data.places[id]={id,name,modern:$('newModern').value.trim(),lon,lat,precision:'用户输入'};$('edPlace').innerHTML=options(data.places,v=>v.name+' · '+v.modern);$('edPlace').value=id;$('newPlace').open=false;$('formError').textContent='';save()};
$('eventForm').onsubmit=e=>{e.preventDefault();let time;try{time=readTime()}catch(err){$('formError').textContent=err.message;return}let v={...(getEvent(editing)||{}),id:editing||idGen('E'),sequence:getEvent(editing)?.sequence??(Math.max(0,...data.events.map(e=>e.sequence||0))+1),time,category:$('edCategory').value,subcategory:$('edSubcategory').value.trim(),threadId:$('edThread').value,placeId:$('edPlace').value,title:$('edTitle').value.trim(),personNames:[...new Set($('edPeople').value.split(/[、,，;；\n]+/).map(n=>n.trim()).filter(Boolean))],before:$('edBefore').value.trim(),event:$('edEvent').value.trim(),after:$('edAfter').value.trim(),...sourceUI.readEvent(),verification:'用户编辑 · 待校勘',notes:$('edNotes').value.trim(),mainline:{storylines:Array.from($('edMainStories').selectedOptions,o=>o.value),relation:$('edMainRelation').value,reason:$('edMainReason').value.trim(),factions:[...new Set($('edMainFactions').value.split(/[、,，;；\n]+/).map(n=>n.trim()).filter(Boolean))],review:$('edMainReviewed').checked?'confirmed':'pending'}};if(!v.mainline.reason&&v.mainline.relation!=='pending'){ $('formError').textContent='请说明主线纳入或排除理由。';return;}if(!v.mainline.reason)v.mainline.reason='待审核具体关联。';if(!v.title||!v.before||!v.event||!v.after){$('formError').textContent='标题、前因、经过、后果不能为空。';return}let i=data.events.findIndex(x=>x.id===v.id);if(i>=0&&['title','before','event','after','placeId','time'].some(k=>JSON.stringify(data.events[i][k])!==JSON.stringify(v[k]))){v.researchStatus='pending';for(let c of v.citations)c.verification='pending';if(data.events[i].mainline?.review==='confirmed')v.mainline.review='pending';}if(i>=0&&JSON.stringify(data.events[i].personNames)!==JSON.stringify(v.personNames)){delete v.personReferences;delete v.personRoles;}if(i>=0)data.events[i]=v;else data.events.push(v);save();$('editor').close();if($('library').open){renderLibrary()}focus(v.id,true)};
$('deleteEvent').onclick=()=>{if(!editing||!confirm('确定删除该事件？可通过导出的 JSON 恢复。'))return;data.events=data.events.filter(e=>e.id!==editing);selected=null;save();$('editor').close();if($('library').open)renderLibrary();render()};
function validate(v){if(!v||v.schemaVersion!==2||!v.threads||!v.places||!v.sources||!Array.isArray(v.events)||!v.calibration||!Array.isArray(v.calibration.params)||v.calibration.params.length!==6||!v.calibration.params.every(Number.isFinite)||!v.calibration['1857']?.homography)throw Error('不支持的数据格式');if(!Object.keys(v.threads).length||!Object.keys(v.places).length)throw Error('地点和脉络不能为空');let ids=new Set;for(let [k,p] of Object.entries(v.places)){if(!p||typeof p.name!=='string'||!Number.isFinite(p.lon)||!Number.isFinite(p.lat)||Math.abs(p.lon)>180||Math.abs(p.lat)>90)throw Error('地点格式错误：'+k)}for(let e of v.events){if(!e||typeof e.id!=='string'||ids.has(e.id)||!Object.hasOwn(v.threads,e.threadId)||!Object.hasOwn(v.places,e.placeId)||!['title','before','event','after'].every(k=>typeof e[k]==='string'&&e[k].trim())||!Array.isArray(e.sources))throw Error('事件格式错误或 ID 重复：'+e?.id);if(e.personNames!==undefined&&(!Array.isArray(e.personNames)||!e.personNames.every(n=>typeof n==='string'&&n.trim())))throw Error('人物关联格式错误：'+e.id);if(!e.mainline||!Object.hasOwn({direct:1,context:1,pending:1,none:1},e.mainline.relation)||typeof e.mainline.reason!=='string'||!Array.isArray(e.mainline.factions)||!e.mainline.factions.every(n=>typeof n==='string'&&n.trim())||!['initial','pending','confirmed'].includes(e.mainline.review))throw Error('主线归类格式错误：'+e.id);T.validateTime(e.time);ids.add(e.id)}return S.validate(v)}
$('query').oninput=renderLibrary;$('libThread').onchange=renderLibrary;$('libYear').onchange=renderLibrary;$('libMain').onchange=renderLibrary;$('libCategory').onchange=renderLibrary;$('libAdd').onclick=()=>openEditor();$('editBtn').onclick=()=>openEditor();$('searchBtn').onclick=openLibrary;$('helpBtn').onclick=()=>{setPlaying(false);$('help').showModal()};document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>$(b.dataset.close).close());$('export').onclick=()=>{let blob=new Blob([JSON.stringify(data,null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='events.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};$('import').onclick=()=>$('file').click();$('file').onchange=async e=>{try{let f=e.target.files[0];if(!f)return;let v=S.migrate(T.migrate(JSON.parse(await f.text())),original);migratePeople(v);migrateMainline(v);normalizeTaxonomy(v);validate(v);if(!confirm(`导入 ${v.events.length} 条记录并替换现有数据库？`))return;data=v;filters.clear();selected=null;save();render();$('libThread').innerHTML='<option value="">全部脉络</option>'+options(data.threads,t=>t.name);renderLibrary()}catch(err){alert('导入失败：'+err.message)}finally{e.target.value=''}};$('restore').onclick=()=>{if(!confirm('恢复初始数据库？当前修改将被覆盖。'))return;data=clone(original);filters.clear();selected=null;save();render();$('libThread').innerHTML='<option value="">全部脉络</option>'+options(data.threads,t=>t.name);renderLibrary()};
// Add-only, atomic cultural supplement. Existing user records are not overwritten.
function mergeCulture(base){
 const next=migrateMainline(migratePeople(clone(base))), additions=original.events.filter(e=>isSupplement(e.id)&&!next.events.some(v=>v.id===e.id));
 for(const e of additions){
  for(const [group,id] of [['threads',e.threadId],['places',e.placeId],...e.sources.map(id=>['sources',id]),...e.citations.map(c=>['passages',c.passageId])]){
   if(!Object.hasOwn(next[group],id))next[group][id]=clone(original[group][id]);
   else if(JSON.stringify(next[group][id])!==JSON.stringify(original[group][id]) && (group==='passages'||(group==='sources'&&(id.startsWith('C_')||id.startsWith('R2S_')||id.startsWith('QGS_')||id.startsWith('MLS_')))))throw Error('补编史料 ID 冲突：'+id+'；请先核对版本。');
  }
  next.events.push(clone(e));
 }
 normalizeTaxonomy(next);validate(next);return {next,count:additions.length};
}
$('addCulture').onclick=()=>{try{let r=mergeCulture(data);if(!r.count){alert('历史补编已经全部收录。');return}if(!confirm(`补入 ${r.count} 条历史补编事件及其缺失史料、地点和脉络？已有事件不覆盖。`))return;data=r.next;save();render();$('libThread').innerHTML='<option value="">全部脉络</option>'+options(data.threads,t=>t.name);renderLibrary();alert(`已补入 ${r.count} 条历史补编事件。`)}catch(err){alert(err.message)}};
// Keyboard navigation outside form inputs.
window.addEventListener('keydown',e=>{if(document.querySelector('dialog[open]')||/^(INPUT|TEXTAREA|SELECT|BUTTON)$/.test(document.activeElement.tagName))return;if(e.code==='Space'){e.preventDefault();setPlaying(!playing)}else if(e.key==='ArrowRight'){setPlaying(false);step(1)}else if(e.key==='ArrowLeft'){setPlaying(false);step(-1)}});
const sourceUI=S.mount({data:()=>data,save, pause:()=>setPlaying(false),view:id=>{if($('editor').open)$('editor').close();if($('library').open)$('library').close();focus(id,true)},refresh:()=>{renderDetail();if($('library').open)renderLibrary()}});$('sourceBtn').onclick=()=>sourceUI.open();
initMap();render();setPlaying(true);
