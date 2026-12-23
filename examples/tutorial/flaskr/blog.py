from datetime import datetime, timezone
from flask import Blueprint, flash, g, redirect, render_template, request, url_for
from werkzeug.exceptions import abort

from .auth import login_required
from .db import get_db
from .schedule import parse_datetime, is_published

bp = Blueprint("blog", __name__)


def get_post(id, check_author=True):
    post = get_db().execute(
        """SELECT p.id, title, body, created, author_id, username, publish_at
           FROM post p JOIN user u ON p.author_id = u.id
           WHERE p.id = ?""",
        (id,),
    ).fetchone()

    if post is None:
        abort(404, f"Post id {id} doesn't exist.")

    if not is_published(post["publish_at"]) and (
        g.user is None or g.user["id"] != post["author_id"]
    ):
        abort(404)

    if check_author and post["author_id"] != g.user["id"]:
        abort(403)

    return post


@bp.route("/")
def index():
    db = get_db()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    posts = db.execute(
        """SELECT p.id, title, body, created, author_id, username, publish_at
           FROM post p JOIN user u ON p.author_id = u.id
           WHERE p.publish_at IS NULL OR p.publish_at <= ?
           ORDER BY p.created DESC""",
        (now,),
    ).fetchall()
    return render_template("blog/index.html", posts=posts)


@bp.route("/create", methods=("GET", "POST"))
@login_required
@bp.route("/create", methods=("GET", "POST"))
@login_required
def create():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        raw_publish_at = request.form.get("publish_at", "").strip()
        publish_at = parse_datetime(raw_publish_at)
        error = None

        if not title:
            error = "Title is required."
        elif raw_publish_at and publish_at is None:
            error = "Некорректная дата и время."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "INSERT INTO post (title, body, author_id, publish_at) VALUES (?, ?, ?, ?)",
                (title, body, g.user["id"], publish_at),
            )
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/create.html")


@bp.route("/<int:id>/update", methods=("GET", "POST"))
@login_required
def update(id):
    post = get_post(id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        raw_publish_at = request.form.get("publish_at", "").strip()
        publish_at = parse_datetime(raw_publish_at)
        error = None

        if not title:
            error = "Title is required."
        elif raw_publish_at and publish_at is None:
            error = "Некорректная дата и время."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "UPDATE post SET title = ?, body = ?, publish_at = ? WHERE id = ?",
                (title, body, publish_at, id),
            )
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/update.html", post=post)


@bp.route("/<int:id>/delete", methods=("POST",))
@login_required
def delete(id):
    get_post(id)
    db = get_db()
    db.execute("DELETE FROM post WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("blog.index"))
