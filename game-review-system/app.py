from datetime import date
from functools import wraps

import psycopg2
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import config
from db import close_db, execute, get_db, query

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.teardown_appcontext(close_db)


# ---------------------------------------------------------------- helpers

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "error")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def password_matches(stored, given):
    # New accounts are stored as werkzeug hashes. The sample users that came
    # with the Phase 2 dump have placeholder values (demo_hash_1, ...), so for
    # those we just compare the text directly.
    if stored.startswith(("scrypt:", "pbkdf2:")):
        return check_password_hash(stored, given)
    return stored == given


def all_genres():
    return query("SELECT genreid, genrename FROM genre ORDER BY genrename")


def all_developers():
    return query("SELECT developerid, developername FROM developer ORDER BY developername")


def get_game(game_id):
    game = query("""
        SELECT g.gameid, g.title, g.releasedate, g.description,
               (SELECT COUNT(*) FROM review r WHERE r.gameid = g.gameid) AS review_count,
               (SELECT ROUND(AVG(r.rating), 1) FROM review r WHERE r.gameid = g.gameid) AS avg_rating
        FROM game g
        WHERE g.gameid = %s
    """, (game_id,), one=True)
    if game is None:
        abort(404)
    game["genres"] = query("""
        SELECT ge.genreid, ge.genrename
        FROM game_genre gg JOIN genre ge ON gg.genreid = ge.genreid
        WHERE gg.gameid = %s ORDER BY ge.genrename
    """, (game_id,))
    game["developers"] = query("""
        SELECT d.developerid, d.developername
        FROM developer_game dg JOIN developer d ON dg.developerid = d.developerid
        WHERE dg.gameid = %s ORDER BY d.developername
    """, (game_id,))
    return game


@app.context_processor
def inject_user():
    return {"current_user": session.get("username")}


@app.template_filter("stars")
def stars(value):
    if value is None:
        return ""
    full = int(round(float(value)))
    return "★" * full + "☆" * (5 - full)


# ---------------------------------------------------------------- browse / search

@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    genre_id = request.args.get("genre", type=int)
    dev_id = request.args.get("developer", type=int)
    sort = request.args.get("sort", "title")

    sql = """
        SELECT g.gameid, g.title, g.releasedate, g.description,
               (SELECT COUNT(*) FROM review r WHERE r.gameid = g.gameid) AS review_count,
               (SELECT ROUND(AVG(r.rating), 1) FROM review r WHERE r.gameid = g.gameid) AS avg_rating,
               (SELECT STRING_AGG(ge.genrename, ', ' ORDER BY ge.genrename)
                  FROM game_genre gg JOIN genre ge ON gg.genreid = ge.genreid
                 WHERE gg.gameid = g.gameid) AS genres,
               (SELECT STRING_AGG(d.developername, ', ' ORDER BY d.developername)
                  FROM developer_game dg JOIN developer d ON dg.developerid = d.developerid
                 WHERE dg.gameid = g.gameid) AS developers
        FROM game g
        WHERE 1 = 1
    """
    params = []
    if q:
        sql += " AND g.title ILIKE %s"
        params.append(f"%{q}%")
    if genre_id:
        sql += " AND EXISTS (SELECT 1 FROM game_genre gg WHERE gg.gameid = g.gameid AND gg.genreid = %s)"
        params.append(genre_id)
    if dev_id:
        sql += " AND EXISTS (SELECT 1 FROM developer_game dg WHERE dg.gameid = g.gameid AND dg.developerid = %s)"
        params.append(dev_id)

    order = {
        "title": "g.title",
        "rating": "avg_rating DESC NULLS LAST, g.title",
        "newest": "g.releasedate DESC",
        "reviews": "review_count DESC, g.title",
    }
    sql += " ORDER BY " + order.get(sort, "g.title")

    games = query(sql, params)
    return render_template("index.html", games=games, genres=all_genres(),
                           developers=all_developers(), q=q, genre_id=genre_id,
                           dev_id=dev_id, sort=sort)


