from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'yoga-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///yoga.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ─── Models ────────────────────────────────────────────────────────────────────

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    avatar_color = db.Column(db.String(20), default='#7c6af7')
    streak = db.Column(db.Integer, default=0)
    total_minutes = db.Column(db.Integer, default=0)
    joined = db.Column(db.DateTime, default=datetime.utcnow)
    enrollments = db.relationship('Enrollment', backref='user', lazy=True)
    sessions = db.relationship('PracticeSession', backref='user', lazy=True)
    journal_entries = db.relationship('JournalEntry', backref='user', lazy=True)

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    level = db.Column(db.String(50))   # Beginner / Intermediate / Advanced
    category = db.Column(db.String(100))
    duration_weeks = db.Column(db.Integer)
    total_lessons = db.Column(db.Integer)
    icon = db.Column(db.String(10))
    color = db.Column(db.String(20))
    lessons = db.relationship('Lesson', backref='course', lazy=True)
    enrollments = db.relationship('Enrollment', backref='course', lazy=True)

class Lesson(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    duration_minutes = db.Column(db.Integer)
    order = db.Column(db.Integer)
    video_url = db.Column(db.String(300))
    poses = db.relationship('LessonPose', backref='lesson', lazy=True)

class Pose(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    sanskrit = db.Column(db.String(150))
    description = db.Column(db.Text)
    benefits = db.Column(db.Text)
    difficulty = db.Column(db.String(50))
    category = db.Column(db.String(100))
    emoji = db.Column(db.String(10))

class LessonPose(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lesson_id = db.Column(db.Integer, db.ForeignKey('lesson.id'), nullable=False)
    pose_id = db.Column(db.Integer, db.ForeignKey('pose.id'), nullable=False)
    duration_seconds = db.Column(db.Integer, default=60)
    pose = db.relationship('Pose')

class Enrollment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_lessons = db.Column(db.Integer, default=0)
    is_completed = db.Column(db.Boolean, default=False)
    last_accessed = db.Column(db.DateTime, default=datetime.utcnow)

class PracticeSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    lesson_id = db.Column(db.Integer, db.ForeignKey('lesson.id'), nullable=False)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)
    duration_minutes = db.Column(db.Integer)
    mood_before = db.Column(db.Integer)  # 1-5
    mood_after = db.Column(db.Integer)   # 1-5
    lesson = db.relationship('Lesson')

class JournalEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, default=date.today)
    content = db.Column(db.Text)
    mood = db.Column(db.Integer)  # 1-5
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Achievement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(150))
    description = db.Column(db.String(300))
    icon = db.Column(db.String(10))
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─── Helpers ───────────────────────────────────────────────────────────────────

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

@app.context_processor
def inject_current_user():
    return dict(current_user=current_user())

