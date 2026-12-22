from datetime import datetime, timezone
from flask import Blueprint, flash, g, redirect, render_template, request, url_for
from werkzeug.exceptions import abort

from .auth import login_required
from .db import get_db

bp = Blueprint("schedule", __name__, url_prefix="/schedule")


def parse_datetime(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def is_published(post):
    publish_at = post["publish_at"]
    if publish_at is None:
        return False  # или True — зависит от вашей логики
    if isinstance(publish_at, str):
        # Пытаемся разобрать строку в datetime
        try:
            publish_at = datetime.fromisoformat(publish_at)
        except ValueError:
            publish_at = datetime.strptime(publish_at, "%Y-%m-%d %H:%M:%S")
    return publish_at <= datetime.now()


@bp.route("/my")
@login_required
def my_scheduled():
    db = get_db()
    posts = db.execute(
        """SELECT p.id, p.title, p.publish_at, p.created
           FROM post p
           WHERE p.author_id = ? AND p.publish_at IS NOT NULL
           ORDER BY p.publish_at""",
        (g.user["id"],),
    ).fetchall()
    return render_template("schedule/my.html", posts=posts)


@bp.route("/<int:post_id>/edit", methods=("GET", "POST"))
@login_required
def edit_schedule(post_id):
    db = get_db()
    post = db.execute("SELECT * FROM post WHERE id = ?", (post_id,)).fetchone()
    if post is None:
        abort(404)
    if post["author_id"] != g.user["id"]:
        abort(403)

    if request.method == "POST":
        publish_at = parse_datetime(request.form.get("publish_at", ""))
        error = None
        if request.form.get("publish_at") and publish_at is None:
            error = "Некорректная дата и время."
        if error is None:
            db.execute(
                "UPDATE post SET publish_at = ? WHERE id = ?",
                (publish_at, post_id),
            )
            db.commit()
            flash("Время публикации обновлено.")
            return redirect(url_for("schedule.my_scheduled"))
        flash(error)

    return render_template("schedule/edit.html", post=post)
