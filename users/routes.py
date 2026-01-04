from flask import Blueprint

users_bp = Blueprint(
    "users",
    __name__,
    url_prefix="/users",
    template_folder="templates_user"
)

@users_bp.route("/", endpoint="list_users")
def list_users():
    data = User.query.all()
    return render_template("user.html", data=data)

@users_bp.route("/add", methods=["GET", "POST"], endpoint="add_user")
def add_user():
    if request.method == "POST":
        user = User(
            username=request.form["username"],
            full_name=request.form["full_name"],
            email=request.form["email"],
            role=request.form["role"],
            is_active=True
        )
        db.session.add(user)
        db.session.commit()
        flash("User created successfully", "success")
        return redirect(url_for("users.list_users"))

    return render_template("user_add.html")

@users_bp.route("/edit/<int:user_id>", methods=["GET", "POST"], endpoint="edit_user")
def edit_user(user_id):
    user = User.query.get_or_404(user_id)

    if request.method == "POST":
        user.username = request.form["username"]
        user.full_name = request.form["full_name"]
        user.email = request.form["email"]
        user.role = request.form["role"]
        db.session.commit()
        flash("User updated", "success")
        return redirect(url_for("users.list_users"))

    return render_template("user_edit.html", user=user)

@users_bp.route("/delete/<int:user_id>", endpoint="delete_user")
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash("User deleted", "success")
    return redirect(url_for("users.list_users"))


@users_bp.route("/data")
def user_data():
    start = int(request.args.get("start", 0))
    length = int(request.args.get("length", 10))
    search = request.args.get("search[value]", "")

    rows = db.session.execute(text("""
        SELECT u.id, u.username, u.full_name, u.email,
               r.name AS role_name, u.is_active
        FROM "user" u
        LEFT JOIN role1 r ON u.role_id = r.id
        WHERE u.username ILIKE :s OR u.full_name ILIKE :s
        ORDER BY u.id OFFSET :start LIMIT :length
    """), {
        "s": f"%{search}%",
        "start": start,
        "length": length
    }).fetchall()

    total = db.session.execute(
        text('SELECT COUNT(*) FROM "user"')
    ).scalar()

    data = [
        {
            "id": r.id,
            "username": r.username,
            "full_name": r.full_name,
            "email": r.email,
            "role": r.role_name,
            "status": "Active" if r.is_active else "Inactive"
        }
        for r in rows
    ]

    return jsonify({
        "recordsTotal": total,
        "recordsFiltered": total,
        "data": data
    })
