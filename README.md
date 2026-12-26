# Library-Management-web-app

A simple web-based library management system built using Flask and SQLite.

## Features
- View library overview and book inventory
- Add new books with author and copy count
- Issue available books to borrowers (decrements available quantity)
- Return issued books (marks returned with date and restores available quantity)

## Tech Stack
- Python
- Flask
- SQLite
- HTML / CSS

## How to Run
```bash
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:16080` in your browser.
