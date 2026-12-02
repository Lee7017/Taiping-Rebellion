/* Three-second, four-column antique-gold ink-bloom intro. Glyph data: components/ink-intro-glyphs.js (OFL 1.1). */
(() => {
'use strict';
const lines=['九州生气恃风雷','万马齐喑究可哀','我劝天公重抖擞','不拘一格降人才'];
let current=null;
const clamp=x=>Math.max(0,Math.min(1,x));
function smooth(a,b,x){const t=clamp((x-a)/(b-a));return t*t*(3-2*t);}
function hash(x,y){let n=Math.imul(x,374761393)+Math.imul(y,668265263);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967295;}
function noise(x,y){const i=Math.floor(x),j=Math.floor(y),u=smooth(0,1,x-i),v=smooth(0,1,y-j);return (hash(i,j)*(1-u)+hash(i+1,j)*u)*(1-v)+(hash(i,j+1)*(1-u)+hash(i+1,j+1)*u)*v;}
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
  const offsets=[],alphas=[],fields=[],columns=[];
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const i=(y*w+x)*4,a=mask[i+3];if(!a)continue;
    // Broad, coherent variation rather than high-frequency dissolving speckles.
    const nx=x/cell,ny=y/cell;
    const f=.62*noise(nx*3.4,ny*3.4)+.28*noise(nx*9.5+17,ny*9.5+17)+.10*noise(nx*21,ny*21);
    // Static antique foil: broad tonal patches, irregular folds and fine matte grain.
    // Work in glyph-relative coordinates so the finish scales with the calligraphy.
    const patina=noise(nx*4.1+31,ny*4.1+29);
    const fold=noise((nx+ny*.38)*14+51,(ny-nx*.22)*8+73);
    const fleck=noise(nx*38+103,ny*38+61);
    const grain=hash(x+811,y+409)-.5;
    const light=.5+.5*Math.cos((nx*.30+ny*.16)*Math.PI+1.1);
    const ridge=1-smooth(.025,.14,Math.abs(fold-.55));
    const tarnish=smooth(.62,.90,patina*.65+fleck*.35);
    const tone=clamp(.47+.42*(patina-.5)+.30*(fold-.5)+.17*(fleck-.5)+.13*grain+.12*(light-.5)+.11*ridge-.23*tarnish);
    // Piecewise warm metal palette, from oxidized bronze to muted champagne gold.
    const k=tone<.55?tone/.55:(tone-.55)/.45;
    const lo=tone<.55?[113,76,34]:[190,147,76];
    const hi=tone<.55?[190,147,76]:[239,214,155];
    d[i]=Math.round(lo[0]+(hi[0]-lo[0])*k);
    d[i+1]=Math.round(lo[1]+(hi[1]-lo[1])*k);
    d[i+2]=Math.round(lo[2]+(hi[2]-lo[2])*k);
    offsets.push(i+3);alphas.push(a);fields.push(f);
    columns.push(Math.max(0,Math.min(3,Math.round(1.5-(x+.5-w/2)/colGap))));
  }
  ctx.clearRect(0,0,w,h);
  return {frame,offsets:Uint32Array.from(offsets),alphas:Uint8Array.from(alphas),fields:Float32Array.from(fields),columns:Uint8Array.from(columns),settled:false};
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
  const canvas=document.createElement('canvas');
  canvas.style.cssText='position:absolute;inset:0;display:block;width:100%;height:100%;opacity:1;';
  host.append(shade,canvas);document.body.append(host);
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  let prepared,raf=0,start=null,done=false,resolve,last=0;
  const result=new Promise(r=>resolve=r);
  function render(t){
    last=t;const p=clamp(t/duration);
    shade.style.opacity=String(1-smooth(.70,1,p));
    canvas.style.opacity=String(1-smooth(.65,.96,p));
    if(!prepared||prepared.settled)return;
    const {frame,offsets,alphas,fields,columns}=prepared,d=frame.data;
    // Each vertical sentence blooms together; the next begins before it settles.
    const progress=Array.from({length:4},(_,r)=>-.18+1.36*clamp((p-.015-r*.10)/.23));
    for(let k=0;k<offsets.length;k++)d[offsets[k]]=Math.round(alphas[k]*smooth(fields[k]-.16,fields[k]+.16,progress[columns[k]]));
    ctx.putImageData(frame,0,0);
    prepared.settled=p>=.545;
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
