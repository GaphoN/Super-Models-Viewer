from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from app.models.user import User


class LoginForm(FlaskForm):
    username = StringField('Имя пользователя или Email', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    remember_me = BooleanField('Запомнить меня')
    submit = SubmitField('Войти')


class RegisterForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[
        DataRequired(message='Имя обязательно'),
        Length(min=3, message='от 3 до 64 символов')
    ])

    email = StringField('Email', validators=[
        DataRequired(message='Email обязателен'),
        Email(message='Введите корректный Email')
    ])

    password = PasswordField('Пароль', validators=[
        DataRequired(),
        EqualTo('password', message='Пароли не совпадают')
    ])

    confirm = PasswordField('Имя пользователя', validators=[
        DataRequired(message='Пароль обязателен'),
        Length(min=8, message='Минимум 8 символов')
    ])

    submit = SubmitField('Зарегистрироваться')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Это имя уже занято')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Этот Email уже зарегистрирован')