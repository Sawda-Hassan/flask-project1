from flask import Blueprint, render_template, request, redirect, url_for
from sqlalchemy import text
from extensions import db

# --- Blueprint must be defined here ---
roles_bp = Blueprint("roles", __name__)

# --------------- ROUTES ----------------

@roles_bp.route("/")
def list_roles():
    result = db.session.execute(
        text("SELECT id, name, description, is_active FROM role1")
    ).fetchall()

    data = [
        dict(id=r[0], name=r[1], description=r[2], is_active=r[3])
        for r in result
    ]

    return render_template("roles/role.html", data=data)


@roles_bp.route("/add", methods=["GET", "POST"])
def add_role():
    if request.method == "POST":
        db.session.execute(
            text("""
                INSERT INTO role1 (name, description, is_active)
                VALUES (:n, :d, :a)
            """),
            {
                "n": request.form["Fullname"],
                "d": request.form["Description"],
                "a": "is_active" in request.form,
            },
        )
        db.session.commit()
        return redirect(url_for("roles.list_roles"))

    return render_template("roles/role_add.html")


@roles_bp.route("/edit/<int:role_id>", methods=["GET", "POST"])
def edit_role(role_id):
    row = db.session.execute(
        text("SELECT id, name, description, is_active FROM role1 WHERE id=:id"),
        {"id": role_id},
    ).fetchone()

    data = dict(id=row[0], name=row[1], description=row[2], is_active=row[3])

    if request.method == "POST":
        db.session.execute(
            text("""
                UPDATE role1
                SET name=:n, description=:d, is_active=:a
                WHERE id=:id
            """),
            {
                "n": request.form["name"],
                "d": request.form["description"],
                "a": "is_active" in request.form,
                "id": role_id,
            },
        )
        db.session.commit()
        return redirect(url_for("roles.list_roles"))

    return render_template("roles/role_edit.html", data=data)


@roles_bp.route("/delete/<int:role_id>", methods=["POST"])
def delete_role(role_id):
    db.session.execute(
        text("DELETE FROM role1 WHERE id=:id"),
        {"id": role_id},
    )
    db.session.commit()
    return redirect(url_for("roles.list_roles"))
