import csv
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# Constants
BOOKS_URL = "https://books.toscrape.com/"  # A website made for practising web scraping.
HEADER = {
    "User-Agent": "Mozilla/5.0 (compatible; WebScrapingPractice/1.0)",
    "Accept-Language": "en-GB,en;q=0.9"
}
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

print("Day 93 - 100 Days of Code.")
print("Welcome to Custom Web Scraper: Book Catalogue.")


def ask_number_of_pages():
    """Asks how many pages to scrape until the answer is valid."""
    while True:
        user_entry = input("How many pages do you wish to scrape (1-50)?\n").strip()
        if user_entry.isdecimal() and 1 <= int(user_entry) <= 50:
            return int(user_entry)
        print("Please enter a whole number from 1 to 50.")


def scrape_page(url):
    """Returns the books on a page, and the address of the next page or None on the last page."""
    response = requests.get(url, headers=HEADER, timeout=10)
    response.raise_for_status()
    # response.text would guess the wrong encoding for the pound sign.
    soup = BeautifulSoup(response.content, features="html.parser")

    books = []
    for book in soup.select("article.product_pod"):
        title_link = book.select_one("h3 a")
        # The rating is a class name, such as "star-rating Three".
        rating = book.select_one(".star-rating")["class"][1]
        books.append({
            "title": title_link["title"],
            "price_in_pounds": float(book.select_one(".price_color").get_text().replace("£", "")),
            "rating": RATINGS[rating],
            "availability": book.select_one(".availability").get_text(strip=True),
            "link": urljoin(url, title_link["href"])
        })

    next_link = soup.select_one("li.next a")
    if next_link:
        return books, urljoin(url, next_link["href"])
    return books, None


number_of_pages = ask_number_of_pages()
all_books = []
page_url = BOOKS_URL

for page_number in range(1, number_of_pages + 1):
    if page_number > 1:
        time.sleep(1)  # Be polite to the website.
    try:
        page_books, page_url = scrape_page(page_url)
    except requests.RequestException as error:
        print(f"Page {page_number} could not be downloaded, so the scraper stopped there: {error}")
        break
    all_books += page_books
    print(f"Page {page_number}: {len(page_books)} books.")
    if page_url is None:
        break

if all_books:
    with open(Path(__file__).parent / "books.csv", mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["title", "price_in_pounds", "rating", "availability", "link"])
        writer.writeheader()
        writer.writerows(all_books)
    total_price = sum(book["price_in_pounds"] for book in all_books)
    print(f"Saved {len(all_books)} books to books.csv. The average price is £{total_price / len(all_books):.2f}.")
else:
    print("No books were found, so no file was saved.")
