from wtforms import StringField, TextAreaField, SubmitField, SearchField, PasswordField, SelectField, EmailField, BooleanField
from flask_wtf import FlaskForm, RecaptchaField
from wtforms.validators import Email, DataRequired, Length, EqualTo, Regexp


class RegisterForm(FlaskForm):
    level = SelectField('Level of experience', choices =
                        [('beginner', 'Beginner - $10 000'), ('intermediate', 'Intermediate - $50 000'), ('advanced', 'Advanced - $100 000')])
    email = EmailField('Email', validators=[Email()])
    username = StringField('Username', validators = [DataRequired(), Length(min=5, max=30)])
    password = PasswordField('Password', validators = [DataRequired(), Length(min=10, max=64)])
    confirmation = PasswordField('Confirm your password', validators = 
                                 [DataRequired(), EqualTo('password', message='Passwords do not match')])
    
    #recaptcha = RecaptchaField()
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    username = StringField('Username', validators = [DataRequired(), Length(min=5, max=30)])
    password = PasswordField('Password', validators = [DataRequired(), Length(min=10, max=30)])
    remember_me = BooleanField('Remember me')

    #recaptcha = RecaptchaField()
    submit = SubmitField('Log In')
