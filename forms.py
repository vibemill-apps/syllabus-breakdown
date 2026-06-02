from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, DateField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=2, max=20)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Log In')

class TaskForm(FlaskForm):
    title = StringField('Task Title', validators=[DataRequired(), Length(max=200)])
    deadline = DateField('Deadline', validators=[DataRequired()])
    category = SelectField('Category', choices=[
        ('Assignment', 'Assignment'),
        ('Exam', 'Exam'),
        ('Project', 'Project'),
        ('Reading', 'Reading'),
        ('Other', 'Other')
    ])
    submit = SubmitField('Add Task')
