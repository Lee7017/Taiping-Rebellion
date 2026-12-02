/* Presentation only: one event sidebar with list and detail pages. */
(()=>{
 const main=document.querySelector('main'),narrow=matchMedia('(max-width: 900px)');
 const panel=document.getElementById('chronicleSidebar'),toggle=document.getElementById('toggleChronicle'),close=document.getElementById('chronicleClose'),back=document.getElementById('eventBack'),title=document.getElementById('eventPanelTitle'),list=document.getElementById('eventListPage'),detail=document.getElementById('eventDetailPage'),listScroll=list.querySelector('.chronicle-scroll'),detailScroll=detail.querySelector('.reading-pane');
 let scrollTop=0;
 function syncScrim(){main.classList.toggle('panel-open',narrow.matches&&!panel.classList.contains('collapsed'))}
 function setOpen(open){panel.classList.toggle('collapsed',!open);main.classList.toggle('chronicle-closed',!open);toggle.setAttribute('aria-expanded',String(open));toggle.setAttribute('aria-label',(open?'收起':'展开')+'事件栏');syncScrim()}
 function showList({reset=false,open=false}={}){if(reset)scrollTop=0;panel.dataset.page='list';list.hidden=false;detail.hidden=true;back.hidden=true;title.textContent='事件列表';listScroll.scrollTop=scrollTop;if(open)setOpen(true)}
 function showDetail({resetList=false}={}){if(resetList)scrollTop=0;else if(panel.dataset.page==='list')scrollTop=listScroll.scrollTop;panel.dataset.page='detail';list.hidden=true;detail.hidden=false;back.hidden=false;title.textContent='事件详情';detailScroll.scrollTop=0;setOpen(true)}
 window.EventSidebar={showList,showDetail,setOpen};
 toggle.addEventListener('click',()=>setOpen(panel.classList.contains('collapsed')));
 close.addEventListener('click',()=>setOpen(false));
 back.addEventListener('click',()=>showList({open:true}));
 setOpen(!narrow.matches);
 narrow.addEventListener('change',e=>setOpen(!e.matches));
 main.addEventListener('click',e=>{if(narrow.matches&&e.target===main)setOpen(false)});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&narrow.matches&&main.classList.contains('panel-open')&&!document.querySelector('dialog[open]'))setOpen(false)});
 const manage=document.getElementById('manageToggle'),actions=document.getElementById('manageActions');
 function setMenu(open){manage.setAttribute('aria-expanded',String(open));actions.classList.toggle('menu-open',open);}
 manage.addEventListener('click',()=>setMenu(!actions.classList.contains('menu-open')));
 actions.addEventListener('click',e=>{if(e.target.closest('button'))setMenu(false);});
 document.addEventListener('pointerdown',e=>{if(!e.target.closest('.head-tools'))setMenu(false);});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&actions.classList.contains('menu-open')){setMenu(false);manage.focus();}});

 /* ---------- 视角：级联菜单（一级视角 → 二级势力 → 三级脉络） ----------
    全景纪事：一级即选即用；
    人物志：一级 → 人名（二级直接是列表）；
    主线：一级 → 势力（二级，首项“全部势力”）→ 脉络（三级，首项“全部脉络”）。
    两列都能选“全部”，四种组合自由搭配。
    选项全部由现有的三个隐藏 select 生成，选中后派发 change，筛选逻辑一行没动。 */
 const lensBox=document.getElementById('lensMenu');
 if(lensBox){
  const trig=document.getElementById('lensTrigger'),
        pop=document.getElementById('lensPop'),
        l1=document.getElementById('lensL1'),
        l2=document.getElementById('lensL2'),
        l3=document.getElementById('lensL3'),
        val=document.getElementById('lensVal'),
        modeSel=document.getElementById('viewMode'),
        pSel=document.getElementById('personFilter'),
        sSel=document.getElementById('mainStory'),
        fSel=document.getElementById('mainFaction');
  const fire=el=>el.dispatchEvent(new Event('change'));
  const escHTML=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const optText=(sel,v)=>{const o=[...sel.options].find(o=>o.value===v);return o?o.textContent:''};
  const CHEV='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg>';
  let cur2=null,cur3=null,pendingFac='';

  function label(){
   if(viewMode==='people')return personFilter?'人物志 · '+personFilter:'人物志';
   if(viewMode==='main'){
    const f=mainFaction?optText(fSel,mainFaction):'',
          s=mainStory?optText(sSel,mainStory):'';
    if(f&&s)return '主线 · '+f+' · '+s;
    if(f)return '主线 · '+f;
    if(s)return '主线 · '+s;
    return '主线 · 太平天国';
   }
   return '全景纪事';
  }
  function sync(){
   const t=label();val.textContent=t;trig.title=t;
   l1.querySelectorAll('[data-lens]').forEach(b=>b.classList.toggle('is-on',b.dataset.lens===viewMode));
   l2.querySelectorAll('[data-fac]').forEach(b=>b.classList.toggle('is-on',(b.dataset.fac||'')===mainFaction));
   l3.querySelectorAll('[data-story]').forEach(b=>b.classList.toggle('is-on',(b.dataset.story||'')===mainStory));
  }
  function openPop(){pop.hidden=false;trig.setAttribute('aria-expanded','true');}
  function closePop(){pop.hidden=true;trig.setAttribute('aria-expanded','false');cur2=cur3=null;l2.hidden=l3.hidden=true;l2.innerHTML=l3.innerHTML='';}

  /* 二级：人物志=人名列表；主线=势力列表（首项“全部势力”，每行带右箭头） */
  function buildL2(which){
   if(!which){cur2=cur3=null;l2.hidden=l3.hidden=true;l2.innerHTML=l3.innerHTML='';return;}
   if(which===cur2&&!l2.hidden)return;
   cur2=which;cur3=null;l3.hidden=true;l3.innerHTML='';
   if(which==='people'){
    const names=[...pSel.options].filter(o=>o.value).map(o=>o.value);
    l2.innerHTML=`<input class="lens-search" type="search" placeholder="搜索人物（${names.length}）" aria-label="搜索人物">`
     +`<button type="button" data-pick=""${personFilter?'':' class="is-on"'}>全部人物</button>`
     +names.map(n=>`<button type="button" data-pick="${escHTML(n)}"${n===personFilter?' class="is-on"':''}>${escHTML(n)}</button>`).join('');
    const box=l2.querySelector('.lens-search');
    box.addEventListener('input',()=>{const q=box.value.trim();
     l2.querySelectorAll('[data-pick]').forEach(b=>{b.style.display=!q||b.textContent.includes(q)?'':'none'});});
   }else{
    pendingFac=mainFaction;
    const facs=[...fSel.options].filter(o=>o.value);
    l2.innerHTML='<div class="lens-sec">先选势力</div>'
     +`<button type="button" data-fac=""${mainFaction?'':' class="is-on"'}>全部势力${CHEV}</button>`
     +facs.map(o=>`<button type="button" data-fac="${escHTML(o.value)}"${o.value===mainFaction?' class="is-on"':''}>${escHTML(o.textContent)}${CHEV}</button>`).join('');
   }
   l2.hidden=false;
  }
  /* 三级：脉络列表，跟着二级里悬停/点选的势力一起生效 */
  function buildL3(){
   if(!l3.hidden)return;
   l3.innerHTML='<div class="lens-sec">再选脉络</div>'
    +`<button type="button" data-story=""${mainStory?'':' class="is-on"'}>全部脉络</button>`
    +[...sSel.options].filter(o=>o.value)
      .map(o=>`<button type="button" data-story="${escHTML(o.value)}"${o.value===mainStory?' class="is-on"':''}>${escHTML(o.textContent)}</button>`).join('');
   l3.hidden=false;
  }

  /* 只在真正切换大分类时才重置；已在主线内就保留另一维的选择 */
  function enterMain(){if(viewMode==='main')return;modeSel.value='main';fire(modeSel);}
  function pickAll(){modeSel.value='all';fire(modeSel);}
  function pickPerson(n){modeSel.value='people';fire(modeSel);if(n){pSel.value=n;fire(pSel);}}
  function pickFaction(v){enterMain();if(fSel.value!==v){fSel.value=v;fire(fSel);}
   if(mainStory){sSel.value='';fire(sSel);}}
  function pickMain(fac,story){enterMain();if(fSel.value!==fac){fSel.value=fac;fire(fSel);}
   if(story!==undefined&&sSel.value!==story){sSel.value=story;fire(sSel);}}

  trig.addEventListener('click',()=>{pop.hidden?openPop():closePop();});
  /* 一级只认点击：菜单一旦展开，指针在一级里怎么移动都不改变已展开的二三级，
     避免“想看第三列、手指划过一级就整片收回去”。 */
  l1.addEventListener('click',e=>{const b=e.target.closest('[data-lens]');if(!b)return;
   if(b.dataset.sub)buildL2(b.dataset.sub);else{closePop();pickAll();}});

  /* 二级仍是悬停出三级，但只做「展开」，不做「收起／换列」：
     三级已经在场时不再重建，指针划过哪一行只更新待生效的势力。 */
  l2.addEventListener('pointermove',e=>{
   if(cur2!=='main')return;
   const b=e.target.closest('[data-fac]');
   if(!b)return;
   pendingFac=b.dataset.fac||'';
   buildL3();
  },true);
  l2.addEventListener('click',e=>{
   const fac=e.target.closest('[data-fac]');
   if(fac){pendingFac=fac.dataset.fac||'';pickFaction(pendingFac);sync();buildL3();return;}
   const p=e.target.closest('[data-pick]');
   if(p){closePop();pickPerson(p.dataset.pick);}
  });

  l3.addEventListener('click',e=>{
   const b=e.target.closest('[data-story]');if(!b)return;
   closePop();pickMain(pendingFac||'',b.dataset.story);
  });
  document.addEventListener('pointerdown',e=>{if(!lensBox.contains(e.target))closePop();});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!pop.hidden){closePop();trig.focus();}});
  const baseRender=window.render;
  if(typeof baseRender==='function')window.render=function(){const out=baseRender.apply(this,arguments);sync();return out;};
  sync();
 }
})();
