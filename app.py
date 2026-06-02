import os
from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import requests
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///studyplanner.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Import models and forms after db init to avoid circular imports
from models import User, Task
from forms import LoginForm, TaskForm

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        tasks = Task.query.filter_by(user_id=current_user.id).order_by(Task.deadline).all()
        return render_template('index.html', tasks=tasks, form=TaskForm())
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            flash('Logged in successfully.', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password.', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/add', methods=['POST'])
@login_required
def add_task():
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            deadline=form.deadline.data,
            category=form.category.data,
            user_id=current_user.id
        )
        db.session.add(task)
        db.session.commit()
        flash('Task added!', 'success')
        return redirect(url_for('index'))
    flash('Error adding task.', 'danger')
    return redirect(url_for('index'))

@app.route('/delete/<int:task_id>')
@login_required
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('index'))
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted.', 'success')
    return redirect(url_for('index'))

@app.route('/toggle/<int:task_id>')
@login_required
def toggle_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('index'))
    task.completed = not task.completed
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/ask', methods=['POST'])
@login_required
def ask_cerebras():
    """
    Simulate Cerebras-powered schedule suggestion.
    In production, this would call the Cerebras API with the user's tasks.
    """
    question = request.form.get('question', '')
    tasks = Task.query.filter_by(user_id=current_user.id).all()
    
    # Build a mock response based on tasks
    if not tasks:
        response_text = "You have no tasks yet. Add some assignments or exams!"
    else:
        # Simple mock: suggest starting the earliest deadline task first
        earliest = min(tasks, key=lambda t: t.deadline)
        response_text = f"Based on your workload, I recommend focusing on '{earliest.title}' (due {earliest.deadline.strftime('%Y-%m-%d')}) first. For the final project, start at least 2 weeks before the deadline to avoid conflicts."
    
    # If CEREBRAS_API_KEY is set, call the real API
    api_key = os.environ.get('CEREBRAS_API_KEY')
    if api_key and question:
        try:
            # Example: using Cerebras API endpoint (hypothetical)
            headers = {'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'}
            payload = {
                'model': 'cerebras-7b',
                'messages': [
                    {'role': 'system', 'content': 'You are a study planner assistant.'},
                    {'role': 'user', 'content': f"Tasks: {[t.title for t in tasks]}. Question: {question}"}
                ]
            }
            resp = requests.post('https://api.cerebras.ai/v1/chat/completions', json=payload, headers=headers, timeout=10)
            if resp.status_code == 200:
                response_text = resp.json()['choices'][0]['message']['content']
        except Exception as e:
            response_text = f"Cerebras API error: {str(e)}"
    
    return jsonify({'response': response_text})

@app.route('/calendar')
@login_required
def calendar_view():
    tasks = Task.query.filter_by(user_id=current_user.id).order_by(Task.deadline).all()
    # Build a simple week-by-week breakdown
    weeks = {}
    for task in tasks:
        week_start = task.deadline - timedelta(days=task.deadline.weekday())
        week_key = week_start.strftime('%Y-%m-%d')
        if week_key not in weeks:
            weeks[week_key] = []
        weeks[week_key].append(task)
    return render_template('calendar.html', weeks=weeks)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Create demo user if not exists
        if not User.query.filter_by(username='student').first():
            demo_user = User(username='student', password_hash=generate_password_hash('pass'))
            db.session.add(demo_user)
            db.session.commit()
    app.run(debug=True)
# tweak
# recheck this
# nudge
# hmm
