from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField, SubmitField
from wtforms.validators import DataRequired

class UserForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    full_name = StringField("Full Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired()])
    user_type = StringField("User Type", validators=[DataRequired()])
    user_status = BooleanField("Active")
    submit = SubmitField("Save")
