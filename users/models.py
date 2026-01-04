from extensions import db   # 👈 add this

class User(db.Model):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150))
    role_id = db.Column(db.Integer)
    is_active = db.Column(db.Boolean, default=True)
