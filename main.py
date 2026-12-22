from playwright.sync_api import sync_playwright, Playwright


def run(playwright: Playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://books.toscrape.com/", wait_until="domcontentloaded")

    for link in page.locator('article[class="product_pod"]').all():
        product = browser.new_page(base_url="https://books.toscrape.com/")
        url = link.locator('div[class="image_container"]').locator("a").get_attribute("href")

        if url is not None:
            product.goto(url)
            title = product.locator('div.product_main h1').inner_text()
            price_text = product.locator('div.product_main p.price_color').inner_text()
            price = float(price_text.replace("£", ""))
            print(title, price)

        product.close()

    browser.close()


with sync_playwright() as playwright:
    run(playwright)

