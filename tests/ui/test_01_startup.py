"""Opening the site must show the interactive map immediately."""
import pytest

@pytest.mark.parametrize("width,height", [(1440,1000),(390,844)])
def test_direct_start(browser, root, out, errors, width, height):
    page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='no-preference')
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.clock.install(time="2026-12-02T00:00:00Z")
    page.clock.pause_at("2026-12-02T00:00:01Z")
    page.goto((root/'index.html').as_uri(),wait_until='load')
    assert page.evaluate("playing && index===0 && !document.querySelector('main').inert")
    assert page.locator('[data-ink-intro],#inkIntroCover').count()==0
    assert page.locator('#viewport').is_visible()
    assert page.locator('#baseMap').is_visible()
    assert page.evaluate("!document.documentElement.classList.contains('ink-intro-pending')")
    page.clock.run_for(400)
    page.screenshot(path=str(out/f'00-direct-start-{width}.png'),animations='disabled')
    page.clock.fast_forward(2400)
    assert page.evaluate("index===0")
    page.clock.fast_forward(400)
    assert page.evaluate("index>0 && playing")
    page.close()
