/* Three-second, stroke-constrained gold-foil growth intro. Glyph data: components/ink-intro-glyphs.js (OFL 1.1). */
(() => {
'use strict';
const lines=['九州生气恃风雷','万马齐喑究可哀','我劝天公重抖擞','不拘一格降人才'];
let current=null;
const clamp=x=>Math.max(0,Math.min(1,x));
function smooth(a,b,x){const t=clamp((x-a)/(b-a));return t*t*(3-2*t);}
function hash(x,y){let n=Math.imul(x,374761393)+Math.imul(y,668265263);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967295;}
function noise(x,y){const i=Math.floor(x),j=Math.floor(y),u=smooth(0,1,x-i),v=smooth(0,1,y-j);return (hash(i,j)*(1-u)+hash(i+1,j)*u)*(1-v)+(hash(i,j+1)*(1-u)+hash(i+1,j+1)*u)*v;}
// Full-bleed, non-repeating aged paper. The low contrast surface stays dark
// enough for the poem but has visibly different broad and fine-scale texture.
function paperTexture(w,h){
  const tile=document.createElement('canvas'),scale=Math.min(1,700/Math.max(w,h));
  tile.width=Math.max(1,Math.round(w*scale));tile.height=Math.max(1,Math.round(h*scale));
  const ctx=tile.getContext('2d'),W=tile.width,H=tile.height,im=ctx.createImageData(W,H),d=im.data;
  const unit=Math.min(W,H);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const i=(y*W+x)*4,nx=x/unit,ny=y/unit;
    const cloud=noise(nx*3.8+12,ny*4.5+29);
    const stain=noise(nx*9+71,ny*10+13);
    const fibre=noise((x+y*.23)/1.4+3,(y-x*.08)/11+8);
    const crease=1-smooth(.015,.09,Math.abs(noise(nx*6+ny*1.8+15,ny*1.5+4)-.51));
    const v=Math.round(25+19*(cloud-.5)+9*(stain-.5)+10*(fibre-.5)+5*(hash(x+43,y+82)-.5)-7*crease);
    d[i]=Math.max(0,v+2);d[i+1]=Math.max(0,v);d[i+2]=Math.max(0,v-3);d[i+3]=255;
  }
  ctx.putImageData(im,0,0);
  // A few intermittent paper fibres / old scratches, not a grid or repeated tile.
  ctx.lineCap='round';
  for(let k=0;k<Math.round(W*H/430);k++){
    const x=hash(k+31,41)*W,y=hash(k+31,59)*H,l=(.004+.026*hash(k,72))*unit;
    ctx.strokeStyle=hash(k,13)>.5?'rgba(110,96,73,.12)':'rgba(0,0,0,.23)';
    ctx.lineWidth=.45+.65*hash(k,19);ctx.beginPath();ctx.moveTo(x,y);
    ctx.quadraticCurveTo(x+l*.15,y+l*.53,x+l*.38,y+l);ctx.stroke();
  }
  return tile.toDataURL();
}
// A separate ink impression and stationary foil remnants around the real
// outline. Both are baked once per resize; the glyph animation stays intact.
function surfaceLayers(mask,w,h,cell){
  const stamp=document.createElement('canvas');stamp.width=w;stamp.height=h;
  const sc=stamp.getContext('2d'),im=sc.createImageData(w,h);
  for(let i=3;i<mask.length;i+=4)im.data[i]=mask[i];
  sc.putImageData(im,0,0);
  const ink=document.createElement('canvas');ink.width=w;ink.height=h;
  const ic=ink.getContext('2d');
  // Offset, diffuse black ink around the calligraphy, with larger worn patches.
  ic.filter='blur('+Math.max(1,cell*.047)+'px)';ic.globalAlpha=.85;
  ic.drawImage(stamp,-cell*.032,cell*.039);
  ic.filter='blur('+Math.max(2,cell*.14)+'px)';ic.globalAlpha=.72;
  ic.drawImage(stamp,cell*.075,-cell*.035);
  ic.filter='none';ic.globalAlpha=1;
  for(let k=0;k<16;k++){
    const col=k%4,row=Math.floor(k/4);
    const x=w/2+(1.5-col)*1.4*cell+(hash(k,31)-.5)*cell*.8;
    const y=h/2+(row*1.85-2.75)*cell+(hash(k,41)-.5)*cell*.8;
    ic.save();ic.translate(x,y);ic.rotate((hash(k,91)-.5)*1.5);
    const rx=cell*(.28+.38*hash(k,11)),ry=cell*(.40+.50*hash(k,19));
    ic.scale(rx,ry);const g=ic.createRadialGradient(-.12,.1,.05,0,0,1);
    g.addColorStop(0,'rgba(0,0,0,.45)');g.addColorStop(.5,'rgba(0,0,0,.23)');g.addColorStop(1,'rgba(0,0,0,0)');
    ic.fillStyle=g;ic.fillRect(-1,-1,2,2);ic.restore();
  }
  const foil=document.createElement('canvas');foil.width=w;foil.height=h;
  const fc=foil.getContext('2d'),edges=Array.from({length:28},()=>[]);
  const at=(x,y)=>x>=0&&x<w&&y>=0&&y<h?mask[(y*w+x)*4+3]:0;
  for(let y=1;y<h-1;y++)for(let x=1;x<w-1;x++){
    if(at(x,y)<180||Math.min(at(x-1,y),at(x+1,y),at(x,y-1),at(x,y+1))>40)continue;
    const col=Math.max(0,Math.min(3,Math.round(1.5-(x+.5-w/2)/(1.4*cell))));
    const row=Math.max(0,Math.min(6,Math.round((y+.5-h/2)/(1.04*cell)+3)));
    edges[col*7+row].push([x,y]);
  }
  for(let g=0;g<28;g++){
    const points=edges[g];if(!points.length)continue;
    for(let k=0;k<7;k++){
      const seed=g*19+k,[x,y]=points[Math.floor(hash(seed,163)*points.length)];
      const angle=hash(seed,197)*Math.PI*2,dist=cell*(.022+.065*hash(seed,211));
      const px=x+Math.cos(angle)*dist,py=y+Math.sin(angle)*dist;
      if(at(Math.round(px),Math.round(py))>0)continue;
      const r=Math.max(.55,cell*(.006+.012*hash(seed,223)));
      fc.fillStyle=hash(seed,239)>.65?'rgba(179,137,70,.62)':'rgba(112,78,37,.54)';
      fc.beginPath();fc.moveTo(px-r,py-r*.3);fc.lineTo(px+r*.6,py-r*.7);
      fc.lineTo(px+r,py+r*.35);fc.lineTo(px-r*.3,py+r*.65);fc.closePath();fc.fill();
    }
  }
  // Clip the fragments to empty pixels of the original outline.
  fc.globalCompositeOperation='destination-out';fc.drawImage(stamp,0,0);
  return {ink:ink.toDataURL(),foil:foil.toDataURL()};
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
  const surface=surfaceLayers(mask,w,h,cell);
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
  return {surface,frame,offsets:Uint32Array.from(offsets),alphas:Uint8Array.from(alphas),fields:Float32Array.from(fields),glyphs:Uint8Array.from(glyphs),retreat:Float32Array.from(retreat),phase:'initial'};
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
  shade.style.backgroundSize='100% 100%';
  const ink=document.createElement('span'),foil=document.createElement('span');
  ink.dataset.inkSurface='';foil.dataset.inkFoil='';
  for(const layer of [ink,foil])layer.style.cssText='position:absolute;inset:0;display:block;pointer-events:none;background-size:100% 100%;background-repeat:no-repeat;opacity:0;';
  shade.append(ink,foil);
  const canvas=document.createElement('canvas');
  canvas.style.cssText='position:absolute;inset:0;display:block;width:100%;height:100%;opacity:1;';
  host.append(shade,canvas);document.body.append(host);
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  let prepared,raf=0,start=null,done=false,resolve,last=0;
  const result=new Promise(r=>resolve=r);
  function render(t){
    last=t;const time=3*clamp(t/duration);
    shade.style.opacity=String(1-ease(2.38,3,time));
    ink.style.opacity=String(.30+.70*ease(.12,1.42,time));
    foil.style.opacity=String(.82*ease(.45,1.59,time)*(1-ease(2.15,2.92,time)));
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
    try{
      prepared=prepare(ctx,canvas.width,canvas.height,paths);
      shade.style.backgroundImage='radial-gradient(ellipse at 52% 46%, transparent 20%, rgba(0,0,0,.48) 100%), url("'+paperTexture(canvas.width,canvas.height)+'")';
      ink.style.backgroundImage='url("'+prepared.surface.ink+'")';
      foil.style.backgroundImage='url("'+prepared.surface.foil+'")';
      render(last);
    }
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
