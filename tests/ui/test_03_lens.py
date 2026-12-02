"""Atlas browser regression tests."""
import json
import pytest

@pytest.mark.parametrize("width,height", [(1440,1000),(390,844)])
def test_lens(browser, root, out, errors, width, height):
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