@app.route("/top")
def top_rated():
    genre_id = request.args.get("genre", type=int)
    sql = """
        SELECT g.gameid, g.title,
               COUNT(r.reviewid) AS total_reviews,
               ROUND(AVG(r.rating), 2) AS average_rating
        FROM game g
        JOIN review r ON g.gameid = r.gameid
    """
    params = []
    if genre_id:
        sql += " WHERE EXISTS (SELECT 1 FROM game_genre gg WHERE gg.gameid = g.gameid AND gg.genreid = %s)"
        params.append(genre_id)
    sql += " GROUP BY g.gameid, g.title ORDER BY average_rating DESC, total_reviews DESC LIMIT 10"
    games = query(sql, params)
    return render_template("top.html", games=games, genres=all_genres(), genre_id=genre_id)


@app.route("/reviews")
def all_reviews():
    min_rating = request.args.get("min", type=int)
    sql = """
        SELECT r.reviewid, u.username, g.gameid, g.title,
               r.rating, r.comment, r.reviewdate
        FROM review r
        JOIN users u ON r.userid = u.userid
        JOIN game g ON r.gameid = g.gameid
    """
    params = []
    if min_rating:
        sql += " WHERE r.rating >= %s"
        params.append(min_rating)
    sql += " ORDER BY r.reviewdate DESC, r.reviewid DESC"
    return render_template("reviews.html", reviews=query(sql, params), min_rating=min_rating)


# ---------------------------------------------------------------- game pages

@app.route("/game/<int:game_id>")
def game_detail(game_id):
    game = get_game(game_id)
    reviews = query("""
        SELECT r.reviewid, r.userid, u.username, r.rating, r.comment, r.reviewdate
        FROM review r
        JOIN users u ON r.userid = u.userid
        WHERE r.gameid = %s
        ORDER BY r.reviewdate DESC, r.reviewid DESC
    """, (game_id,))
    my_review = None
    if "user_id" in session:
        my_review = next((r for r in reviews if r["userid"] == session["user_id"]), None)
    return render_template("game.html", game=game, reviews=reviews, my_review=my_review)


def read_game_form():
    form = {
        "title": request.form.get("title", "").strip(),
        "releasedate": request.form.get("releasedate", "").strip(),
        "description": request.form.get("description", "").strip(),
        "genre_ids": [int(x) for x in request.form.getlist("genres")],
        "developer_id": request.form.get("developer", type=int),
        "new_developer": request.form.get("new_developer", "").strip(),
    }
    errors = []
    if not form["title"]:
        errors.append("Title is required.")
    if not form["releasedate"]:
        errors.append("Release date is required.")
    if not form["genre_ids"]:
        errors.append("Pick at least one genre.")
    if not form["developer_id"] and not form["new_developer"]:
        errors.append("Pick a developer or type a new one.")
    return form, errors


def save_developer(cur, form):
    """Return the developer id to use, creating a new developer if one was typed."""
    if form["new_developer"]:
        cur.execute("SELECT developerid FROM developer WHERE developername ILIKE %s",
                    (form["new_developer"],))
        row = cur.fetchone()
        if row:
            return row[0]
        cur.execute("INSERT INTO developer (developername) VALUES (%s) RETURNING developerid",
                    (form["new_developer"],))
        return cur.fetchone()[0]
    return form["developer_id"]


