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


class Book():
    def __init__(self, data: dict):
        self.title = data["title"]
        self.price = data["price"]
        self.in_stock = data["in_stock"]
        self.stock_count = data["stock_count"]
        self.rating = data["rating"]

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, Book):
            return NotImplemented

        return self.title == value.title


def run(playwright: Playwright):
    count = 0
    start_url = "https://books.toscrape.com/"
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto(start_url, wait_until="domcontentloaded")

    books = []

    while True:
        for link in page.locator('article[class="product_pod"]').all():
            p = browser.new_page()
            url = link.locator('div[class="image_container"]').locator("a").get_attribute("href")

            if url is not None:
                p.goto(urljoin(page.url, url))
            else:
                p.close()
                continue

            stock_text = p.locator('div.product_main p.instock').inner_text()
            digits = "".join(ch for ch in stock_text if ch.isdigit())

            price_text = p.locator('div.product_main p.price_color').inner_text()
            price_digits = float(price_text.replace('£', ''))

            data = {
                "title": p.locator('div.product_main h1').inner_text(),
                "price": price_digits,
                "in_stock": in_stock(p),
                "stock_count": int(digits) if digits else 0,
                "rating": get_rating(p.locator('div.product_main p.star-rating'))
            }

            book = Book(data)
            if book not in books:
                books.append(book)
                print("count: ", count, data["title"], data["price"],data["in_stock"], data["stock_count"], data["rating"])
                count += 1
            else:
                print("Already here")

            p.close()

        next_page = page.locator('li.next a')

        if next_page.count() > 0:
            next_url = next_page.get_attribute("href")
            page.goto(urljoin(page.url, next_url))
        else:
            break

    browser.close()


with sync_playwright() as playwright:
    run(playwright)

