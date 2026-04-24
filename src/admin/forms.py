from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, BooleanField, SelectField, FileField
from wtforms.validators import DataRequired, ValidationError, Optional
from src.models import Voter, ElectionPeriod
from flask_wtf.file import FileAllowed

class FileUploadForm(FlaskForm):
    file = FileField('Archivo CSV', validators=[DataRequired(), FileAllowed(['csv', 'xlsx'], '¡Solo archivos CSV o Excel!')])
    submit = SubmitField('Subir')

class ElectionPeriodForm(FlaskForm):
    name = StringField('Nombre del Período Electoral', validators=[DataRequired()])
    submit = SubmitField('Crear Período')

class CandidateListForm(FlaskForm):
    name = StringField('Nombre de la Lista', validators=[DataRequired()])
    image = FileField('Imagen de la Lista', validators=[Optional(), FileAllowed(['jpg', 'png', 'jpeg'], '¡Solo imágenes!')])
    submit = SubmitField('Crear Lista')

class AddCandidateForm(FlaskForm):
    dignity = StringField('Cargo', validators=[DataRequired()])
    voter = SelectField('Votante', coerce=int, validators=[DataRequired()])
    image = FileField('Imagen del Candidato', validators=[Optional(), FileAllowed(['jpg', 'png', 'jpeg'], '¡Solo imágenes!')])
    submit = SubmitField('Agregar Candidato')

    def __init__(self, *args, **kwargs):
        super(AddCandidateForm, self).__init__(*args, **kwargs)
        self.voter.choices = []

class EditCandidateForm(FlaskForm):
    dignity = StringField('Cargo', validators=[DataRequired()])
    image = FileField('Nueva Imagen del Candidato', validators=[Optional(), FileAllowed(['jpg', 'png', 'jpeg'], '¡Solo imágenes!')])
    submit = SubmitField('Actualizar Candidato')

class VoterForm(FlaskForm):
    name = StringField('Nombre', validators=[DataRequired()])
    lastname = StringField('Apellido', validators=[DataRequired()])
    cedula = StringField('Cédula', validators=[DataRequired()])
    submit = SubmitField('Actualizar Votante')

    def __init__(self, original_cedula=None, *args, **kwargs):
        super(VoterForm, self).__init__(*args, **kwargs)
        self.original_cedula = original_cedula

    def validate_cedula(self, cedula):
        if cedula.data != self.original_cedula:
            voter = Voter.query.filter_by(cedula=cedula.data).first()
            if voter:
                raise ValidationError('Esta cédula ya está en uso. Por favor, elige una diferente.')
