import requests
import csv
from bs4 import BeautifulSoup
from urllib.parse import urljoin

base_url = "https://books.toscrape.com/"
next_url = base_url

all_products = []
seen_links = set()

headers = {
    "User-Agent": "Mozilla/5.0"
}

try:
    while next_url:

        print("Scraping:", next_url)

        response = requests.get(
            next_url,
            headers=headers,
            timeout=15
        )
        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        products = soup.select("article.product_pod")

        for product in products:

            name = product.h3.a["title"]

            price = product.select_one(
                ".price_color"
            ).text.strip()

            rating = product.select_one(
                "p.star-rating"
            )["class"][1]

            product_link = urljoin(
                next_url,
                product.h3.a["href"]
            )

            # منع تكرار المنتجات
            if product_link in seen_links:
                continue

            seen_links.add(product_link)

            all_products.append({
                "Name": name,
                "Price": price,
                "Rating": rating,
                "Link": product_link
            })

        # الانتقال للصفحة التالية
        next_button = soup.select_one("li.next a")

        if next_button:
            next_url = urljoin(
                next_url,
                next_button["href"]
            )
        else:
            next_url = None

    # حفظ البيانات في CSV
    with open(
        "products.csv",
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "Name",
                "Price",
                "Rating",
                "Link"
            ]
        )

        writer.writeheader()
        writer.writerows(all_products)

    print("\n" + "=" * 35)
    print("SCRAPING COMPLETED!")
    print("Total products:", len(all_products))
    print("File saved: products.csv")
    print("=" * 35)

except requests.RequestException as error:
    print("Connection Error:", error)

except (KeyError, AttributeError, TypeError) as error:
    print("Data Extraction Error:", error)
