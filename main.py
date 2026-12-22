from urllib.parse import urljoin

from playwright.sync_api import sync_playwright, Playwright


def in_stock(product):
    stock = product.locator('div.product_main p.instock').inner_text()
    return "In stock " in stock


def get_rating(item):
    ratings = {
        "Five": 5,
        "Four": 4,
        "Three": 3,
        "Two": 2,
        "One": 1,
    }

    classes = item.get_attribute("class").split()

    for rating, value in ratings.items():
        if rating in classes:
            return value

    return 0


def run(playwright: Playwright):
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    start_url = "https://books.toscrape.com/"
    page.goto(start_url, wait_until="domcontentloaded")

    while True:
        for link in page.locator('article[class="product_pod"]').all():
            product = browser.new_page()
            url = link.locator('div[class="image_container"]').locator("a").get_attribute("href")

            if url is not None:
                product.goto(urljoin(page.url, url))
                title = product.locator('div.product_main h1').inner_text()
                price_text = product.locator('div.product_main p.price_color').inner_text()
                price = float(price_text.replace("£", ""))

                stock_text = product.locator('div.product_main p.instock').inner_text()
                digits = "".join(character for character in stock_text if character.isdigit())
                rating = get_rating(product.locator('div.product_main p.star-rating'))

                print(title, price, in_stock(product), int(digits) if digits else 0, rating)

            product.close()

        next_page = page.locator('li.next a')
        if next_page.count() > 0:
            next_url = next_page.get_attribute("href")
            page.goto(urljoin(page.url, next_url))
        else:
            break

    browser.close()


with sync_playwright() as playwright:
    run(playwright)