# ─── Routes ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    courses = Course.query.limit(6).all()
    return render_template('index.html', courses=courses)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return redirect(url_for('register'))
        colors = ['#7c6af7', '#f76a8c', '#6ab5f7', '#f7a26a', '#6af7c8']
        import random
        user = User(
            name=name, email=email,
            password=generate_password_hash(password),
            avatar_color=random.choice(colors)
        )
        db.session.add(user)
        db.session.commit()
        session['user_id'] = user.id
        flash('Welcome to ZenFlow!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    user = current_user()
    enrollments = Enrollment.query.filter_by(user_id=user.id).all()
    recent_sessions = PracticeSession.query.filter_by(user_id=user.id)\
        .order_by(PracticeSession.completed_at.desc()).limit(5).all()
    achievements = Achievement.query.filter_by(user_id=user.id).order_by(Achievement.earned_at.desc()).limit(4).all()
    all_courses = Course.query.all()
    enrolled_ids = [e.course_id for e in enrollments]
    suggested = [c for c in all_courses if c.id not in enrolled_ids][:3]
    return render_template('dashboard.html', user=user, enrollments=enrollments,
                           recent_sessions=recent_sessions, achievements=achievements,
                           suggested=suggested)

@app.route('/courses')
@login_required
def courses():
    user = current_user()
    all_courses = Course.query.all()
    enrolled_ids = [e.course_id for e in Enrollment.query.filter_by(user_id=user.id).all()]
    level = request.args.get('level', '')
    category = request.args.get('category', '')
    if level:
        all_courses = [c for c in all_courses if c.level == level]
    if category:
        all_courses = [c for c in all_courses if c.category == category]
    return render_template('courses.html', courses=all_courses, enrolled_ids=enrolled_ids,
                           user=user, level=level, category=category)

@app.route('/course/<int:course_id>')
@login_required
def course_detail(course_id):
    user = current_user()
    course = Course.query.get_or_404(course_id)
    lessons = Lesson.query.filter_by(course_id=course_id).order_by(Lesson.order).all()
    enrollment = Enrollment.query.filter_by(user_id=user.id, course_id=course_id).first()
    completed_sessions = []
    if enrollment:
        completed_sessions = [s.lesson_id for s in PracticeSession.query.filter_by(user_id=user.id).all()]
    return render_template('course_detail.html', course=course, lessons=lessons,
                           enrollment=enrollment, completed_sessions=completed_sessions, user=user)

@app.route('/enroll/<int:course_id>', methods=['POST'])
@login_required
def enroll(course_id):
    user = current_user()
    existing = Enrollment.query.filter_by(user_id=user.id, course_id=course_id).first()
    if not existing:
        enrollment = Enrollment(user_id=user.id, course_id=course_id)
        db.session.add(enrollment)
        db.session.commit()
        flash('Enrolled successfully!', 'success')
    return redirect(url_for('course_detail', course_id=course_id))

@app.route('/lesson/<int:lesson_id>')
@login_required
def lesson(lesson_id):
    user = current_user()
    lesson = Lesson.query.get_or_404(lesson_id)
    poses = LessonPose.query.filter_by(lesson_id=lesson_id).all()
    all_lessons = Lesson.query.filter_by(course_id=lesson.course_id).order_by(Lesson.order).all()
    current_index = next((i for i, l in enumerate(all_lessons) if l.id == lesson_id), 0)
    next_lesson = all_lessons[current_index + 1] if current_index + 1 < len(all_lessons) else None
    prev_lesson = all_lessons[current_index - 1] if current_index > 0 else None
    already_done = PracticeSession.query.filter_by(user_id=user.id, lesson_id=lesson_id).first()
    return render_template('lesson.html', lesson=lesson, poses=poses, user=user,
                           next_lesson=next_lesson, prev_lesson=prev_lesson, already_done=already_done)

@app.route('/complete_lesson/<int:lesson_id>', methods=['POST'])
@login_required
def complete_lesson(lesson_id):
    user = current_user()
    lesson = Lesson.query.get_or_404(lesson_id)
    data = request.get_json()
    existing = PracticeSession.query.filter_by(user_id=user.id, lesson_id=lesson_id).first()
    if not existing:
        ps = PracticeSession(
            user_id=user.id, lesson_id=lesson_id,
            duration_minutes=lesson.duration_minutes,
            mood_before=data.get('mood_before', 3),
            mood_after=data.get('mood_after', 3)
        )
        db.session.add(ps)
        user.total_minutes += lesson.duration_minutes or 0
        enrollment = Enrollment.query.filter_by(user_id=user.id, course_id=lesson.course_id).first()
        if enrollment:
            enrollment.completed_lessons += 1
            enrollment.last_accessed = datetime.utcnow()
            total = Lesson.query.filter_by(course_id=lesson.course_id).count()
            if enrollment.completed_lessons >= total:
                enrollment.is_completed = True
                ach = Achievement(user_id=user.id, title='Course Complete!',
                                  description=f'Finished {lesson.course.title}', icon='🏆')
                db.session.add(ach)
        # Streak & achievements
        check_achievements(user)
        db.session.commit()
    return jsonify({'success': True})

def check_achievements(user):
    sessions_count = PracticeSession.query.filter_by(user_id=user.id).count()
    milestones = [(1, 'First Step', 'Completed your first lesson', '🌱'),
                  (5, 'Finding Rhythm', 'Completed 5 lessons', '🌿'),
                  (10, 'Dedicated Yogi', 'Completed 10 lessons', '🧘'),
                  (25, 'Flow Master', 'Completed 25 lessons', '🌊')]
    for count, title, desc, icon in milestones:
        if sessions_count == count:
            if not Achievement.query.filter_by(user_id=user.id, title=title).first():
                ach = Achievement(user_id=user.id, title=title, description=desc, icon=icon)
                db.session.add(ach)

@app.route('/progress')
@login_required
def progress():
    user = current_user()
    enrollments = Enrollment.query.filter_by(user_id=user.id).all()
    sessions = PracticeSession.query.filter_by(user_id=user.id)\
        .order_by(PracticeSession.completed_at.desc()).all()
    achievements = Achievement.query.filter_by(user_id=user.id).all()
    # Weekly data for chart
    from collections import defaultdict
    weekly = defaultdict(int)
    for s in sessions:
        week_key = s.completed_at.strftime('%Y-W%U')
        weekly[week_key] += s.duration_minutes or 0
    return render_template('progress.html', user=user, enrollments=enrollments,
                           sessions=sessions, achievements=achievements, weekly=dict(weekly))

@app.route('/journal', methods=['GET', 'POST'])
@login_required
def journal():
    user = current_user()
    if request.method == 'POST':
        content = request.form['content']
        mood = int(request.form.get('mood', 3))
        entry = JournalEntry(user_id=user.id, content=content, mood=mood)
        db.session.add(entry)
        db.session.commit()
        flash('Journal entry saved!', 'success')
        return redirect(url_for('journal'))
    entries = JournalEntry.query.filter_by(user_id=user.id)\
        .order_by(JournalEntry.created_at.desc()).all()
    return render_template('journal.html', user=user, entries=entries)

@app.route('/poses')
@login_required
def poses():
    user = current_user()
    all_poses = Pose.query.all()
    category = request.args.get('category', '')
    difficulty = request.args.get('difficulty', '')
    if category:
        all_poses = [p for p in all_poses if p.category == category]
    if difficulty:
        all_poses = [p for p in all_poses if p.difficulty == difficulty]
    return render_template('poses.html', poses=all_poses, user=user,
                           category=category, difficulty=difficulty)

@app.route('/meditation')
@login_required
def meditation():
    user = current_user()
    return render_template('meditation.html', user=user)

# ─── Seed Data ─────────────────────────────────────────────────────────────────

def seed_data():
    if Course.query.first():
        return

    courses_data = [
        ('Morning Sunrise Flow', 'Energize your day with gentle sun salutations and awakening poses.',
         'Beginner', 'Morning', 4, 12, '🌅', '#f7a26a'),
        ('Power Vinyasa', 'Dynamic flows to build strength, flexibility and focus.',
         'Intermediate', 'Strength', 6, 18, '⚡', '#7c6af7'),
        ('Yin & Restore', 'Deep, slow stretches to release tension and restore the body.',
         'Beginner', 'Restoration', 4, 10, '🌙', '#6ab5f7'),
        ('Ashtanga Foundations', 'Learn the classical Ashtanga primary series step by step.',
         'Advanced', 'Traditional', 8, 24, '🔥', '#f76a8c'),
        ('Mindful Hatha', 'Balance mind and body with foundational Hatha postures.',
         'Beginner', 'Balance', 5, 15, '🍃', '#6af7c8'),
        ('Hip Opener Series', 'Targeted sequences to open tight hips and improve flexibility.',
         'Intermediate', 'Flexibility', 3, 9, '🦋', '#f7e26a'),
    ]

    for title, desc, level, cat, weeks, lessons, icon, color in courses_data:
        c = Course(title=title, description=desc, level=level, category=cat,
                   duration_weeks=weeks, total_lessons=lessons, icon=icon, color=color)
        db.session.add(c)
    db.session.flush()

    poses_data = [
        ('Mountain Pose', 'Tadasana', 'The foundation of all standing poses.', 'Improves posture and body awareness.', 'Beginner', 'Standing', '🏔️'),
        ('Downward Dog', 'Adho Mukha Svanasana', 'An iconic full-body stretch.', 'Stretches hamstrings, calves, and spine.', 'Beginner', 'Inversion', '🐕'),
        ('Warrior I', 'Virabhadrasana I', 'A powerful standing pose.', 'Builds strength in legs and opens chest.', 'Beginner', 'Standing', '⚔️'),
        ('Warrior II', 'Virabhadrasana II', 'Strengthens legs and improves stamina.', 'Tones the legs, core, and arms.', 'Beginner', 'Standing', '🛡️'),
        ('Tree Pose', 'Vrksasana', 'A balancing pose mimicking a tree.', 'Improves balance and concentration.', 'Beginner', 'Balance', '🌳'),
        ('Child\'s Pose', 'Balasana', 'A restful, grounding posture.', 'Releases tension in back and hips.', 'Beginner', 'Restoration', '🧸'),
        ('Cobra Pose', 'Bhujangasana', 'A gentle backbend strengthening the spine.', 'Strengthens spine and opens chest.', 'Beginner', 'Backbend', '🐍'),
        ('Pigeon Pose', 'Eka Pada Rajakapotasana', 'A deep hip opener.', 'Releases hip flexors and glutes.', 'Intermediate', 'Hip Opener', '🕊️'),
        ('Crow Pose', 'Bakasana', 'An arm balance requiring core strength.', 'Builds arm and core strength.', 'Advanced', 'Arm Balance', '🦅'),
        ('Headstand', 'Sirsasana', 'The king of all yoga poses.', 'Improves circulation and focus.', 'Advanced', 'Inversion', '🙃'),
        ('Bridge Pose', 'Setu Bandhasana', 'A gentle backbend.', 'Strengthens glutes and opens chest.', 'Beginner', 'Backbend', '🌉'),
        ('Triangle Pose', 'Trikonasana', 'A standing lateral stretch.', 'Stretches hips, groins, and spine.', 'Beginner', 'Standing', '🔺'),
    ]

    pose_objects = []
    for name, sanskrit, desc, benefits, diff, cat, emoji in poses_data:
        p = Pose(name=name, sanskrit=sanskrit, description=desc, benefits=benefits,
                 difficulty=diff, category=cat, emoji=emoji)
        db.session.add(p)
        pose_objects.append(p)
    db.session.flush()

    all_courses = Course.query.all()
    for ci, course in enumerate(all_courses):
        for i in range(1, course.total_lessons + 1):
            lesson = Lesson(
                course_id=course.id,
                title=f'Lesson {i}: {["Warm-Up Flow","Foundation Poses","Building Strength","Deep Stretch","Core Work","Balance & Focus","Relaxation","Integration"][i % 8]}',
                description=f'A guided {20 + (i * 3)} minute session exploring key principles.',
                duration_minutes=20 + (i * 3),
                order=i
            )
            db.session.add(lesson)
            db.session.flush()
            # Add 2-3 poses per lesson
            for pi in range(min(3, len(pose_objects))):
                lp = LessonPose(lesson_id=lesson.id,
                                pose_id=pose_objects[(ci + i + pi) % len(pose_objects)].id,
                                duration_seconds=60)
                db.session.add(lp)

    db.session.commit()
    print("✅ Seed data loaded.")

# ─── Run ───────────────────────────────────────────────────────────────────────

with app.app_context():
    db.create_all()
    seed_data()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