@app.route("/game/new", methods=["GET", "POST"])
@login_required
def game_new():
    if request.method == "POST":
        form, errors = read_game_form()
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("game_form.html", form=form, genres=all_genres(),
                                   developers=all_developers(), editing=False)
        conn = get_db()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO game (title, releasedate, description)
                    VALUES (%s, %s, %s) RETURNING gameid
                """, (form["title"], form["releasedate"], form["description"] or None))
                game_id = cur.fetchone()[0]
                for gid in form["genre_ids"]:
                    cur.execute("INSERT INTO game_genre (gameid, genreid) VALUES (%s, %s)", (game_id, gid))
                dev_id = save_developer(cur, form)
                cur.execute("INSERT INTO developer_game (developerid, gameid) VALUES (%s, %s)", (dev_id, game_id))
            conn.commit()
        except psycopg2.Error as e:
            conn.rollback()
            flash(f"Could not add game: {e.pgerror or e}", "error")
            return render_template("game_form.html", form=form, genres=all_genres(),
                                   developers=all_developers(), editing=False)
        flash(f"Added {form['title']}.", "success")
        return redirect(url_for("game_detail", game_id=game_id))

    empty = {"title": "", "releasedate": "", "description": "", "genre_ids": [],
             "developer_id": None, "new_developer": ""}
    return render_template("game_form.html", form=empty, genres=all_genres(),
                           developers=all_developers(), editing=False)


@app.route("/game/<int:game_id>/edit", methods=["GET", "POST"])
@login_required
def game_edit(game_id):
    game = get_game(game_id)
    if request.method == "POST":
        form, errors = read_game_form()
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("game_form.html", form=form, game=game, genres=all_genres(),
                                   developers=all_developers(), editing=True)
        conn = get_db()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE game SET title = %s, releasedate = %s, description = %s
                    WHERE gameid = %s
                """, (form["title"], form["releasedate"], form["description"] or None, game_id))
                cur.execute("DELETE FROM game_genre WHERE gameid = %s", (game_id,))
                for gid in form["genre_ids"]:
                    cur.execute("INSERT INTO game_genre (gameid, genreid) VALUES (%s, %s)", (game_id, gid))
                dev_id = save_developer(cur, form)
                cur.execute("DELETE FROM developer_game WHERE gameid = %s", (game_id,))
                cur.execute("INSERT INTO developer_game (developerid, gameid) VALUES (%s, %s)", (dev_id, game_id))
            conn.commit()
        except psycopg2.Error as e:
            conn.rollback()
            flash(f"Could not update game: {e.pgerror or e}", "error")
            return render_template("game_form.html", form=form, game=game, genres=all_genres(),
                                   developers=all_developers(), editing=True)
        flash("Game updated.", "success")
        return redirect(url_for("game_detail", game_id=game_id))

    form = {
        "title": game["title"],
        "releasedate": game["releasedate"].isoformat(),
        "description": game["description"] or "",
        "genre_ids": [x["genreid"] for x in game["genres"]],
        "developer_id": game["developers"][0]["developerid"] if game["developers"] else None,
        "new_developer": "",
    }
    return render_template("game_form.html", form=form, game=game, genres=all_genres(),
                           developers=all_developers(), editing=True)


@app.route("/game/<int:game_id>/delete", methods=["POST"])
@login_required
def game_delete(game_id):
    game = get_game(game_id)
    if game["review_count"] > 0:
        flash(f"{game['title']} still has {game['review_count']} review(s). "
              "Those have to be deleted before the game can be removed.", "error")
        return redirect(url_for("game_detail", game_id=game_id))
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM game_genre WHERE gameid = %s", (game_id,))
        cur.execute("DELETE FROM developer_game WHERE gameid = %s", (game_id,))
        cur.execute("DELETE FROM game WHERE gameid = %s", (game_id,))
    conn.commit()
    flash(f"Deleted {game['title']}.", "success")
    return redirect(url_for("index"))


# ---------------------------------------------------------------- reviews

def read_review_form():
    rating = request.form.get("rating", type=int)
    comment = request.form.get("comment", "").strip()
    if rating is None or not 1 <= rating <= 5:
        return None, comment, "Rating must be between 1 and 5."
    return rating, comment, None


