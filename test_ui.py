"""Browser regression checks for the current atlas."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os, shutil
root = Path(__file__).resolve().parent
out = root / 'ui-screenshots'
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    chrome = shutil.which('google-chrome') or shutil.which('chromium')
    browser = p.chromium.launch(executable_path=chrome, headless=True, args=['--no-sandbox']) if chrome else p.chromium.launch(headless=True)
    # Check the real 28 glyph paths, gold material, timing and mobile layout.
    # Freeze the browser clock so the screenshot samples the fully revealed poem.
    for width,height in [(1440,1000),(390,844)]:
        intro=browser.new_page(viewport={'width':width,'height':height},reduced_motion='no-preference',device_scale_factor=1)
        intro_errors=[]
        intro.on('pageerror',lambda e:intro_errors.append(str(e)))
        intro.clock.install(time="2026-12-02T00:00:00Z")
        intro.clock.pause_at("2026-12-02T00:00:01Z")
        intro.goto((root/'index.html').as_uri(),wait_until='load')
        intro.locator('[data-ink-intro]').wait_for(state='attached')
        assert intro.evaluate("!playing && index===0")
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
        intro.clock.run_for(40)
        intro.clock.fast_forward(120)
        assert glyph_alpha()==[0]*28, width
        intro.clock.fast_forward(230)
        early=glyph_alpha()
        assert early[0]>0 and early[1]>0 and early[7:]==[0]*21, (width,early)
        intro.screenshot(path=str(out/f'00-ink-early-{width}.png'),animations='disabled')
        intro.clock.fast_forward(470)
        middle=glyph_alpha()
        assert all(middle[i]>=early[i] for i in range(28)), (width,middle,early)
        assert middle[7]>0 and middle[14]>0 and middle[27]==0, (width,middle)
        intro.screenshot(path=str(out/f'00-ink-reveal-{width}.png'),animations='disabled')
        import base64
        preview=base64.b64encode(intro.screenshot(type='jpeg',quality=68,animations='disabled')).decode('ascii')
        for off in range(0,len(preview),2000):
            print(f'INK_GROWTH_{width}_{off:06d}:{preview[off:off+2000]}',flush=True)
        intro.clock.fast_forward(930)
        full=glyph_alpha()
        assert all(v>0 for v in full) and all(0<early[i]<full[i] for i in (0,1)), (width,full,early)
        assert all(v<=f for v,f in zip(middle,full)), (width,middle,full)
        print(f'Glyph alpha {width}: early={early}; middle={middle}; full={full}',flush=True)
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
        assert intro.evaluate("!playing && index===0")
        intro.screenshot(path=str(out/('00-ink-intro.png' if width==1440 else '00-ink-intro-mobile.png')),animations='disabled')
        # Include compact review copies in CI logs; full PNGs are retained as artifacts.
        import base64
        preview=base64.b64encode(intro.screenshot(type='jpeg',quality=68,animations='disabled')).decode('ascii')
        for off in range(0,len(preview),2000):
            print(f'INK_REVIEW_{width}_{off:06d}:{preview[off:off+2000]}',flush=True)
        print(f'Ink intro {width}x{height}: {stats}',flush=True)
        intro.clock.fast_forward(240)
        assert glyph_alpha()==full, (width,'hold must be completely still')
        intro.clock.fast_forward(520)
        fading=glyph_alpha()
        assert 0<sum(fading)<sum(full)*.85, (width,fading,full)
        assert 0<float(intro.locator('[data-ink-intro] > div').evaluate("e=>getComputedStyle(e).opacity"))<1
        intro.screenshot(path=str(out/f'00-ink-retreat-{width}.png'),animations='disabled')
        intro.clock.fast_forward(650)
        intro.locator('[data-ink-intro]').wait_for(state='detached',timeout=7000)
        assert intro.evaluate("playing && index===0 && !document.querySelector('main').inert")
        assert not intro_errors, intro_errors
        intro.close()
    reduced_intro=browser.new_page(reduced_motion='reduce')
    reduced_intro.goto((root/'index.html').as_uri(),wait_until='load')
    assert reduced_intro.locator('[data-ink-intro]').count()==0
    assert reduced_intro.evaluate("playing")
    reduced_intro.close()
    page = browser.new_page(viewport={'width':1440,'height':1000}, device_scale_factor=1)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((root/'index.html').as_uri()+'?intro=0',wait_until='load')
    page.evaluate("setPlaying(false)")
    page.evaluate("focus('E004',true)")
    assert page.locator('#detail .detail-title').inner_text()=='永安建制'
    link=page.locator('#detail .scene [data-sl-field="event"]')
    popup=page.locator('#slCitationDialog')
    assert link.count()==1 and not popup.is_visible()
    assert link.evaluate("(e)=>e.parentElement.tagName==='P' && e.tagName==='SPAN' && getComputedStyle(e).display==='inline' && getComputedStyle(e).textDecorationStyle==='dashed'")
    assert link.inner_text()==page.evaluate("getEvent('E004').event")
    assert page.locator('#detail .sl-reference-list').count()==0
    assert page.locator('#detail button.sl-citation-link').count()==0
    assert '史料原文 ·' not in page.locator('#detail').inner_text()

    assert '主线审核与关联理由' not in page.locator('#detail').inner_text()
    assert '待人工审核' not in page.locator('#detail').inner_text()
    assert '史料与校勘' not in page.locator('#detail').inner_text()
    assert '受东王节制' in page.locator('#detail').inner_text()
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'01-event-collapsed.png'),full_page=True,animations='disabled')
    link.focus()
    page.keyboard.press('Enter')
    assert popup.is_visible()
    assert '俱受東王節制' in popup.inner_text()
    assert '洪秀全' not in popup.inner_text()
    assert '7912976' not in popup.inner_text()
    assert '维基文库电子转录本' not in popup.inner_text()
    assert '在线出处' not in popup.inner_text()
    assert popup.locator('.sl-event-attribution').first.inner_text().strip().startswith('查看馆藏')
    citation=popup.locator('[data-sl-open="TY_YONGAN_EDICT"]')
    cited_id=citation.get_attribute('data-sl-passage')
    assert cited_id
    citation.click()
    target=page.locator('#slReader .sl-cited-target')
    target.wait_for()
    assert target.count()==1 and target.get_attribute('data-passage-id')==cited_id
    assert target.locator('.sl-book-original').count()==1
    assert target.locator('.sl-translation').count()==1
    page.locator('[data-tab="info"]').click()
    assert '7912976' in page.locator('#slReader').inner_text()
    assert '洪秀全' in page.locator('#slReader').inner_text()
    page.evaluate("document.getElementById('sourceLibrary').close()")
    page.locator('#sourceLibrary').wait_for(state='hidden')
    assert not popup.is_visible()
    link.click()
    assert '原文定位' not in popup.inner_text()
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'02-source-popup.png'),full_page=True,animations='disabled')
    page.keyboard.press('Escape')
    popup.wait_for(state='hidden')
    page.evaluate("focus('E002',true)")
    assert page.locator('#detail [data-sl-field="event"]').count()==1
    assert page.locator('#detail .sl-event-fold').count()==0
    page.evaluate("focus('CULT_010',true)")
    assert page.locator('#detail .scene [data-sl-field="before"]').count()==1
    assert page.locator('#detail [data-sl-field="event"]').count()==0
    page.locator('#detail [data-sl-field="before"]').click()
    assert popup.is_visible() and popup.locator('.sl-event-original').count()==1
    popup.locator('[data-sl-citation-close]').click()
    page.evaluate("focus('E005',true)")
    page.locator('#detail [data-sl-field="event"]').click()
    assert popup.locator('.sl-event-original').count()==2
    popup.locator('[data-sl-citation-close]').click()
    page.evaluate("focus('E002',true)")
    assert '待考据' not in page.locator('#detail').inner_text()
    page.evaluate("changeMode('all'); focus(ATLAS_DATA.events.find(e=>e.time.type==='instant'&&e.time.start.precision==='year').id,true)")
    assert '月份未定' in page.locator('#eventList').inner_text()
    assert '历史背景 · 时间不详' not in page.locator('#eventList').inner_text()
    page.wait_for_timeout(300)
    for selector in ['.event-row.month-undetermined','#mapMarkers .bubble.month-undetermined','#mapMarkers .pin.month-undetermined']:
        el=page.locator(selector).first
        assert el.count(), selector
        page.wait_for_function("s=>{const e=document.querySelector(s);return e&&getComputedStyle(e).opacity==='1'}",arg=selector)
        style=el.evaluate("(e)=>({background:getComputedStyle(e).backgroundColor,opacity:getComputedStyle(e).opacity})")
        assert ('0.5' in style['background'] or '50%' in style['background']) and style['opacity']=='1', (selector,style)
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'03-month-undetermined.png'),full_page=True,animations='disabled')
    page.evaluate("focus('E001',true)")
    page.locator('#detail .scene [data-sl-field="event"]').click()
    assert popup.is_visible()
    assert '狡猾凶悍，在各路叛军中居首' in popup.inner_text()
    assert '撰史者' not in popup.inner_text()
    assert '清方史书带有贬义' not in popup.inner_text()
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'04-jintian-translation.png'),full_page=True,animations='disabled')
    popup.locator('[data-sl-citation-close]').click()
    # Current-format database: validate, persist, reload and round-trip imports.
    assert page.evaluate("validate(data) && data.schemaVersion===7")
    assert page.evaluate("Object.values(data.passages).every(p=>!('chapter' in p)&&p.locator.trim())")
    assert page.evaluate("""() => {const d=clone(data);d.schemaVersion=6;for(const p of Object.values(d.passages))p.chapter='正文';const p=Object.values(d.passages)[0];p.chapter='测试卷';const migrated=AtlasSources.migrateV6(d);return validate(migrated)&&migrated.passages[p.id].locator==='测试卷 · '+p.locator&&d.schemaVersion===6;}""")
    assert page.evaluate("""() => {
      const d=clone(data),p=Object.values(d.passages)[0];p.documentId='missing';
      try{validate(d);return false}catch(e){return true}
    }""")
    assert page.evaluate("data.events.length===306 && Object.keys(data.passages).length===306 && data.events.reduce((n,e)=>n+e.references.length,0)===333")
    assert page.evaluate("Object.keys(data.persons).length===107 && Object.keys(data.factions).length===10 && Object.keys(data.documents).length===174 && !('chapters' in data) && !('sources' in data)")
    assert page.evaluate("data.events.every(e=>e.references.length>0 && e.references.every(r=>Object.keys(r).every(k=>['passageId','supports','claim','personIds'].includes(k)) && data.passages[r.passageId].originalText.trim()))")
    assert page.evaluate("""() => {
      const d=clone(data);d.events[0].references=[{sourceId:'Q401',supports:['event'],claim:'测试'}];
      try{validate(d);return false}catch(e){return true}
    }""")
    assert page.evaluate("""() => {
      const d=clone(data);d.passages[d.events[0].references[0].passageId].originalText='';
      try{validate(d);return false}catch(e){return true}
    }""")
    assert page.evaluate("""() => {
      const d=clone(data);const incoming={schemaVersion:7,documents:d.documents,passages:d.passages};
      return AtlasSources.merge(d,incoming).addedD===0
    }""")
    assert page.evaluate("Object.keys(data.storylines).length===37 && data.events.every(e=>e.storylineIds.length&&e.storylineIds.every(id=>data.storylines[id]))")
    page.evaluate("openEditor('E148')")
    assert page.locator('#edStorylines').evaluate("(e)=>Array.from(e.selectedOptions,o=>o.value)") == page.evaluate("getEvent('E148').storylineIds")
    assert page.evaluate("""() => Array.from(document.getElementById('slCitationSource').options).filter(o=>o.value).every(o=>Object.values(data.passages).some(p=>p.documentId===o.value))""")
    page.locator('#slCitationSource').select_option('book-jishi')
    page.locator('#slCitationPassage').select_option('')
    page.once('dialog',lambda d:d.accept())
    before=page.evaluate("JSON.stringify(sourceUI.readEvent())")
    page.locator('#slCitationAdd').click()
    assert page.evaluate("JSON.stringify(sourceUI.readEvent())")==before
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'19-reference-editor.png'),full_page=True,animations='disabled')
    page.locator('#editor [data-close="editor"]').first.click()
    page.evaluate("openLibrary()")
    page.locator('#libThread').select_option('rise')
    assert page.locator('#libResults .lib-title').filter(has_text='太平军进入象州').count() == 1
    page.locator('#libThread').select_option('')
    page.locator('#library [data-close="library"]').first.click()
    assert page.evaluate("JSON.stringify(data.events)===JSON.stringify(ATLAS_DATA.events)")
    assert page.evaluate("""() => {
      const d=clone(data);d.schemaVersion=5;
      try{validate(d);return false}catch(e){return true}
    }""")
    assert page.evaluate("""() => {
      const d=clone(data);d.unrecognizedField={};
      try{validate(d);return false}catch(e){return true}
    }""")
    assert page.evaluate("""() => {
      const d=clone(data);Object.values(d.places)[0].unrecognizedField=1;
      try{validate(d);return false}catch(e){return true}
    }""")
    page.evaluate("getEvent('E002').notes='当前格式本地编辑测试';save()")
    page.reload(wait_until='load')
    page.evaluate("setPlaying(false)")
    assert page.evaluate("getEvent('E002').notes")=='当前格式本地编辑测试'
    assert page.evaluate("validate(data)")
    page.evaluate("openLibrary()")
    page.once('dialog',lambda d:d.accept())
    page.locator('#file').set_input_files(str(root/'events.json'))
    page.wait_for_function("getEvent('E002').notes===ATLAS_DATA.events.find(e=>e.id==='E002').notes")
    assert page.evaluate("JSON.stringify(data.events)===JSON.stringify(ATLAS_DATA.events)")
    assert page.evaluate("validate(data)")
    page.evaluate("document.getElementById('library').close()")
    page.evaluate("changeMode('all');openLibrary()")
    page.locator('#libMain').select_option('included')
    assert '待人工审核' not in page.locator('#libResults').inner_text()
    assert page.evaluate("data.events.filter(isMain).length") == 233
    page.locator('#libMain').select_option('none')
    assert '暂不纳入' not in page.locator('#libResults').inner_text()
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'05-mainline-filter.png'),full_page=True,animations='disabled')
    page.evaluate("document.getElementById('library').close();openEditor('E001')")
    assert page.locator('#edMainRelation').input_value()=='included'
    assert page.locator('#edMainReviewed').count()==0
    assert page.locator('#edSubcategory').count()==0
    assert page.locator('#slEventStatus').count()==0
    page.evaluate("document.getElementById('editor').close()")
    page.evaluate("focus('E001',true)")
    detail=page.locator('#detail')
    assert detail.locator('.detail-facts dt').all_text_contents()==['时间','地点']
    assert '人物角色与说明' not in detail.inner_text()
    detail.locator('[data-sl-field="event"]').click()
    assert popup.is_visible()
    popup.locator('[data-sl-citation-close]').click()
    assert '其他参考文献' not in detail.inner_text()
    assert '参考文献（' not in detail.inner_text()
    assert page.evaluate("Object.values(data.documents).filter(b=>b.title==='清史稿').length")==2
    assert page.evaluate("Object.values(data.passages).filter(p=>p.documentId==='book-qing'&&p.locator.startsWith('卷475')).length")>=2
    assert page.evaluate("getEvent('E008').references.some(c=>data.passages[c.passageId].documentId==='TY_TAO_HU')")
    page.evaluate("sourceUI.open()")
    assert page.locator('#slDirectory').is_visible() and not page.locator('#slDetail').is_visible()
    page.locator('#slQuery').fill('清史稿')
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'06-source-directory.png'),full_page=True,animations='disabled')
    page.locator('[data-book="book-qing"]').click()
    assert not page.locator('#slDirectory').is_visible() and page.locator('#slDetail').is_visible()
    assert page.locator('#slChapter').count()==0
    assert page.locator('#slReader [data-passage-id]').count()==page.evaluate("Object.values(data.passages).filter(p=>p.documentId==='book-qing').length")
    assert '卷475' in page.locator('#slReader').inner_text() and '卷401' in page.locator('#slReader').inner_text()
    assert '白话译文' in page.locator('#slReader').inner_text()
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'07-source-reader.png'),full_page=True,animations='disabled')
    page.locator('[data-tab="events"]').click()
    assert '金田起义' in page.locator('#slReader').inner_text()
    page.locator('[data-tab="info"]').click()
    assert '卷475' in page.locator('#slReader').inner_text()
    assert page.locator('#slBack').inner_text().strip()=='返回史料库'
    page.locator('#slBack').click()
    assert page.locator('#slQuery').input_value()=='清史稿'
    page.locator('#slQuery').fill('卷475')
    assert page.locator('[data-book="book-qing"]').count()==1
    page.locator('#slQuery').fill('清史稿')
    page.evaluate("document.getElementById('sourceLibrary').close();sourceUI.open('book-qing','Q401-p001')")
    assert page.locator('#slChapter').count()==0
    page.locator('#slReader [data-passage-id="Q401-p001"].sl-cited-target').wait_for()
    assert '狡悍為諸賊冠' in page.locator('#slReader').inner_text()
    page.locator('[data-tab="info"]').click()
    page.locator('[data-edit-document="book-qing"]').click()
    assert page.locator('#sf_title').input_value()=='清史稿'
    assert page.locator('#sf_edition').input_value()=='维基文库电子转录本'
    assert page.locator('#sf_isComplete').count()==0
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'20-source-editor.png'),full_page=True,animations='disabled')
    page.locator('#slSourceEditor [data-close="slSourceEditor"]').last.click()
    page.locator('[data-tab="text"]').click()
    page.locator('[data-passage-id="Q401-p001"] summary').click()
    page.locator('[data-pe="Q401-p001"]').click()
    assert page.locator('#pf_chapter').count()==0
    assert page.locator('#pf_locator').input_value()==page.evaluate("data.passages['Q401-p001'].locator")
    assert page.locator('#pf_url').input_value()==page.evaluate("data.passages['Q401-p001'].url")
    assert page.locator('#pf_kind').count()==0
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'21-passage-editor.png'),full_page=True,animations='disabled')
    page.locator('#slPassageEditor [data-close="slPassageEditor"]').last.click()
    page.evaluate("document.getElementById('sourceLibrary').close();sourceUI.open('C_HAIGUO')")
    page.locator('[data-tab="events"]').click()
    assert '海国图志' in page.locator('#slReader').inner_text()
    page.evaluate("document.getElementById('sourceLibrary').close();sourceUI.open('AIGUN')")
    assert '额尔古讷河' in page.locator('#slReader').inner_text()
    page.locator('[data-tab="events"]').click()
    assert '瑷珲条约' in page.locator('#slReader').inner_text()
    page.evaluate("document.getElementById('sourceLibrary').close();changeMode('all');focus('E138',true)")
    assert page.locator('#mapMarkers .month-undetermined').count()>0
    n=page.locator('#eventList .month-undetermined').count()
    assert n>0
    page.locator('#showUndetermined').click()
    assert page.locator('#showUndetermined').get_attribute('aria-pressed')=='false'
    assert page.locator('.legend-dock #showUndetermined').count()==1
    assert page.locator('#viewport #showUndetermined').count()==0
    assert page.locator('#showUndetermined').inner_text().strip()=='月份未定'
    assert page.locator('#mapMarkers .month-undetermined').count()==0
    assert page.locator('#eventList .month-undetermined').count()==n
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'08-map-undetermined-hidden.png'),full_page=True,animations='disabled')
    page.locator('#showUndetermined').click()
    assert page.locator('#mapMarkers .month-undetermined').count()>0
    assert page.evaluate("getEvent('QG_002').time.start.month===10&&getEvent('QG_002').time.start.day===11")
    assert page.evaluate("data.events.every(e=>e.references.length&&e.references.every(r=>data.passages[r.passageId].originalText.trim()))")
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'09-map-undetermined-visible.png'),full_page=True,animations='disabled')
    page.evaluate("changeMode('all');focus('E001',true)")
    assert page.locator('main > aside').count()==1
    assert page.locator('#eventDetailPage').is_visible() and not page.locator('#eventListPage').is_visible()
    assert page.locator('#eventPanelTitle').inner_text()=='事件详情'
    assert page.locator('#chronicleClose').count()==0
    assert page.locator('#eventBack').inner_text().strip()=='返回列表'
    assert page.locator('[data-tag-mode="main"]').count()==1
    assert page.locator('[data-tag-mode="people"]').count()==1
    assert all(not t.startswith('#') for t in page.locator('#detail .subtag').all_text_contents())
    month=page.evaluate("currentMonth()")
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'10-unified-event-detail.png'),full_page=True,animations='disabled')
    page.locator('#eventBack').click()
    assert page.locator('#eventListPage').is_visible() and not page.locator('#eventDetailPage').is_visible()
    assert page.locator('#eventPanelTitle').inner_text()=='事件列表'
    assert page.evaluate("currentMonth()")==month
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'11-unified-event-list.png'),full_page=True,animations='disabled')
    page.locator('#eventList [data-event="E001"]').click()
    assert page.locator('#eventDetailPage').is_visible()
    page.locator('#detail [data-faction="太平天国"]').click()
    assert page.locator('#eventListPage').is_visible() and page.evaluate("viewMode==='main'&&mainFaction==='太平天国'")
    page.locator('#toggleChronicle').click()
    assert page.locator('#chronicleSidebar').evaluate("(e)=>e.classList.contains('collapsed')")
    page.locator('#toggleChronicle').click()
    page.locator('#eventListPage').wait_for(state='visible')
    page.wait_for_function("document.getElementById('chronicleSidebar').getBoundingClientRect().width > 330")
    assert page.locator('#toggleChronicle').get_attribute('aria-expanded')=='true'
    page.evaluate("changeMode('all');focus('E001',true)")
    page.locator('#eventBack').click()
    page.locator('#mapMarkers .bubble[data-pin="E001"]').click(timeout=15000)
    assert page.locator('#eventDetailPage').is_visible()
    page.set_viewport_size({'width':390,'height':844})
    page.wait_for_function("document.getElementById('chronicleSidebar').classList.contains('collapsed')")
    page.evaluate("focus('E001',true)")
    page.locator('#eventDetailPage').wait_for(state='visible')
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'12-unified-mobile-detail.png'),full_page=True,animations='disabled')
    page.locator('#eventBack').click()
    assert page.locator('#eventListPage').is_visible()
    page.locator('#toggleChronicle').click()
    page.locator('#chronicleSidebar').wait_for(state='hidden')
    page.locator('#toggleChronicle').click()
    page.locator('#eventListPage').wait_for(state='visible')
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'13-unified-mobile-list.png'),full_page=True,animations='disabled')
    page.locator('#eventList [data-event="E001"]').click()
    page.locator('#eventDetailPage').wait_for(state='visible')
    page.locator('#eventBack').click()
    page.locator('#toggleChronicle').click()
    page.locator('#chronicleSidebar').wait_for(state='hidden')
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'14-unified-mobile-map.png'),full_page=True,animations='disabled')
    page.set_viewport_size({'width':1440,'height':1000})
    page.wait_for_function("!document.getElementById('chronicleSidebar').classList.contains('collapsed')")
    page.evaluate("changeMode('all');focus('E148',true)")
    page.locator('#eventDetailPage').wait_for(state='visible')
    page.wait_for_function("document.querySelector('#detail .detail-title')?.innerText==='太平军进入象州'")
    assert page.locator('#detail .detail-title').inner_text()=='太平军进入象州'
    assert page.locator('#detail .detail-kicker').inner_text()=='军事'
    assert '军事行动' not in page.locator('#detail .detail-head').inner_text()
    assert page.locator('#detail .detail-facts dt').all_text_contents()==['时间','地点']
    assert page.locator('#detail .fact-sub').inner_text()=='今广西象州县'
    assert page.locator('#detail .fact-sub').evaluate("(e)=>getComputedStyle(e).display")=='inline'
    assert page.locator('#detail .detail-head').evaluate("(e)=>getComputedStyle(e).display")=='flex'
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'15-compact-event-header-desktop.png'),full_page=True,animations='disabled')
    page.set_viewport_size({'width':390,'height':844})
    page.wait_for_function("document.getElementById('chronicleSidebar').classList.contains('collapsed')")
    page.evaluate("focus('E148',true)")
    page.locator('#eventDetailPage').wait_for(state='visible')
    assert page.locator('#eventDetailPage').is_visible()
    assert page.locator('#detail .detail-head').evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
    assert page.locator('#detail .detail-facts').evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'16-compact-event-header-mobile.png'),full_page=True,animations='disabled')
    page.locator('#detail [data-sl-field="event"]').click()
    assert popup.is_visible()
    assert popup.evaluate("e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight}")
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'17-source-popup-mobile.png'),full_page=True,animations='disabled')
    popup.locator('[data-sl-citation-close]').click()
    # Locate a late passage in a flat document, including multiple paragraphs at the same locator.
    page.evaluate("""() => {
      const e=getEvent('E004'), c=e.references[0], p=data.passages[c.passageId];
      for(let i=0;i<30;i++){const id='ui-test-'+i;data.passages[id]={...p,id,originalText:'测试段落 '+i+' '+p.originalText}}
      const id='ui-test-last';data.passages[id]={...p,id,originalText:'最后定位测试 '+p.originalText};
      e.references=[{...c,passageId:id}];focus(e.id,true)
    }""")
    page.locator('#detail [data-sl-field="event"]').click()
    popup.locator('[data-sl-open]').first.click()
    target=page.locator('#slReader .sl-cited-target')
    target.wait_for()
    assert target.count()==1 and target.get_attribute('data-passage-id')=='ui-test-last'
    page.wait_for_function("""() => {
      const r=document.getElementById('slReader'),t=r.querySelector('.sl-cited-target');
      if(!t)return false;
      const a=r.getBoundingClientRect(),b=t.getBoundingClientRect();
      return r.scrollTop>0&&b.top>=a.top-2&&b.top<a.bottom-32
    }""")
    page.wait_for_timeout(400)
    page.screenshot(path=str(out/'18-located-passage-mobile.png'),full_page=True)
    page.evaluate("document.getElementById('sourceLibrary').close();sourceUI.open()")
    assert page.locator('#slDirectory').is_visible()
    assert not page.locator('#slReader .sl-cited-target:visible').count()
    # Verify that the merged map filter cannot collide with the map attribution.
    page.evaluate("document.getElementById('sourceLibrary').close();EventSidebar.setOpen(false)")
    for width in (280,320,360,390,430,600,768,900,1024,1440):
        page.set_viewport_size({'width':width,'height':844})
        page.evaluate("EventSidebar.setOpen(false)")
        page.locator('#showUndetermined').wait_for(state='visible')
        assert page.locator('.map-panel').evaluate("""e=>{
          const a=e.querySelector('.map-caption').getBoundingClientRect(),
                b=e.querySelector('.legend-dock').getBoundingClientRect();
          return a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top;
        }"""), width
        if width<=900:
            assert page.locator('.map-panel').evaluate("""e=>{
              const p=e.getBoundingClientRect(), l=e.querySelector('.legend-dock').getBoundingClientRect(),
                    c=e.querySelector('.map-caption').getBoundingClientRect();
              return Math.abs(l.top-p.top-8)<1 && Math.abs(l.left-p.left-8)<1 &&
                     Math.abs(c.top-l.top)<1 && Math.abs(p.right-c.right-8)<1;
            }"""), width
    # A pointer crossing another faction on its way to the story column
    # must not change the explicitly clicked faction (including the empty "all" value).
    for width,height in ((1440,1000),(390,844)):
        lens=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        lens.on('pageerror',lambda e:errors.append(str(e)))
        lens.goto((root/'index.html').as_uri()+'?intro=0',wait_until='load')
        lens.evaluate("setPlaying(false)")
        pairs=lens.evaluate("""()=>{const f=[...document.getElementById('mainFaction').options].find(o=>o.value).value;
          const s=[...document.getElementById('mainStory').options].find(o=>o.value).value;
          return [['',''],[f,''],['',s],[f,s],['','']]}""")
        for fac,story in pairs:
            lens.locator('#lensTrigger').click()
            lens.locator('#lensL1 [data-lens="main"]').click()
            lens.locator('#lensL2 [data-fac='+json.dumps(fac,ensure_ascii=False)+']').click()
            other=next(v for v in lens.locator('#lensL2 [data-fac]').evaluate_all("es=>es.map(e=>e.dataset.fac)") if v!=fac and v)
            other_button=lens.locator('#lensL2 [data-fac='+json.dumps(other,ensure_ascii=False)+']')
            other_button.hover()
            # Hover must not alter the active value or the highlighted faction.
            assert lens.evaluate("mainFaction")==fac, (width,fac,other)
            assert lens.locator('#lensL2 [data-fac].is-on').get_attribute('data-fac')==fac
            lens.locator('#lensL3 [data-story='+json.dumps(story,ensure_ascii=False)+']').click()
            assert lens.evaluate("[viewMode,mainFaction,mainStory]")==['main',fac,story], (width,fac,story)
            assert lens.evaluate("""([f,s])=>JSON.stringify(matching().map(e=>e.id))===JSON.stringify(data.events.filter(e=>isMain(e)&&(!f||factionsOf(e).includes(f))&&(!s||e.storylineIds.includes(s))).map(e=>e.id))""",[fac,story]), (width,fac,story)
        lens.screenshot(path=str(out/f'lens-all-factions-{width}.png'),animations='disabled')
        lens.close()
    print('Main lens: all four faction/story combinations survive pointer movement on desktop and mobile.')
    # UI-specific visual regression: stable state, native select arrows, and narrow layouts.
    for width,height in ((320,667),(390,844),(768,1024),(1024,768),(1440,1000),(1920,1080)):
        visual=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        visual.on('pageerror',lambda e:errors.append(str(e)))
        visual.goto((root/'index.html').as_uri()+'?intro=0',wait_until='load')
        visual.evaluate("setPlaying(false);focus('E001',true)")
        def fits(selector):
            assert visual.locator(selector).evaluate("""e=>{const r=e.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&r.width>0}"""), (width,selector)
        def no_overflow(selector):
            assert visual.locator(selector).evaluate("e=>e.scrollWidth<=e.clientWidth+2"), (width,selector)
        def arrows():
            assert visual.evaluate("""()=>[...document.querySelectorAll('select:not([multiple])')].filter(e=>e.getClientRects().length).every(e=>getComputedStyle(e).backgroundRepeat==='no-repeat')"""), width
        visual.locator('#eventDetailPage').wait_for(state='visible')
        no_overflow('#detail .detail-head')
        no_overflow('#detail .detail-facts')
        visual.screenshot(path=str(out/f'audit-{width}-detail.png'),animations='disabled')
        visual.evaluate("EventSidebar.showList({open:true})")
        visual.screenshot(path=str(out/f'audit-{width}-list.png'),animations='disabled')
        visual.evaluate("EventSidebar.setOpen(false)")
        visual.locator('#lensTrigger').click()
        visual.locator('[data-lens="people"]').click()
        fits('#lensPop')
        visual.screenshot(path=str(out/f'audit-{width}-lens.png'),animations='disabled')
        visual.keyboard.press('Escape')
        visual.locator('#manageToggle').click()
        fits('#manageActions')
        visual.keyboard.press('Escape')
        visual.evaluate("openLibrary()")
        fits('#library')
        arrows()
        visual.locator('#query').fill('无匹配测试xyz123')
        visual.locator('.lib-empty').wait_for()
        visual.screenshot(path=str(out/f'audit-{width}-empty-events.png'),animations='disabled')
        visual.evaluate("document.getElementById('library').close();openEditor('E001')")
        fits('#editor')
        arrows()
        no_overflow('#editor .form-actions')
        visual.screenshot(path=str(out/f'audit-{width}-editor.png'),animations='disabled')
        visual.evaluate("document.getElementById('editor').close();sourceUI.open()")
        fits('#sourceLibrary')
        no_overflow('.sl-directory-tools')
        arrows()
        visual.locator('#slQuery').fill('无匹配测试xyz123')
        visual.screenshot(path=str(out/f'audit-{width}-empty-source.png'),animations='disabled')
        visual.locator('#slQuery').fill('清史稿')
        visual.locator('[data-book="book-qing"]').click()
        no_overflow('.sl-book-tabs')
        visual.screenshot(path=str(out/f'audit-{width}-reader.png'),animations='disabled')
        visual.locator('[data-tab="info"]').click()
        visual.locator('[data-edit-document="book-qing"]').click()
        fits('#slSourceEditor')
        arrows()
        visual.screenshot(path=str(out/f'audit-{width}-document-editor.png'),animations='disabled')
        visual.evaluate("document.getElementById('slSourceEditor').close();document.getElementById('sourceLibrary').close();sourceUI.open('book-qing','Q401-p001')")
        visual.locator('[data-passage-id="Q401-p001"].sl-cited-target').wait_for()
        visual.locator('[data-passage-id="Q401-p001"] summary').click()
        visual.locator('[data-pe="Q401-p001"]').click()
        fits('#slPassageEditor')
        visual.screenshot(path=str(out/f'audit-{width}-passage-editor.png'),animations='disabled')
        visual.evaluate("document.getElementById('slPassageEditor').close();document.getElementById('sourceLibrary').close();document.getElementById('help').showModal()")
        fits('#help')
        visual.screenshot(path=str(out/f'audit-{width}-help.png'),animations='disabled')
        visual.close()
    print('Responsive visual audit: 6 viewport sizes, 10 UI states per viewport passed.')
    # 34 motion scenes: check actual transition/animation start events, not declarations.
    m=browser.new_page(viewport={'width':1440,'height':1000},reduced_motion='no-preference')
    m.on('pageerror',lambda e:errors.append(str(e)))
    m.goto((root/'index.html').as_uri()+'?intro=0',wait_until='load')
    m.evaluate("""() => {
      setPlaying(false); window.motionEvents=[];
      for(const name of ['transitionrun','animationstart'])document.addEventListener(name,e=>motionEvents.push({el:e.target,kind:name,prop:e.propertyName||e.animationName,pseudo:e.pseudoElement||''}),true);
      const original=Element.prototype.animate;
      Element.prototype.animate=function(frames,options){
        motionEvents.push({el:this,kind:'waapi',prop:Object.keys(frames[0]).join(','),pseudo:''});
        return original.call(this,frames,options);
      }
    }""")
    passed=[]
    def settle(ms=330): m.wait_for_timeout(ms)
    def clear(): m.evaluate("motionEvents.length=0")
    def observed(name,selector,prop,pseudo=''):
        m.wait_for_function("""([s,p,q])=>motionEvents.some(e=>e.el.matches?.(s)&&e.prop.split(',').includes(p)&&e.pseudo===q)""",arg=[selector,prop,pseudo],timeout=3500)
        passed.append(name)
        print(f'Motion {len(passed)}/34: {name}', flush=True)
    def act(name,selector,prop,fn,pseudo=''):
        settle();clear();fn();observed(name,selector,prop,pseudo)
    def click(selector): m.locator(selector).click()
    def key(k): m.keyboard.press(k)
    # Base controls (5)
    m.mouse.move(500,200)
    act('button hover','#manageToggle','background-color',lambda:m.locator('#manageToggle').hover())
    settle();clear()
    m.mouse.down()
    observed('button press','#manageToggle','scale')
    m.mouse.up();key('Escape');settle()
    m.evaluate("sourceUI.open()");settle()
    m.mouse.move(15,15)
    act('card hover','.sl-book-card','box-shadow',lambda:m.locator('.sl-book-card').first.hover())
    m.evaluate("document.activeElement.blur()");settle()
    act('field focus','#slQuery','box-shadow',lambda:m.evaluate("document.getElementById('slQuery').focus()"))
    m.evaluate("document.getElementById('sourceLibrary').close();focus('E004',true)");settle()
    m.mouse.move(500,100)
    act('citation hover','.sl-citation-link','background-color',lambda:m.locator('#detail [data-sl-field="event"]').hover())
    # Menus (8)
    act('lens enter','#lensPop','opacity',lambda:click('#lensTrigger'))
    act('submenu enter','#lensL2','opacity',lambda:click('[data-lens="people"]'))
    settle();clear();key('Escape')
    observed('lens exit','#lensPop','opacity')
    observed('submenu exit','#lensL2','opacity')
    m.screenshot(path=str(out/'motion-lens-exit.png'))
    settle()
    act('manage enter','#manageActions','opacity',lambda:click('#manageToggle'))
    act('manage exit','#manageActions','opacity',lambda:key('Escape'))
    m.evaluate("sourceUI.open()");settle()
    act('source manage enter','.sl-menu-pop','opacity',lambda:click('#slDirectory .sl-book-menu summary'))
    act('source manage exit','.sl-menu-pop','opacity',lambda:click('#slDirectory .sl-book-menu summary'))
    m.evaluate("document.getElementById('sourceLibrary').close()");settle()
    # Sidebar (7): desktop grid both ways; mobile drawer and scrim; page navigation both ways.
    m.evaluate("EventSidebar.setOpen(true)");settle();clear()
    m.evaluate("EventSidebar.setOpen(false)")
    observed('desktop sidebar close','main','grid-template-columns')
    settle();clear();m.evaluate("EventSidebar.setOpen(true)")
    # Reopening must run the same transition. Count this together as one bidirectional scene.
    m.wait_for_function("motionEvents.some(e=>e.el.matches('main')&&e.prop==='grid-template-columns')")
    settle()
    m.evaluate("EventSidebar.showList({open:true})");settle()
    act('list to detail','#eventDetailPage','atlas-page-in',lambda:m.evaluate("focus('E001',true)"))
    act('detail to list','#eventListPage','atlas-page-in',lambda:click('#eventBack'))
    m.set_viewport_size({'width':390,'height':844});settle()
    clear();m.evaluate("EventSidebar.setOpen(true)")
    observed('mobile drawer enter','#chronicleSidebar','translate')
    observed('mobile scrim enter','main','opacity','::after')
    settle();clear();m.evaluate("EventSidebar.setOpen(false)")
    observed('mobile drawer exit','#chronicleSidebar','translate')
    observed('mobile scrim exit','main','opacity','::after')
    m.screenshot(path=str(out/'motion-drawer-exit.png'))
    settle()
    # Dialog and backdrop (4).
    clear();m.evaluate("openLibrary()")
    observed('dialog enter','#library','opacity')
    observed('backdrop enter','#library','opacity','::backdrop')
    settle();clear();m.evaluate("document.getElementById('library').close()")
    observed('dialog exit','#library','opacity')
    observed('backdrop exit','#library','opacity','::backdrop')
    m.screenshot(path=str(out/'motion-dialog-exit.png'))
    settle()
    # Source reader (4).
    m.set_viewport_size({'width':1440,'height':1000});settle()
    m.evaluate("sourceUI.open()");settle()
    m.locator('#slQuery').fill('清史稿')
    act('document to reader','#slDetail','atlas-page-in',lambda:click('[data-book="book-qing"]'))
    act('reader tab','.sl-book-pages','atlas-page-in',lambda:click('[data-tab="info"]'))
    act('reader to directory','#slDirectory','atlas-page-in',lambda:click('#slBack'))
    m.evaluate("document.getElementById('sourceLibrary').close()");settle()
    act('citation locate','.sl-cited-target','atlas-cited-in',lambda:m.evaluate("sourceUI.open('book-qing','Q401-p001')"))
    m.locator('#slReader .sl-cited-target').wait_for()
    m.evaluate("document.getElementById('sourceLibrary').close()");settle()
    # Map and time (6).
    m.evaluate("changeMode('all');go(months.indexOf('1851-01'))");settle()
    act('time ruler','#rulerTrack','transform',lambda:m.evaluate("go(months.indexOf('1853-03'))"))
    act('undetermined switch','.map-toggle-track','background-color',lambda:click('#showUndetermined'))
    m.evaluate("changeMode('all');go(months.indexOf('1851-01'))");settle()
    act('marker selection','#mapMarkers .bubble.selected','scale',lambda:m.evaluate("focus('E004',true)"))
    m.evaluate("changeMode('all');go(months.indexOf('1853-03'))");settle()
    clear()
    # Pick a category different from the first visible marker, so at least one exits.
    m.evaluate("""()=>{const first=document.querySelector('#mapMarkers .bubble[data-pin]');const cat=getEvent(first.dataset.pin).categoryId;document.querySelector('#legend button[data-thread]:not([data-thread="'+cat+'"])').click()}""")
    observed('map filter exit','.motion-map-layer .bubble','opacity')
    settle();m.evaluate("changeMode('all');go(months.indexOf('1851-01'))");settle()
    clear();m.evaluate("go(months.indexOf('1853-03'))")
    observed('month list update','#eventList','opacity')
    m.wait_for_function("motionEvents.some(e=>e.el.matches('#mapMarkers .bubble')&&e.prop.split(',').includes('opacity'))")
    settle()
    act('play icon','.motion-play-icon','opacity',lambda:m.evaluate("setPlaying(!playing)"))
    m.evaluate("setPlaying(false)")
    assert len(passed)==34, passed
    print('34/34 motion scenes observed:', ', '.join(passed))
    m.emulate_media(reduced_motion='reduce');settle()
    assert m.evaluate("""()=>getComputedStyle(document.querySelector('#manageToggle')).transitionDuration.split(',').every(x=>parseFloat(x)<.01)""")
    m.close()
    assert not errors, errors
    print('Playwright + Chromium: 史料默认折叠、展开原文、缺失提示、50% 填充、当前格式导入、本地保存全部通过。')
    browser.close()
