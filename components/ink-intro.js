/* Three-second, stroke-constrained gold-foil growth intro. Glyph data: components/ink-intro-glyphs.js (OFL 1.1). */
(() => {
'use strict';
const lines=['九州生气恃风雷','万马齐喑究可哀','我劝天公重抖擞','不拘一格降人才'];
let current=null;
const clamp=x=>Math.max(0,Math.min(1,x));
function smooth(a,b,x){const t=clamp((x-a)/(b-a));return t*t*(3-2*t);}
function hash(x,y){let n=Math.imul(x,374761393)+Math.imul(y,668265263);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967295;}
function noise(x,y){const i=Math.floor(x),j=Math.floor(y),u=smooth(0,1,x-i),v=smooth(0,1,y-j);return (hash(i,j)*(1-u)+hash(i+1,j)*u)*(1-v)+(hash(i,j+1)*(1-u)+hash(i+1,j+1)*u)*v;}
// A restrained, dark paper surface, baked once rather than animated noise.
function paperTexture(){
  const tile=document.createElement('canvas');tile.width=tile.height=256;
  const ctx=tile.getContext('2d'),im=ctx.createImageData(256,256),d=im.data;
  for(let y=0;y<256;y++)for(let x=0;x<256;x++){
    const i=(y*256+x)*4;
    const broad=noise(x/42+12,y/42+29),fibre=noise(x/1.8+3,y/12+8);
    const v=Math.round(16+8*(broad-.5)+5*(fibre-.5)+3*(hash(x+43,y+82)-.5));
    d[i]=v+1;d[i+1]=v;d[i+2]=Math.max(0,v-1);d[i+3]=255;
  }
  ctx.putImageData(im,0,0);return tile.toDataURL();
}
// Quintic ease-in-out: zero speed and acceleration at both ends.
function ease(a,b,x){const u=clamp((x-a)/(b-a));return u*u*u*(10+u*(-15+6*u));}
const glyphStarts=Array.from({length:28},(_,i)=>.20+.031*i+.020*Math.floor(i/7));
// Precompute a multi-source distance field inside each glyph. The front follows
// connected stroke pixels and cannot jump through empty space or another glyph.
function strokeGrowth(mask,w,h,cell,colGap,rowGap){
  const count=w*h,owner=new Int8Array(count);owner.fill(-1);
  const pixels=[];
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const i=y*w+x;if(!mask[i*4+3])continue;
    const col=Math.max(0,Math.min(3,Math.round(1.5-(x+.5-w/2)/colGap)));
    const row=Math.max(0,Math.min(6,Math.round((y+.5-h/2)/rowGap+3)));
    owner[i]=col*7+row;pixels.push(i);
  }
  const steps=[-1,1,-w,w,-w-1,-w+1,w-1,w+1];
  const queue=new Uint32Array(pixels.length),depth=new Uint16Array(count);
  let head=0,tail=0;
  for(const i of pixels){
    const id=owner[i];
    if(owner[i-1]!==id||owner[i+1]!==id||owner[i-w]!==id||owner[i+w]!==id){
      depth[i]=1;queue[tail++]=i;
    }
  }
  while(head<tail){
    const i=queue[head++];
    for(let k=0;k<4;k++){const j=i+steps[k];if(owner[j]===owner[i]&&!depth[j]){
      depth[j]=depth[i]+1;queue[tail++]=j;
    }}
  }
  // Select deep interior seeds in separated regions of each character.
  const tile=Math.max(3,Math.round(cell*.35)),stride=Math.ceil(w/tile),tiles=Math.ceil(h/tile)*stride;
  const picks=new Map(),minDepth=Math.max(1,Math.round(cell*.016));
  for(const i of pixels){
    if(depth[i]<minDepth)continue;
    const x=i%w,y=Math.floor(i/w),key=owner[i]*tiles+Math.floor(y/tile)*stride+Math.floor(x/tile);
    const score=depth[i]+.25*hash(x+53,y+97);
    if(!picks.has(key)||score>picks.get(key).score)picks.set(key,{i,score});
  }
  const distance=new Uint16Array(count);
  for(const {i} of picks.values())distance[i]=1;
  // Every detached dot or thin stroke needs a source of its own.
  const seen=new Uint8Array(count);
  for(const first of pixels){
    if(seen[first])continue;
    head=0;tail=1;queue[0]=first;seen[first]=1;
    let best=first,hasSeed=false;
    while(head<tail){
      const i=queue[head++];hasSeed=hasSeed||distance[i]===1;
      if(depth[i]>depth[best])best=i;
      for(const delta of steps){const j=i+delta;if(owner[j]===owner[i]&&!seen[j]){
        seen[j]=1;queue[tail++]=j;
      }}
    }
    if(!hasSeed)distance[best]=1;
  }
  head=0;tail=0;
  for(const i of pixels)if(distance[i])queue[tail++]=i;
  const extent=new Uint16Array(28);
  while(head<tail){
    const i=queue[head++],glyph=owner[i];
    extent[glyph]=Math.max(extent[glyph],distance[i]);
    for(const delta of steps){const j=i+delta;if(owner[j]===glyph&&!distance[j]){
      distance[j]=distance[i]+1;queue[tail++]=j;
    }}
  }
  const field=new Float32Array(count);
  for(const i of pixels){
    const glyph=owner[i],x=i%w,y=Math.floor(i/w);
    const travel=(distance[i]-1)/Math.max(1,extent[glyph]-1);
    field[i]=clamp(.94*travel+.06*noise(x/cell*9+11,y/cell*9+23));
  }
  return {field,owner};
}
function prepare(ctx,w,h,paths){
  const cell=Math.min(w/7.1,h/10.1),colGap=1.40*cell,rowGap=1.04*cell;
  ctx.clearRect(0,0,w,h);
  ctx.fillStyle='#fff';
  for(let r=0;r<4;r++)for(let c=0;c<7;c++){
    ctx.save();
    ctx.translate(w/2+(1.5-r)*colGap,h/2+(c-3)*rowGap);
    ctx.scale(cell/1000,-cell/1000);
    ctx.translate(-450,-398);
    ctx.fill(paths[r][c],'nonzero');
    ctx.restore();
  }
  const mask=ctx.getImageData(0,0,w,h).data, frame=ctx.createImageData(w,h),d=frame.data;
  const growth=strokeGrowth(mask,w,h,cell,colGap,rowGap);
  const offsets=[],alphas=[],fields=[],glyphs=[],retreat=[];
  const edgeStep=Math.max(1,Math.round(cell*.018));
  const alphaAt=(x,y)=>x>=0&&x<w&&y>=0&&y<h?mask[(y*w+x)*4+3]:0;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const i=(y*w+x)*4,a=mask[i+3];if(!a)continue;
    const nx=x/cell,ny=y/cell;
    const col=Math.max(0,Math.min(3,Math.round(1.5-(x+.5-w/2)/colGap)));
    const edge=1-Math.min(alphaAt(x-edgeStep,y),alphaAt(x+edgeStep,y),alphaAt(x,y-edgeStep),alphaAt(x,y+edgeStep))/255;
    // Uneven, directional abrasion is strongest on the stroke perimeter.
    const fibre=noise((nx+ny*.29)*56+col*13,(ny-nx*.15)*9+47);
    const wear=noise(nx*13+col*9,ny*13+82);
    const chip=smooth(.54,.87,.63*wear+.37*fibre)*edge;
    const dry=smooth(.72,.94,fibre*.72+wear*.28)*.55;
    const coverage=clamp(1-.86*chip-dry);
    const fade=clamp(.47*noise(nx*4.7+23,ny*4.7+19)+.24*noise(nx*15+83,ny*15+3)+.29*(1-edge));
    // Static antique foil: broad tonal patches, irregular folds and fine matte grain.
    // Work in glyph-relative coordinates so the finish scales with the calligraphy.
    const patina=noise(nx*4.1+31,ny*4.1+29);
    const fold=noise((nx+ny*.38)*14+51,(ny-nx*.22)*8+73);
    const fleck=noise(nx*38+103,ny*38+61);
    const grain=hash(x+811,y+409)-.5;
    const light=noise(nx*.8+col*3.7,ny*.7+15);
    const ridge=1-smooth(.025,.14,Math.abs(fold-.55));
    const tarnish=smooth(.48,.83,patina*.56+wear*.44);
    const tone=clamp(.50+.54*(patina-.5)+.32*(fold-.5)+.21*(fleck-.5)+.15*grain+.16*(light-.5)+.13*ridge+.09*edge-.31*tarnish-.12*dry);
    // Piecewise warm metal palette, from oxidized bronze to muted champagne gold.
    const k=tone<.55?tone/.55:(tone-.55)/.45;
    const lo=tone<.55?[113,76,34]:[190,147,76];
    const hi=tone<.55?[190,147,76]:[239,214,155];
    d[i]=Math.round(lo[0]+(hi[0]-lo[0])*k);
    d[i+1]=Math.round(lo[1]+(hi[1]-lo[1])*k);
    d[i+2]=Math.round(lo[2]+(hi[2]-lo[2])*k);
    offsets.push(i+3);alphas.push(Math.round(a*coverage));fields.push(growth.field[i/4]);
    glyphs.push(growth.owner[i/4]);retreat.push(fade);
  }
  ctx.clearRect(0,0,w,h);
  return {frame,offsets:Uint32Array.from(offsets),alphas:Uint8Array.from(alphas),fields:Float32Array.from(fields),glyphs:Uint8Array.from(glyphs),retreat:Float32Array.from(retreat),phase:'initial'};
}
function playInkIntro(options={}){
  current?.stop('replaced');
  const duration=Math.max(.5,Number(options.duration)||3);
  let paths;
  try{paths=lines.map(line=>[...line].map(ch=>{const path=window.AtlasInkGlyphs?.[ch];if(!path)throw Error('Missing glyph: '+ch);return new Path2D(path);}));}
  catch(e){console.error('Ink intro:',e);return Promise.resolve({reason:'asset-error'});}
  const host=document.createElement('div');
  host.setAttribute('aria-hidden','true');host.dataset.inkIntro='';
  host.style.cssText='position:fixed;inset:0;z-index:2147483647;isolation:isolate;overflow:hidden;pointer-events:auto;touch-action:none;';
  const shade=document.createElement('div');
  shade.style.cssText='position:absolute;inset:0;background:#101010;opacity:1;';
  shade.style.backgroundImage='radial-gradient(ellipse at center, transparent 12%, rgba(0,0,0,.35) 100%), url("'+paperTexture()+'")';
  const canvas=document.createElement('canvas');
  canvas.style.cssText='position:absolute;inset:0;display:block;width:100%;height:100%;opacity:1;';
  host.append(shade,canvas);document.body.append(host);
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  let prepared,raf=0,start=null,done=false,resolve,last=0;
  const result=new Promise(r=>resolve=r);
  function render(t){
    last=t;const time=3*clamp(t/duration);
    shade.style.opacity=String(1-ease(2.38,3,time));
    if(!prepared)return;
    const phase=time<.20?'initial':time<1.59?'appear':time<2.15?'hold':'retreat';
    if((phase==='initial'||phase==='hold')&&prepared.phase===phase)return;
    const {frame,offsets,alphas,fields,glyphs,retreat}=prepared,d=frame.data;
    // Each glyph has its own eased front: slow start, quick growth, slow finish.
    const progress=glyphStarts.map(a=>-.10+1.20*ease(a,a+.46,time));
    const loss=-.18+1.36*ease(2.15,2.86,time);
    for(let k=0;k<offsets.length;k++){
      const born=phase==='hold'||phase==='retreat'?1:smooth(fields[k]-.085,fields[k]+.085,progress[glyphs[k]]);
      const gone=phase==='retreat'?smooth(retreat[k]-.14,retreat[k]+.14,loss):0;
      d[offsets[k]]=Math.round(alphas[k]*born*(1-gone));
    }
    ctx.putImageData(frame,0,0);prepared.phase=phase;
  }
  function resize(){
    if(done)return;
    const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;
    const scale=Math.min(devicePixelRatio||1,1.5,1400/w,1000/h);
    canvas.width=Math.max(1,Math.round(w*scale));canvas.height=Math.max(1,Math.round(h*scale));
    try{prepared=prepare(ctx,canvas.width,canvas.height,paths);render(last);}
    catch(e){console.error('Ink intro:',e);stop('render-error');}
  }
  function stop(reason){
    if(done)return;done=true;cancelAnimationFrame(raf);
    window.removeEventListener('resize',resize);host.remove();
    if(current?.stop===stop)current=null;
    resolve({reason});document.dispatchEvent(new CustomEvent('inkintro:end',{detail:{reason}}));
  }
  current={stop};
  window.addEventListener('resize',resize);
  if(!ctx){stop('canvas-error');return result;}
  resize();
  function tick(now){
    if(done)return;
    if(start===null)start=now;
    const t=Math.min(duration,(now-start)/1000);
    try{render(t);}catch(e){console.error('Ink intro:',e);stop('render-error');return;}
    if(t>=duration)stop('finished');else raf=requestAnimationFrame(tick);
  }
  if(!done)raf=requestAnimationFrame(tick);
  return result;
}
window.playInkIntro=playInkIntro;
window.stopInkIntro=()=>current?.stop('skipped');
})();
