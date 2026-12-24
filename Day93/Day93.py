import csv
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# Constants
START_URL = "https://books.toscrape.com/"  # A website made for practising web scraping.
HEADER = {
    "User-Agent": "Mozilla/5.0 (compatible; WebScrapingPractice/1.0)",
    "Accept-Language": "en-GB,en;q=0.9"
}
REQUEST_TIMEOUT = 10  # Seconds to wait for a response.
DELAY_BETWEEN_PAGES = 1  # Seconds to wait between two requests, to be polite to the website.
MAXIMUM_PAGES = 50
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
COLUMNS = ["title", "price_in_pounds", "rating", "availability", "link"]
OUTPUT_FILE = Path(__file__).parent / "books.csv"

print("Day 93 - 100 Days of Code.")
print("Welcome to Custom Web Scraper: Book Catalogue.")


# Helper Functions
def fetch_page(page_url):
    """
    Downloads a page of the catalogue.

    Args:
        page_url (str): The address of the page.

    Returns:
        bytes: The HTML of the page. Bytes let Beautiful Soup find the right encoding for the pound sign.
    """
    response = requests.get(url=page_url, headers=HEADER, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.content


def parse_book(book, page_url):
    """
    Collects the details of one book.

    Args:
        book (Tag): The HTML element of the book.
        page_url (str): The address of the page, used to complete the link of the book.

    Returns:
        dict: The title, price, rating, availability and link of the book.
    """
    title_link = book.select_one("h3 a")
    price = book.select_one(".price_color").get_text()
    rating_classes = book.select_one(".star-rating")["class"]
    return {
        "title": title_link["title"],
        "price_in_pounds": float(re.search(r"\d+(\.\d+)?", price).group()),
        "rating": next((RATINGS[name] for name in rating_classes if name in RATINGS), None),
        "availability": book.select_one(".availability").get_text(strip=True),
        "link": urljoin(page_url, title_link["href"])
    }


def parse_page(html, page_url):
    """
    Collects every book on a page and finds the next page.

    Args:
        html (bytes): The HTML of the page.
        page_url (str): The address of the page.

    Returns:
        tuple: The list of books, and the address of the next page or None on the last page.
    """
    soup = BeautifulSoup(html, features="html.parser")
    books = [parse_book(book, page_url) for book in soup.select("article.product_pod")]
    next_link = soup.select_one("li.next a")
    return books, urljoin(page_url, next_link["href"]) if next_link else None


def scrape_books(page_limit):
    """
    Collects the books page by page, up to a page limit.

    Args:
        page_limit (int): The largest number of pages to visit.

    Returns:
        list[dict]: The details of every book found.
    """
    all_books = []
    page_url = START_URL
    for page_number in range(1, page_limit + 1):
        try:
            books, next_page_url = parse_page(fetch_page(page_url), page_url)
        except requests.RequestException as error:
            print(f"Page {page_number} could not be downloaded, so the scraper stopped there: {error}")
            break
        all_books.extend(books)
        print(f"Page {page_number}: {len(books)} books.")
        if next_page_url is None:
            break
        page_url = next_page_url
        if page_number < page_limit:
            time.sleep(DELAY_BETWEEN_PAGES)
    return all_books


def save_books(books, file_path):
    """
    Saves the books in a CSV file.

    Args:
        books (list[dict]): The details of every book.
        file_path (Path): The file to write.
    """
    with open(file_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(books)


def get_page_limit():
    """
    Asks the user how many pages to scrape until the answer is valid.

    Returns:
        int: The number of pages.
    """
    while True:
        user_entry = input(f"How many pages do you wish to scrape (1-{MAXIMUM_PAGES})?\n").strip()
        if user_entry.isdecimal() and 1 <= int(user_entry) <= MAXIMUM_PAGES:
            return int(user_entry)
        print(f"Please enter a whole number from 1 to {MAXIMUM_PAGES}.")


# Main Script
def main():
    """
    Scrapes the books, saves them and prints a short summary.
    """
    books = scrape_books(get_page_limit())
    if not books:
        print("No books were found, so no file was saved.")
        return
    save_books(books, OUTPUT_FILE)
    average_price = sum(book["price_in_pounds"] for book in books) / len(books)
    print(f"Saved {len(books)} books to {OUTPUT_FILE.name}. The average price is £{average_price:.2f}.")


if __name__ == "__main__":
    main()
