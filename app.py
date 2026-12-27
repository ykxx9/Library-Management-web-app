from flask import Flask, render_template, request, redirect, url_for
from datetime import date
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library.db")


def get_db_connection():
    cnx = sqlite3.connect(DB_PATH)
    cnx.row_factory = sqlite3.Row
    return cnx


def init_db():
    cnx = get_db_connection()
    cnx.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        quantity INTEGER NOT NULL
    );
    """)
    cnx.execute("""
    CREATE TABLE IF NOT EXISTS issued_books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL,
        issued_to TEXT NOT NULL,
        issue_date TEXT NOT NULL,
        returned INTEGER NOT NULL DEFAULT 0,
        return_date TEXT
    );
    """)
    # Migrate older local library.db tables that lack return columns
    cols = [row["name"] for row in cnx.execute("PRAGMA table_info(issued_books)").fetchall()]
    if "returned" not in cols:
        cnx.execute("ALTER TABLE issued_books ADD COLUMN returned INTEGER NOT NULL DEFAULT 0")
    if "return_date" not in cols:
        cnx.execute("ALTER TABLE issued_books ADD COLUMN return_date TEXT")
    if cnx.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 0:
        cnx.executemany(
            "INSERT INTO books(title, author, quantity) VALUES(?, ?, ?)",
            [("The C Programming Language", "Kernighan & Ritchie", 3),
             ("Introduction to Algorithms", "Cormen et al.", 2),
             ("Clean Code", "Robert C. Martin", 4)],
        )
    cnx.commit()
    cnx.close()


init_db()

app = Flask(__name__)


@app.route("/")
def home():
    cnx = get_db_connection()
    total_books = cnx.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    total_copies = cnx.execute("SELECT COALESCE(SUM(quantity), 0) FROM books").fetchone()[0]
    active_issues = cnx.execute("SELECT COUNT(*) FROM issued_books WHERE returned = 0").fetchone()[0]
    cnx.close()
    return render_template(
        "home.html",
        total_books=total_books,
        total_copies=total_copies,
        active_issues=active_issues,
    )


@app.route("/books")
def books():
    cnx = get_db_connection()
    books = cnx.execute("SELECT * FROM books ORDER BY id DESC").fetchall()
    cnx.close()
    return render_template("books.html", books=books)


@app.route("/issues")
def issues():
    cnx = get_db_connection()
    issues = cnx.execute("""
        SELECT issued_books.id, issued_books.book_id, issued_books.issued_to,
               issued_books.issue_date, issued_books.returned, issued_books.return_date,
               books.title AS book_title
        FROM issued_books
        LEFT JOIN books ON books.id = issued_books.book_id
        ORDER BY issued_books.returned ASC, issued_books.id DESC
    """).fetchall()
    cnx.close()
    return render_template("issues.html", issues=issues)


@app.route("/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        quantity = request.form.get("quantity", -1, type=int)

        if not title or not author or quantity < 0:
            return render_template("add_book.html", error="Please enter valid book details.")

        cnx = get_db_connection()
        cnx.execute(
            "INSERT INTO books(title, author, quantity) VALUES(?, ?, ?);",
            (title, author, quantity),
        )
        cnx.commit()
        cnx.close()

        return redirect(url_for("books"))
    return render_template("add_book.html")


@app.route("/issue", methods=["GET", "POST"])
def issue_book():
    cnx = get_db_connection()
    available_books = cnx.execute("SELECT * FROM books WHERE quantity > 0 ORDER BY title").fetchall()

    if request.method == "POST":
        book_id = request.form["book_id"]
        issued_to = request.form["issued_to"].strip()
        issue_date = request.form.get("issue_date", "").strip() or date.today().isoformat()

        quantity = cnx.execute(
            "SELECT quantity FROM books WHERE id = ?;",
            (book_id,),
        ).fetchone()

        if not issued_to:
            cnx.close()
            return render_template(
                "issue_book.html",
                books=available_books,
                today=date.today().isoformat(),
                error="Enter who the book is issued to.",
            )

        if quantity is None:
            cnx.close()
            return render_template(
                "issue_book.html",
                books=available_books,
                today=date.today().isoformat(),
                error="Book does not exist.",
            )

        if quantity["quantity"] <= 0:
            cnx.close()
            return render_template(
                "issue_book.html",
                books=available_books,
                today=date.today().isoformat(),
                error="Book is not available.",
            )

        cnx.execute(
            "INSERT INTO issued_books(book_id, issued_to, issue_date, returned) VALUES(?, ?, ?, 0);",
            (book_id, issued_to, issue_date),
        )
        cnx.execute(
            "UPDATE books SET quantity = quantity - 1 WHERE id = ? AND quantity > 0;",
            (book_id,),
        )
        cnx.commit()
        cnx.close()

        return redirect(url_for("issues"))

    cnx.close()
    return render_template("issue_book.html", books=available_books, today=date.today().isoformat())


@app.route("/return/<int:issue_id>", methods=["POST"])
def return_book(issue_id):
    cnx = get_db_connection()
    issue = cnx.execute(
        "SELECT id, book_id, returned FROM issued_books WHERE id = ?;",
        (issue_id,),
    ).fetchone()

    if issue and issue["returned"] == 0:
        cnx.execute(
            "UPDATE issued_books SET returned = 1, return_date = ? WHERE id = ?;",
            (date.today().isoformat(), issue_id),
        )
        cnx.execute(
            "UPDATE books SET quantity = quantity + 1 WHERE id = ?;",
            (issue["book_id"],),
        )
        cnx.commit()

    cnx.close()
    return redirect(url_for("issues"))


if __name__ == "__main__":
    app.run(port=int(os.getenv("PORT", 16080)), debug=os.getenv("FLASK_DEBUG") == "1")
