from flask import Flask, render_template
from extensions import db

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev_secret_key_123"
app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://postgres:123@127.0.0.1/admin"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# ---- Blueprints ----
from users.routes import users_bp
from roles.routes import roles_bp

app.register_blueprint(users_bp, url_prefix="/user")
app.register_blueprint(roles_bp, url_prefix="/role")


@app.route("/")
def home():
    return render_template("dashboard/index.html")


if __name__ == "__main__":
    app.run(debug=True)
