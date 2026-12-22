from playwright.sync_api import sync_playwright, Playwright


def run(playwright: Playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://books.toscrape.com/", wait_until="domcontentloaded")

    print(page.title())

    browser.close()


with sync_playwright() as playwright:
    run(playwright)

