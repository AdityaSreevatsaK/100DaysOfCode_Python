import sqlite3
from pathlib import Path

print("Day 63 Challenge - 100 Days of Code.")
print("Welcome to Challenge - Bookshelf with Raw SQL.")

database = sqlite3.connect(Path(__file__).parent / "books-challenge.db")


def add_book(title, author, rating):
    """Adds a book to the table."""
    # The ? placeholders keep the values separate from the SQL, which prevents SQL injection.
    database.execute("INSERT INTO books (title, author, rating) VALUES (?, ?, ?)", (title, author, rating))


def print_books(heading):
    """Prints all the books in the table below a heading."""
    print(f"\n{heading}")
    for title, author, rating in database.execute("SELECT title, author, rating FROM books ORDER BY title"):
        print(f"{title} - {author} - {rating}/10")


# Start with an empty table, replacing the one from an earlier run.
database.execute("DROP TABLE IF EXISTS books")
database.execute(
    "CREATE TABLE books ("
    "id INTEGER PRIMARY KEY, "
    "title TEXT NOT NULL UNIQUE, "
    "author TEXT NOT NULL, "
    "rating REAL NOT NULL)"
)

add_book(title="Malgudi Days", author="R. K. Narayan", rating=9)
add_book(title="The Hobbit", author="J. R. R. Tolkien", rating=8.5)
print_books(heading="Books added:")

database.execute("UPDATE books SET rating = ? WHERE title = ?", (9.5, "The Hobbit"))
print_books(heading="Rating updated:")

database.execute("DELETE FROM books WHERE title = ?", ("Malgudi Days",))
print_books(heading="Book deleted:")

database.commit()
database.close()
