from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev_secret_key_123"
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:123@127.0.0.1/admin'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# ========================
# HOME
# ========================
@app.route('/')
def home():
    return render_template('dashboard/index.html')


# ========================
# USERS LIST
# ========================
@app.route('/user/')
def user():
    result = db.session.execute(text("""
        SELECT u.id, u.username, u.full_name, u.email,
               r.name AS role_name,
               u.role_id,
               u.is_active
        FROM "user" u
        LEFT JOIN role1 r ON u.role_id = r.id
        ORDER BY u.id
    """))

    data = [
        dict(
            id=r.id,
            username=r.username,
            full_name=r.full_name,
            email=r.email,
            role=r.role_name,
            role_id=r.role_id,
            is_active=r.is_active
        )
        for r in result
    ]

    return render_template('user/user.html', data=data)


# ========================
# ADD USER
# ========================
@app.route('/user/add/', methods=['GET', 'POST'])
def user_add():
    if request.method == 'POST':
        db.session.execute(text("""
            INSERT INTO "user" (username, full_name, email, role_id, is_active)
            VALUES (:u, :f, :e, :r, :a)
        """), {
            "u": request.form['username'],
            "f": request.form['fullname'],
            "e": request.form['email'],
            "r": request.form['role_id'],
            "a": 'user_status' in request.form
        })

        db.session.commit()
        return redirect(url_for('user'))

    roles = db.session.execute(
        text("SELECT id, name FROM role1 WHERE is_active = true")
    ).fetchall()

    return render_template('user/user_add.html', roles=roles)


# ========================
# EDIT USER
# ========================
@app.route('/user/edit/<int:user_id>/', methods=['GET', 'POST'])
def user_edit(user_id):

    row = db.session.execute(text("""
        SELECT id, username, full_name, email, role_id, is_active
        FROM "user"
        WHERE id = :id
    """), {"id": user_id}).fetchone()

    if not row:
        return "User not found", 404

    if request.method == 'POST':
        db.session.execute(text("""
            UPDATE "user"
            SET username = :u,
                full_name = :f,
                email = :e,
                role_id = :r,
                is_active = :a
            WHERE id = :id
        """), {
            "u": request.form['username'],
            "f": request.form['fullname'],
            "e": request.form['email'],
            "r": request.form['role_id'],
            "a": 'user_status' in request.form,
            "id": user_id
        })

        db.session.commit()
        return redirect(url_for('user'))

    data = dict(row)

    roles = db.session.execute(
        text("SELECT id, name FROM role1 WHERE is_active = true")
    ).fetchall()

    return render_template('user/user_edit.html', data=data, roles=roles)


# ========================
# DELETE USER (SweetAlert)
# ========================
@app.route('/user/delete/<int:user_id>/')
def user_delete(user_id):
    db.session.execute(
        text('DELETE FROM "user" WHERE id = :id'),
        {"id": user_id}
    )
    db.session.commit()
    return redirect(url_for('user'))


# ========================
# USER DATATABLE API
# ========================
@app.route('/user/data')
def user_data():
    start = int(request.args.get("start", 0))
    length = int(request.args.get("length", 10))
    search = request.args.get("search[value]", "")

    rows = db.session.execute(text("""
        SELECT u.id, u.username, u.full_name, u.email,
               r.name AS role_name,
               u.is_active
        FROM "user" u
        LEFT JOIN role1 r ON u.role_id = r.id
        WHERE u.username ILIKE :s OR u.full_name ILIKE :s
        ORDER BY u.id
        OFFSET :start LIMIT :length
    """), {
        "s": f"%{search}%",
        "start": start,
        "length": length
    }).fetchall()

    total = db.session.execute(
        text('SELECT COUNT(*) FROM "user"')
    ).scalar()

    data = [{
        "id": r.id,
        "username": r.username,
        "full_name": r.full_name,
        "email": r.email,
        "role": r.role_name,
        "status": "Active" if r.is_active else "Inactive",
        "actions": f"""
            <div class='dropdown dropdown-action'>
              <a class='action-icon dropdown-toggle' data-toggle='dropdown'>
                <i class='material-icons'>more_vert</i>
              </a>
              <div class='dropdown-menu dropdown-menu-right'>
                <a class='dropdown-item' href='/user/edit/{r.id}/'>
                    <i class='fa fa-pencil m-r-5'></i> Edit
                </a>
                <a class='dropdown-item delete-user' data-id='{r.id}' href='#'>
                    <i class='fa fa-trash-o m-r-5'></i> Delete
                </a>
              </div>
            </div>
        """
    } for r in rows]

    return jsonify({
        "recordsTotal": total,
        "recordsFiltered": total,
        "data": data
    })


# ========================
# ROLES (UNCHANGED, CLEAN)
# ========================
@app.route('/role/')
def role_list():
    result = db.session.execute(
        text('SELECT id, name, description, is_active FROM role1')
    )
    data = [dict(id=r.id, name=r.name,
                 description=r.description, is_active=r.is_active)
            for r in result]
    return render_template('roles/role.html', data=data)

@app.route('/role/add/', methods=['GET', 'POST'])
def role_add():
    if request.method == 'POST':
        name = request.form['Fullname']
        description = request.form['Description']
        is_active = 'is_active' in request.form

        db.session.execute(text("""
            INSERT INTO role1 (name, description, is_active)
            VALUES (:n, :d, :a)
        """), {
            "n": name,
            "d": description,
            "a": is_active
        })

        db.session.commit()
        return redirect(url_for('role_list'))

    return render_template('roles/role_add.html')


@app.route('/role/edit/<int:role_id>/', methods=['GET', 'POST'])
def role_edit(role_id):
    result = db.session.execute(text("""
        SELECT id, name, description, is_active
        FROM role1
        WHERE id = :id
    """), {"id": role_id}).fetchone()

    if not result:
        return "Role not found", 404

    data = {
        "id": result.id,
        "name": result.name,
        "description": result.description,
        "is_active": result.is_active
    }

    if request.method == 'POST':
        db.session.execute(text("""
            UPDATE role1
            SET name = :n,
                description = :d,
                is_active = :a
            WHERE id = :id
        """), {
            "n": request.form['name'],
            "d": request.form['description'],
            "a": 'is_active' in request.form,
            "id": role_id
        })
        db.session.commit()
        return redirect(url_for('role_list'))

    return render_template('roles/role_edit.html', data=data)



@app.route('/role/delete/<int:role_id>/', methods=['POST'])
def role_delete(role_id):
    db.session.execute(
        text("DELETE FROM role1 WHERE id = :id"),
        {"id": role_id}
    )
    db.session.commit()
    return redirect(url_for('role_list'))


@app.route('/roles/select2')
def roles_select2():
    rows = db.session.execute(
        text("SELECT id, name FROM role1 WHERE is_active = true")
    ).fetchall()

    return jsonify([{"id": r.id, "text": r.name} for r in rows])


if __name__ == '__main__':
    app.run(debug=True)
