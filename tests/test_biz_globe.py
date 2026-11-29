import pytest


def _watch_errors(page):
    errors = []
    page.on(
        "pageerror",
        lambda e: errors.append(str(e)) if "play() request was interrupted" not in str(e) else None,
    )
    page.on(
        "console",
        lambda m: errors.append(m.text)
        if m.type == "error" and "play() request was interrupted" not in m.text and "Failed to load resource" not in m.text
        else None,
    )
    return errors


def _open_globe(page, url):
    page.goto(url, wait_until="domcontentloaded")
    page.locator("#conrad-globe").wait_for(state="attached", timeout=15000)
    page.locator("#conrad-globe").scroll_into_view_if_needed()
    page.locator(".conrad-globe-stage.is-ready").wait_for(state="attached", timeout=20000)


@pytest.mark.interactive
def test_business_globe_regions_and_panel(page, base_url):
    errors = _watch_errors(page)
    _open_globe(page, f"{base_url}/business")

    assert page.locator("#conrad-biz-factory .conrad-registry-ledger").count() == 0
    rows = page.locator(".conrad-globe-row")
    assert rows.count() == 7, f"Expected 7 global regions, got {rows.count()}"

    canvas_box = page.locator(".conrad-globe-canvas").bounding_box()
    assert canvas_box and canvas_box["width"] > 300 and canvas_box["height"] > 300

    first = page.locator(".conrad-globe-item").first
    first.locator(".conrad-globe-row").click()
    page.wait_for_timeout(700)
    assert "is-active" in (first.get_attribute("class") or "")
    assert first.locator(".conrad-globe-row").get_attribute("aria-expanded") == "true"
    assert first.locator(".conrad-globe-ops li").count() >= 5, "CCZ should list its operators"
    assert first.locator(".conrad-globe-detail").bounding_box()["height"] > 60

    # a different region replaces the first
    page.locator(".conrad-globe-item").nth(1).locator(".conrad-globe-row").click()
    page.wait_for_timeout(600)
    assert "is-active" not in (first.get_attribute("class") or "")
    ops = page.locator(".conrad-globe-item").nth(1).locator(".conrad-globe-ops li")
    assert ops.count() == 3, "Cook Islands should list 3 licence holders (area figures stay with their name)"

    # Escape clears
    page.keyboard.press("Escape")
    page.wait_for_timeout(500)
    assert page.locator(".conrad-globe-item.is-active").count() == 0

    assert not errors, errors


@pytest.mark.interactive
def test_business_globe_china_edition_has_extra_region(page, base_url):
    errors = _watch_errors(page)
    _open_globe(page, f"{base_url}/business?edition=china")
    assert page.locator(".conrad-globe-row").count() == 8
    assert not errors, errors


@pytest.mark.interactive
def test_business_globe_disposed_on_route_change(page, base_url):
    _open_globe(page, f"{base_url}/business")
    page.evaluate("history.pushState({}, '', '/about'); window.dispatchEvent(new Event('conrad-locationchange'));")
    page.wait_for_timeout(800)
    assert page.locator("#conrad-globe").count() == 0