@app.route("/game/<int:game_id>/review", methods=["POST"])
@login_required
def review_add(game_id):
    get_game(game_id)
    existing = query("SELECT reviewid FROM review WHERE userid = %s AND gameid = %s",
                     (session["user_id"], game_id), one=True)
    if existing:
        flash("You already reviewed this game. You can edit your review instead.", "error")
        return redirect(url_for("game_detail", game_id=game_id))
    rating, comment, error = read_review_form()
    if error:
        flash(error, "error")
        return redirect(url_for("game_detail", game_id=game_id))
    execute("""
        INSERT INTO review (rating, comment, reviewdate, userid, gameid)
        VALUES (%s, %s, CURRENT_DATE, %s, %s)
        RETURNING reviewid
    """, (rating, comment or None, session["user_id"], game_id), returning=True)
    flash("Review posted.", "success")
    return redirect(url_for("game_detail", game_id=game_id))


def own_review(review_id):
    review = query("""
        SELECT r.reviewid, r.userid, r.gameid, r.rating, r.comment, r.reviewdate, g.title
        FROM review r JOIN game g ON r.gameid = g.gameid
        WHERE r.reviewid = %s
    """, (review_id,), one=True)
    if review is None:
        abort(404)
    if review["userid"] != session["user_id"]:
        abort(403)
    return review


@app.route("/review/<int:review_id>/edit", methods=["GET", "POST"])
@login_required
def review_edit(review_id):
    review = own_review(review_id)
    if request.method == "POST":
        rating, comment, error = read_review_form()
        if error:
            flash(error, "error")
            return redirect(url_for("review_edit", review_id=review_id))
        execute("""
            UPDATE review SET rating = %s, comment = %s, reviewdate = CURRENT_DATE
            WHERE reviewid = %s
        """, (rating, comment or None, review_id))
        flash("Review updated.", "success")
        return redirect(url_for("game_detail", game_id=review["gameid"]))
    return render_template("review_edit.html", review=review)


@app.route("/review/<int:review_id>/delete", methods=["POST"])
@login_required
def review_delete(review_id):
    review = own_review(review_id)
    execute("DELETE FROM review WHERE reviewid = %s", (review_id,))
    flash("Review deleted.", "success")
    return redirect(request.form.get("next") or url_for("game_detail", game_id=review["gameid"]))


# ---------------------------------------------------------------- genres & developers

@app.route("/catalog", methods=["GET", "POST"])
def catalog():
    if request.method == "POST":
        if "user_id" not in session:
            flash("Please log in first.", "error")
            return redirect(url_for("login", next=url_for("catalog")))
        kind = request.form.get("kind")
        name = request.form.get("name", "").strip()
        if not name:
            flash("Name can't be empty.", "error")
        else:
            table, col = ("genre", "genrename") if kind == "genre" else ("developer", "developername")
            exists = query(f"SELECT 1 FROM {table} WHERE {col} ILIKE %s", (name,), one=True)
            if exists:
                flash(f"'{name}' already exists.", "error")
            else:
                execute(f"INSERT INTO {table} ({col}) VALUES (%s)", (name,))
                flash(f"Added {kind} '{name}'.", "success")
        return redirect(url_for("catalog"))

    genres = query("""
        SELECT ge.genreid, ge.genrename, COUNT(gg.gameid) AS games
        FROM genre ge LEFT JOIN game_genre gg ON ge.genreid = gg.genreid
        GROUP BY ge.genreid, ge.genrename ORDER BY ge.genrename
    """)
    developers = query("""
        SELECT d.developerid, d.developername, COUNT(dg.gameid) AS games
        FROM developer d LEFT JOIN developer_game dg ON d.developerid = dg.developerid
        GROUP BY d.developerid, d.developername ORDER BY d.developername
    """)
    return render_template("catalog.html", genres=genres, developers=developers)


