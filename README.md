# Library Management Web App

**Live demo:** https://library-management-web-app-0whl.onrender.com

_Hosted on Render's free plan, so the first load can take about a minute._

A simple library app to add books, issue them and take them back.

## Features

- Overview of titles, copies and books out
- Add books
- Issue a book (available copies go down)
- Return a book (copies go back up)

## Built with

Python, Flask, SQLite, HTML, CSS

## Run locally

```bash
git clone https://github.com/ykxx9/Library-Management-web-app.git
cd Library-Management-web-app
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:16080

## Good to know

- No login: anyone can use the demo.
- This is a demo. Data is stored in SQLite and resets when the app is redeployed.
