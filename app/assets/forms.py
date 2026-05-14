from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import Optional, Length, DataRequired


class AssetUploadForm(FlaskForm):
    asset_file = FileField('Выберите файл', validators=[
        FileRequired(message='Файл обязателен'),
        FileAllowed(['fbx', 'obj', 'gltf', 'glb', 'zip'], 'Только 3D-модели')
    ])

    display_name = StringField('Название модели', validators=[
        Optional(),
        Length(max=256)
    ])

    description = TextAreaField('Описание', validators=[Optional()])
    submit = SubmitField('Загрузить')


class DemoUploadForm(FlaskForm):
    asset_file = FileField('Выберите файл', validators=[
        FileRequired(message='Файл обязателен'),
        FileAllowed(['fbx', 'obj', 'glb'], 'Только 3D-модели (FBX, OBJ, GLB)')
    ])
    display_name = StringField('Название модели', validators=[
        DataRequired(message='Название обязательно'),
        Length(max=256)
    ])
    submit = SubmitField('Загрузить демо-модель')