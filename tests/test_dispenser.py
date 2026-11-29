import pytest


@pytest.mark.interactive
def test_dispenser_showcase_modal_and_hotspots(page, base_url):
    """Verifies elongated System Specifications card, removed Learn More & bottom card, cream 3D modal, and hotspots."""
    errors = []
    page.on(
        "pageerror",
        lambda e: errors.append(str(e))
        if "play() request was interrupted" not in str(e)
        else None,
    )
    page.on(
        "console",
        lambda m: errors.append(m.text)
        if m.type == "error" and "play() request was interrupted" not in m.text
        else None,
    )

    page.goto(f"{base_url}/technology", wait_until="domcontentloaded")

    # Verify 3 System Specifications cards are rendered, submarine img & Learn More are removed, and bottom card is absent
    cards = page.locator(".ProductVariationsSlice .ProductVariationsCard")
    cards.first.wait_for(state="visible", timeout=12000)
    assert cards.count() == 3, f"Expected 3 variant cards, found {cards.count()}"

    var_preview = page.locator(".conrad-var-3d-preview").first
    var_preview.wait_for(state="visible", timeout=12000)
    assert not page.locator(".ProductVariationsCard .card-header").is_visible()
    assert not page.locator(".ProductVariationsCard img.ResponsiveImage").is_visible()
    assert not page.locator(".ProductVariationsCard .ctaWrapper").is_visible()
    assert page.locator("#conrad-dispenser-section").count() == 0

    card_box = cards.first.bounding_box()
    assert card_box and card_box["width"] > 300, f"Expected evenly split card (>300px), got {card_box}"

    cards.first.scroll_into_view_if_needed()
    page.wait_for_timeout(1000)
    page.screenshot(path="/Users/williamy./.gemini/antigravity/brain/f768154a-60be-4577-88eb-598d13d957c6/scratch/variations_card_final.png")

    # Click the 3D dispenser preview on the card to open fullscreen cream modal
    var_preview.click()

    dialog = page.locator("#conrad-dispenser-dialog")
    dialog.wait_for(state="visible", timeout=8000)
    page.wait_for_function("() => document.getElementById('conrad-dispenser-dialog').classList.contains('is-expanded')", timeout=5000)
    assert page.evaluate("() => document.body.classList.contains('modal-3d-open')")
    bg_color = page.evaluate("() => getComputedStyle(document.querySelector('.conrad-dispenser-bg')).backgroundColor")
    assert bg_color == "rgb(241, 240, 234)", f"Expected cream #f1f0ea background, got {bg_color}"

    canvas = page.locator("#conrad-dispenser-canvas")
    canvas.wait_for(state="visible", timeout=8000)

    # Wait for GLB load & hotspot projection
    page.wait_for_function(
        """() => {
            const hs = document.querySelectorAll('.conrad-dispenser-hotspot');
            let visibleCount = 0;
            hs.forEach(h => { if (parseFloat(h.style.opacity || '0') > 0.1) visibleCount++; });
            return visibleCount >= 6;
        }""",
        timeout=12000,
    )

    # Drag on canvas to orbit
    box = canvas.bounding_box()
    assert box and box["width"] > 200 and box["height"] > 200
    cx, cy = box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.5
    page.mouse.move(cx, cy)
    page.mouse.down()
    page.mouse.move(cx + 140, cy - 40, steps=10)
    page.mouse.up()
    page.wait_for_timeout(300)

    # Click a part button in the inspector drawer
    cartridge_btn = page.locator(".conrad-dispenser-part-btn[data-part='cartridges']")
    cartridge_btn.click()
    assert "active" in (cartridge_btn.get_attribute("class") or "")
    detail_title = page.locator(".conrad-dispenser-part-detail-title").inner_text()
    assert "Reagent Cartridges" in detail_title

    page.screenshot(path="/Users/williamy./.gemini/antigravity/brain/f768154a-60be-4577-88eb-598d13d957c6/scratch/dispenser_modal_cream.png")

    # Close modal
    page.locator("#conrad-dispenser-close").click()
    page.wait_for_function(
        "() => { const d = document.getElementById('conrad-dispenser-dialog'); return d && !d.open; }",
        timeout=5000,
    )
    assert not page.evaluate("() => document.body.classList.contains('modal-3d-open')")
    assert not errors, f"Unexpected console/page errors: {errors}"


@pytest.mark.interactive
def test_dispenser_china_edition_english_labels(page, base_url):
    """Verifies /cn/technology also renders the 3D dispenser preview and English labels."""
    page.goto(f"{base_url}/cn/technology", wait_until="domcontentloaded")
    var_preview = page.locator(".conrad-var-3d-preview").first
    var_preview.wait_for(state="visible", timeout=12000)
    var_preview.click()
    dialog = page.locator("#conrad-dispenser-dialog")
    dialog.wait_for(state="visible", timeout=8000)
    assert "Portable Settling-Solidification Dispenser" in dialog.inner_text()