@app.route("/catalog/<kind>/<int:item_id>/delete", methods=["POST"])
@login_required
def catalog_delete(kind, item_id):
    if kind == "genre":
        in_use = query("SELECT COUNT(*) AS n FROM game_genre WHERE genreid = %s", (item_id,), one=True)["n"]
        sql = "DELETE FROM genre WHERE genreid = %s"
    elif kind == "developer":
        in_use = query("SELECT COUNT(*) AS n FROM developer_game WHERE developerid = %s", (item_id,), one=True)["n"]
        sql = "DELETE FROM developer WHERE developerid = %s"
    else:
        abort(404)
    if in_use:
        flash(f"Can't delete this {kind} because {in_use} game(s) still use it.", "error")
    else:
        execute(sql, (item_id,))
        flash(f"Deleted {kind}.", "success")
    return redirect(url_for("catalog"))


# ---------------------------------------------------------------- accounts

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not username or not email or len(password) < 6:
            flash("Fill in every field. Password needs at least 6 characters.", "error")
            return render_template("register.html", username=username, email=email)
        taken = query("SELECT username, email FROM users WHERE username = %s OR email = %s",
                      (username, email))
        if taken:
            flash("That username or email is already taken.", "error")
            return render_template("register.html", username=username, email=email)
        user_id = execute("""
            INSERT INTO users (username, email, password) VALUES (%s, %s, %s)
            RETURNING userid
        """, (username, email, generate_password_hash(password)), returning=True)
        session.clear()
        session["user_id"], session["username"] = user_id, username
        flash(f"Welcome, {username}! Your account was created.", "success")
        return redirect(url_for("index"))
    return render_template("register.html", username="", email="")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = query("SELECT userid, username, password FROM users WHERE username = %s OR email = %s",
                     (name, name.lower()), one=True)
        if user and password_matches(user["password"], password):
            session.clear()
            session["user_id"], session["username"] = user["userid"], user["username"]
            flash(f"Logged in as {user['username']}.", "success")
            nxt = request.args.get("next", "")
            return redirect(nxt if nxt.startswith("/") else url_for("index"))
        flash("Wrong username or password.", "error")
        return render_template("login.html", username=name)
    return render_template("login.html", username="")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.", "success")
    return redirect(url_for("index"))


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    uid = session["user_id"]
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        new_pw = request.form.get("new_password", "")
        if not email:
            flash("Email can't be empty.", "error")
        elif query("SELECT 1 FROM users WHERE email = %s AND userid <> %s", (email, uid), one=True):
            flash("That email is used by another account.", "error")
        else:
            if new_pw:
                if len(new_pw) < 6:
                    flash("New password needs at least 6 characters.", "error")
                    return redirect(url_for("profile"))
                execute("UPDATE users SET email = %s, password = %s WHERE userid = %s",
                        (email, generate_password_hash(new_pw), uid))
            else:
                execute("UPDATE users SET email = %s WHERE userid = %s", (email, uid))
            flash("Account updated.", "success")
        return redirect(url_for("profile"))

    user = query("SELECT userid, username, email FROM users WHERE userid = %s", (uid,), one=True)
    reviews = query("""
        SELECT r.reviewid, g.gameid, g.title, r.rating, r.comment, r.reviewdate
        FROM review r JOIN game g ON r.gameid = g.gameid
        WHERE r.userid = %s
        ORDER BY r.reviewdate DESC, r.reviewid DESC
    """, (uid,))
    stats = query("""
        SELECT COUNT(*) AS total, ROUND(AVG(rating), 2) AS avg_given
        FROM review WHERE userid = %s
    """, (uid,), one=True)
    return render_template("profile.html", user=user, reviews=reviews, stats=stats)


@app.errorhandler(403)
def forbidden(e):
    return render_template("error.html", code=403, message="You can only change your own reviews."), 403


@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404, message="That page doesn't exist."), 404


@app.errorhandler(psycopg2.OperationalError)
def db_down(e):
    return render_template("error.html", code=500,
                           message="Can't connect to the database. Check the settings in config.py "
                                   "and make sure PostgreSQL is running."), 500


if __name__ == "__main__":
    app.run(debug=True)
