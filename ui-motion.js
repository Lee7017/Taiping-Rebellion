/* Presentation only. Observes rendered output; never changes atlas data, timing or navigation. */
(()=>{
  'use strict';
  const byId=id=>document.getElementById(id);
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const markerRoot=byId('mapMarkers'), viewport=byId('viewport'), list=byId('eventList'), play=byId('play');
  const ease='cubic-bezier(.2,.75,.25,1)';
  const duration=200;
  const active=new WeakMap();
  const layer=document.createElement('div');
  layer.className='motion-map-layer';
  layer.setAttribute('aria-hidden','true');
  layer.inert=true;
  viewport.append(layer);
  function animate(el,frames,ms=duration){
    if(!el||reduced.matches)return;
    active.get(el)?.cancel();
    const a=el.animate(frames,{duration:ms,easing:ease});
    active.set(el,a);
    a.finished.catch(()=>{}).finally(()=>{if(active.get(el)===a)active.delete(el)});
    return a;
  }
  function snapshot(){
    return new Map([...markerRoot.querySelectorAll('.bubble[data-pin]')].map(el=>{
      const pin=el.previousElementSibling;
      return [el.dataset.pin,{el,pin:pin?.classList.contains('pin')?pin:null}];
    }));
  }
  function scope(){
    return JSON.stringify([
      byId('monthTitle').textContent,
      byId('lensVal').textContent,
      [...byId('legend').querySelectorAll('[data-thread]')].map(e=>[e.dataset.thread,e.getAttribute('aria-pressed')]),
      byId('showUndetermined').getAttribute('aria-pressed')
    ]);
  }
  const chosen=markers=>[...markers].find(([,v])=>v.el.classList.contains('selected'))?.[0]||null;
  let previous=snapshot(),lastScope=scope(),lastSelection=chosen(previous);
  function ghost(node){
    if(!node||reduced.matches)return;
    const el=node.cloneNode(true);
    el.removeAttribute('id');el.removeAttribute('data-pin');el.removeAttribute('title');
    el.classList.remove('selected','sel');
    el.setAttribute('aria-hidden','true');el.tabIndex=-1;
    layer.append(el);
    const a=animate(el,[{opacity:1},{opacity:0}]);
    if(a)a.finished.catch(()=>{}).finally(()=>el.remove());else el.remove();
  }
  const fadeIn=el=>animate(el,[{opacity:0},{opacity:1}]);
  function update(){
    const next=snapshot(),nextScope=scope(),selection=chosen(next);
    const moving=viewport.classList.contains('dragging')||byId('ruler').classList.contains('dragging');
    if(!moving&&!reduced.matches){
      if(lastScope!==nextScope){
        layer.replaceChildren();
        for(const [id,old] of previous)if(!next.has(id)){ghost(old.el);ghost(old.pin)}
        for(const [id,item] of next)if(!previous.has(id)){fadeIn(item.el);fadeIn(item.pin)}
        animate(list,[{opacity:.4},{opacity:1}]);
      }
      if(selection&&selection!==lastSelection){
        const item=next.get(selection);
        const entering=lastScope!==nextScope&&!previous.has(selection);
        animate(item.el,[{scale:.96,opacity:entering?0:1},{scale:1,opacity:1}],180);
        animate(item.pin,[{boxShadow:'0 0 0 1px #292524aa,0 0 0 0px #29252444'},{boxShadow:'0 0 0 1px #292524aa,0 0 0 8px #29252400'}],650);
      }
    }else layer.replaceChildren();
    previous=next;lastScope=nextScope;lastSelection=selection;
  }
  // All mutations produced by one render are delivered as one microtask.
  const observer=new MutationObserver(update);
  for(const el of [markerRoot,list,byId('legend'),byId('monthTitle'),byId('lensVal'),byId('showUndetermined')]){
    observer.observe(el,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:['aria-pressed']});
  }
  let lastPlay='';
  function renderPlay(){
    const value=play.textContent.trim();
    if(play.firstElementChild?.classList.contains('motion-play-icon'))return;
    const space=value.indexOf(' ');
    if(space<0)return;
    const icon=document.createElement('span');
    icon.className='motion-play-icon';
    icon.textContent=value.slice(0,space);
    icon.setAttribute('aria-hidden','true');
    play.replaceChildren(icon,document.createTextNode(value.slice(space)));
    if(lastPlay&&lastPlay!==value)animate(icon,[{opacity:0,scale:.8},{opacity:1,scale:1}],140);
    lastPlay=value;
  }
  new MutationObserver(renderPlay).observe(play,{childList:true,characterData:true,subtree:true});
  renderPlay();
  reduced.addEventListener('change',()=>{if(reduced.matches){layer.replaceChildren();for(const el of [play.firstElementChild,list,...markerRoot.children])active.get(el)?.cancel()}});
})();
