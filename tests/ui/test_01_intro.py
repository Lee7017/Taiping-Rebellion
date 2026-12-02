"""Atlas browser regression tests."""
import json
import pytest

@pytest.mark.parametrize("width,height", [(1440,1000),(390,844)])
def test_intro(browser, root, out, width, height):
    intro=browser.new_page(viewport={'width':width,'height':height},reduced_motion='no-preference',device_scale_factor=1)
    intro_errors=[]
    intro.on('pageerror',lambda e:intro_errors.append(str(e)))
    intro.clock.install(time="2026-12-02T00:00:00Z")
    intro.clock.pause_at("2026-12-02T00:00:01Z")
    intro.goto((root/'index.html').as_uri(),wait_until='load')
    intro.locator('[data-ink-intro]').wait_for(state='attached')
    assert intro.evaluate("playing && index===0 && document.querySelector('main').inert")
    assert intro.evaluate("Object.keys(window.AtlasInkGlyphs).length===28")
    # Sample the real animation at fixed times rather than using wall-clock sleeps.
    def glyph_alpha():
        return intro.locator('[data-ink-intro] canvas').evaluate("""c=>{
            const w=c.width,h=c.height,cell=Math.min(w/7.1,h/10.1),sum=Array(28).fill(0);
            const d=c.getContext('2d').getImageData(0,0,w,h).data;
            for(let y=0;y<h;y++)for(let x=0;x<w;x++){
                const r=Math.round(1.5-(x+.5-w/2)/(1.40*cell));
                const row=Math.round((y+.5-h/2)/(1.04*cell)+3);
                if(r>=0&&r<4&&row>=0&&row<7)sum[r*7+row]+=d[(y*w+x)*4+3];
            }
            return sum;
        }""")
    # The very first frame must contain all 28 completed glyphs.
    full=glyph_alpha()
    assert all(v>0 for v in full), (width,full)
    intro.clock.run_for(40)
    assert glyph_alpha()==full, (width,'entrance animation is not permitted')
    intro.clock.fast_forward(700)
    assert glyph_alpha()==full, (width,'the first second must remain still')
    assert intro.locator('[data-ink-intro] > div').evaluate("e=>getComputedStyle(e).backgroundColor")=='rgb(16, 16, 16)'
    stats=intro.locator('[data-ink-intro] canvas').evaluate("""c=>{
        const w=c.width,h=c.height,cell=Math.min(w/7.1,h/10.1);
        const d=c.getContext('2d').getImageData(0,0,w,h).data;
        const counts=Array(28).fill(0);let opaque=0,gold=0,min=255,max=0;
        for(let y=0;y<h;y++)for(let x=0;x<w;x++){
            const i=(y*w+x)*4;
            if(d[i+3]<=200)continue;
            opaque++;
            if(!(d[i]>d[i+1]+15&&d[i+1]>d[i+2]+20))continue;
            gold++;min=Math.min(min,d[i]);max=Math.max(max,d[i]);
            const col=Math.round(1.5-(x+.5-w/2)/(1.40*cell));
            const row=Math.round((y+.5-h/2)/(1.04*cell)+3);
            if(col>=0&&col<4&&row>=0&&row<7)counts[col*7+row]++;
        }
        return {opaque,gold,counts,range:max-min};
    }""")
    assert stats['opaque']>0 and stats['gold']/stats['opaque']>.98, (width,stats)
    assert min(stats['counts'])>12, (width,stats)
    assert stats['range']>25, (width,stats)
    assert intro.evaluate("playing && index===0 && document.querySelector('main').inert")
    # Check the non-text surface separately: real texture contrast, dark ink,
    # and sparse static foil fragments, with the original glyph canvas untouched.
    surface=intro.evaluate("""async () => {
        const shade=document.querySelector('[data-ink-intro] > div');
        const ink=shade.querySelector('[data-ink-surface]'),foil=shade.querySelector('[data-ink-foil]');
        async function stats(el){
            const src=getComputedStyle(el).backgroundImage.match(/url\\("?(data:image[^")]+)"?\\)/)[1];
            const img=new Image();img.src=src;await img.decode();
            const c=document.createElement('canvas');c.width=img.width;c.height=img.height;
            const ctx=c.getContext('2d');ctx.drawImage(img,0,0);
            const d=ctx.getImageData(0,0,c.width,c.height).data;
            let lo=255,hi=0,visible=0;
            for(let i=0;i<d.length;i+=4){if(d[i+3]>20){visible++;lo=Math.min(lo,d[i+1]);hi=Math.max(hi,d[i+1]);}}
            return {lo,hi,visible,total:c.width*c.height,opacity:+getComputedStyle(el).opacity};
        }
        return {paper:await stats(shade),ink:await stats(ink),foil:await stats(foil)};
    }""")
    assert surface['paper']['hi']-surface['paper']['lo']>=18, (width,surface)
    assert surface['ink']['visible']>100 and surface['ink']['opacity']>.9, (width,surface)
    assert 0<surface['foil']['visible']<surface['foil']['total']*.005 and surface['foil']['opacity']>.7, (width,surface)
    print(f'Ink surface {width}: {surface}',flush=True)
    intro.screenshot(path=str(out/('00-ink-intro.png' if width==1440 else '00-ink-intro-mobile.png')),animations='disabled')
    # Include compact review copies in CI logs; full PNGs are retained as artifacts.
    import base64
    preview=base64.b64encode(intro.screenshot(type='jpeg',quality=68,animations='disabled')).decode('ascii')
    for off in range(0,len(preview),2000):
        print(f'INK_REVIEW_{width}_{off:06d}:{preview[off:off+2000]}',flush=True)
    print(f'Ink intro {width}x{height}: {stats}',flush=True)
    # The full composition stays unchanged; only the parent opacity may change.
    host=intro.locator('[data-ink-intro]')
    def opacity():
        return float(host.evaluate("e=>getComputedStyle(e).opacity"))
    still_image=intro.screenshot(animations='disabled')
    intro.clock.fast_forward(200)
    assert opacity()==1 and glyph_alpha()==full
    assert intro.screenshot(animations='disabled')==still_image
    values=[]
    for i in range(10):
        intro.clock.fast_forward(200)
        values.append(opacity())
        assert glyph_alpha()==full, (width,'canvas was redrawn during exit')
        assert intro.evaluate("playing && index===0 && document.querySelector('main').inert")
        assert host.evaluate("""e=>getComputedStyle(e.querySelector('canvas')).filter==='none' &&
            getComputedStyle(e.firstElementChild).opacity==='1' &&
            getComputedStyle(e.querySelector('[data-ink-surface]')).opacity==='1' &&
            getComputedStyle(e.querySelector('[data-ink-foil]')).opacity==='0.82'""")
        if i in (1,4,8):
            intro.screenshot(path=str(out/f'00-ink-exit-{width}-{i}.png'),animations='disabled')
            preview=base64.b64encode(intro.screenshot(type='jpeg',quality=68,animations='disabled')).decode('ascii')
            for off in range(0,len(preview),2000):
                print(f'INK_EXIT_{width}_{i}_{off:06d}:{preview[off:off+2000]}',flush=True)
    assert all(0<b<a<1 for a,b in zip(values,values[1:])), (width,values)
    assert max(a-b for a,b in zip(values,values[1:]))<.16, (width,values)
    assert values[-1]<.05, (width,values)
    print(f'Crossfade {width}: {values}',flush=True)
    intro.clock.fast_forward(200)
    intro.locator('[data-ink-intro]').wait_for(state='detached',timeout=7000)
    assert intro.evaluate("playing && index===0 && !document.querySelector('main').inert")
    intro.clock.fast_forward(2700)
    assert intro.evaluate("index===0"), "first month must keep its full playback interval"
    assert not intro_errors, intro_errors
    intro.close()

def test_reduced_motion_intro(browser, root):
    reduced_intro=browser.new_page(reduced_motion='reduce')
    reduced_intro.goto((root/'index.html').as_uri(),wait_until='load')
    assert reduced_intro.locator('[data-ink-intro]').count()==0
    assert reduced_intro.evaluate("playing")
    reduced_intro.close()
