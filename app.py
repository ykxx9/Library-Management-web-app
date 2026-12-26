from flask import Flask, render_template, request, redirect, url_for
import sqlite3



def get_db_connection():
    cnx = sqlite3.connect("library.db")
    cnx.row_factory = sqlite3.Row
    return cnx

cnx = get_db_connection()
books = ("""
CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            quantity INTEGER NOT NULL
);
""")

issued_books = ("""
CREATE TABLE IF NOT EXISTS issued_books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                issued_to TEXT NOT NULL,
                issue_date TEXT NOT NULL
);
""")

cnx.execute(books)
cnx.execute(issued_books)
cnx.commit()
cnx.close()



app = Flask(__name__)

@app.route("/")
def home():
    return "Library app running"

@app.route("/books")
def books():
    cnx = get_db_connection()
    books = cnx.execute("SELECT * FROM books").fetchall()
    cnx.close()
    return render_template("books.html", books=books)


@app.route("/issues")
def issues():
    cnx = get_db_connection()
    issues = cnx.execute("SELECT * FROM issued_books").fetchall()
    cnx.close()
    return render_template("issues.html", issues=issues)


@app.route("/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]
        quantity = request.form["quantity"]

        cnx = get_db_connection()
        add_book_query = """
            INSERT INTO books(title, author, quantity)
            VALUES(?, ?, ?);
        """
        add_book_value= (title, author, quantity)

        cnx.execute(add_book_query, add_book_value)
        cnx.commit()
        cnx.close()

        return redirect(url_for("books"))
    return render_template("add_book.html")


@app.route("/issue", methods = ["GET", "POST"])
def issue_book():
    if request.method == "POST":
        book_id =  request.form["book_id"]
        issued_to = request.form["issued_to"]
        issue_date = request.form["issue_date"]

        check_quantity_query = """
            SELECT quantity FROM books
            WHERE id = ?;
        """
        check_quantity_value = (book_id,)

        quantity = cnx.execute(check_quantity_query, check_quantity_value).fetchone()

        if quantity is None:
            return render_template("issue_book.html", error="Book does not exist")

        if quantity[-1] <= 0:
            return render_template("issue_book.html", error="Book not available")
        
        book_issue_query = """
        INSERT INTO issued_books(book_id, issued_to, issue_date)
        VALUES(?, ?, ?)
        """
        book_issue_value = (book_id, issued_to, issue_date)
        cnx.execute(book_issue_query, book_issue_value)
                
        book_update_query = """
        UPDATE books
        SET quantity = quantity - 1
        WHERE id = ? AND quantity > 0;
        """
        cnx.execute(book_update_query, (book_id,))

        cnx.commit()
        cnx.close()

        return redirect(url_for("issues"))
    return render_template("issue_book.html")

if __name__ == "__main__":
    app.run(debug=True, port=16080)



