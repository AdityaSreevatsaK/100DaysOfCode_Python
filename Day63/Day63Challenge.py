import sqlite3
from contextlib import closing
from pathlib import Path

DATABASE_FILE = Path(__file__).parent / "books-challenge.db"

print("Day 63 Challenge - 100 Days of Code.")
print("Welcome to Challenge - Bookshelf with Raw SQL.")


def create_table(connection):
    """
    Creates an empty books table, replacing the one from an earlier run.

    Args:
        connection (sqlite3.Connection): The open database connection.
    """
    connection.execute("DROP TABLE IF EXISTS books")
    connection.execute(
        "CREATE TABLE books ("
        "id INTEGER PRIMARY KEY, "
        "title TEXT NOT NULL UNIQUE, "
        "author TEXT NOT NULL, "
        "rating REAL NOT NULL)"
    )


def add_book(connection, title, author, rating):
    """
    Adds a book to the table.

    Args:
        connection (sqlite3.Connection): The open database connection.
        title (str): The title of the book.
        author (str): The author of the book.
        rating (float): The rating of the book out of 10.
    """
    # The ? placeholders keep the values separate from the SQL, which prevents SQL injection.
    connection.execute("INSERT INTO books (title, author, rating) VALUES (?, ?, ?)", (title, author, rating))


def update_rating(connection, title, new_rating):
    """
    Changes the rating of a book.

    Args:
        connection (sqlite3.Connection): The open database connection.
        title (str): The title of the book to change.
        new_rating (float): The new rating of the book out of 10.
    """
    connection.execute("UPDATE books SET rating = ? WHERE title = ?", (new_rating, title))


def delete_book(connection, title):
    """
    Deletes a book from the table.

    Args:
        connection (sqlite3.Connection): The open database connection.
        title (str): The title of the book to delete.
    """
    connection.execute("DELETE FROM books WHERE title = ?", (title,))


def print_books(connection, heading):
    """
    Prints all the books in the table.

    Args:
        connection (sqlite3.Connection): The open database connection.
        heading (str): The line to print above the books.
    """
    print(f"\n{heading}")
    for title, author, rating in connection.execute("SELECT title, author, rating FROM books ORDER BY title"):
        print(f"{title} - {author} - {rating}/10")


# "with database" saves the changes, or undoes them if there is an error. closing() then closes the connection.
with closing(sqlite3.connect(DATABASE_FILE)) as database, database:
    create_table(database)
    add_book(database, title="Malgudi Days", author="R. K. Narayan", rating=9)
    add_book(database, title="The Hobbit", author="J. R. R. Tolkien", rating=8.5)
    print_books(database, heading="Books added:")

    update_rating(database, title="The Hobbit", new_rating=9.5)
    print_books(database, heading="Rating updated:")

    delete_book(database, title="Malgudi Days")
    print_books(database, heading="Book deleted:")
