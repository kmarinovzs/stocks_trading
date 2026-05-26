from wtforms import StringField, TextAreaField, SubmitField, SearchField, PasswordField, SelectField, EmailField, BooleanField
from flask_wtf import FlaskForm
from wtforms.validators import Email, DataRequired, Length, EqualTo, Regexp

class StockSearchForm(FlaskForm):
    search_field = SearchField('Search a stock ticker', validators = [DataRequired()])
    submit = SubmitField('Search')