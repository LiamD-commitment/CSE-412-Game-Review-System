# Game Review System (GRS)

CSE 412 – Database Management, Fall 2026
Group: Liam Dang, Kevin Nguyen, Andrei Garcia, Kenneth Nguyen

A website where users can browse and search video games, see average ratings,
and write, edit and delete their own reviews. Built with Python (Flask) and PostgreSQL.

## What you need

- Python 3.10 or newer
- PostgreSQL (we used version 18 with pgAdmin)

## 1. Set up the database

1. Open pgAdmin and connect to your PostgreSQL server.
2. Create a new database named `game_review_system` with owner `postgres`.
3. Right-click the database and open the **PSQL Tool**.
4. Run these two commands, replacing the path with where `database.sql` is on your computer:

   ```
   \set ON_ERROR_STOP on
   \i 'C:/path/to/game-review-system/database/database.sql'
   ```

5. Refresh the database. You should see 7 tables: `users`, `game`, `review`,
   `genre`, `game_genre`, `developer` and `developer_game`.

## 2. Connect the app to your database

Open `config.py` and set `DB_PASSWORD` to your postgres password
(and change the host, port or user if yours are different).

## 3. Install and run

Open a terminal in the `game-review-system` folder:

```
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Test logins

| Username | Password    |
|----------|-------------|
| andrei   | demo_hash_1 |
| liam     | demo_hash_2 |
| alex     | demo_hash_3 |
| maya     | demo_hash_4 |
| jordan   | demo_hash_5 |

These are the sample users from our Phase 2 database. You can also make a new
account on the Sign up page. New passwords are stored hashed.

## Features

- **Browse and search games**: search by title, filter by genre or developer, sort by title, rating, number of reviews or release date
- **Game page**: details, genres, developer, average rating and every review
- **Write a review** (INSERT): 1–5 star rating and an optional comment; one review per user per game
- **Edit or delete your own review** (UPDATE / DELETE)
- **Top Rated**: the 10 highest-rated games, overall or by genre
- **All Reviews**: every review, filterable by minimum rating
- **Add, edit and delete games** (logged in): sets genres and developer too; a game that still has reviews can't be deleted
- **Genres and developers**: add new ones, and delete ones no game uses
- **Accounts**: sign up, log in, log out, change email or password on the profile page

## Project files

```
app.py            all the routes and SQL queries
db.py             database connection helpers (psycopg2)
config.py         database connection settings
templates/        HTML pages (Jinja templates)
static/style.css  styling
database/         database.sql (pg_dump), queries.sql, setup notes
```
