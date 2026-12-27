from playwright.sync_api import sync_playwright


def test_browser_opens_and_reads_title():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content("<html><head><title>Smoke Test</title></head><body>Hello</body></html>")
        assert page.title() == "Smoke Test"
        browser.close()