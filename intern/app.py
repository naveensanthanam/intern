"""
Internship and Industrial Training Portal
A Flask-based web application for managing student internships and company placements
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from functools import wraps
import re

app = Flask(__name__)
app.config['SECRET_KEY'] = 'internship_portal_secret_key_2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///internship_portal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'doc', 'docx'}

db = SQLAlchemy(app)

# ==================== DATABASE MODELS ====================

class User(db.Model):
    """User model for both students and companies"""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)  # 'student' or 'company'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    student = db.relationship('Student', backref='user', uselist=False, lazy=True)
    company = db.relationship('Company', backref='user', uselist=False, lazy=True)

class Student(db.Model):
    """Student profile model"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20))
    college = db.Column(db.String(200))
    degree = db.Column(db.String(100))
    graduation_year = db.Column(db.Integer)
    skills = db.Column(db.Text)  # Comma-separated skills
    experience = db.Column(db.Text)
    resume_path = db.Column(db.String(500))
    cgpa = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    applications = db.relationship('Application', backref='student', lazy=True)

class Company(db.Model):
    """Company profile model"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    website = db.Column(db.String(500))
    description = db.Column(db.Text)
    industry = db.Column(db.String(100))
    location = db.Column(db.String(200))
    logo_path = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    internships = db.relationship('Internship', backref='company', lazy=True)

class Internship(db.Model):
    """Internship posting model"""
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    required_skills = db.Column(db.Text, nullable=False)  # Comma-separated skills
    duration = db.Column(db.String(50), nullable=False)  # e.g., "3 months", "6 months"
    stipend = db.Column(db.String(50))
    location = db.Column(db.String(200))
    placement_opportunity = db.Column(db.Boolean, default=False)
    min_cgpa = db.Column(db.Float, default=0.0)
    vacancies = db.Column(db.Integer, default=1)
    deadline = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='active')  # active, closed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    applications = db.relationship('Application', backref='internship', lazy=True)

class Application(db.Model):
    """Student application for internship"""
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    internship_id = db.Column(db.Integer, db.ForeignKey('internship.id'), nullable=False)
    cover_letter = db.Column(db.Text)
    status = db.Column(db.String(30), default='pending')  # pending, shortlisted, interviewed, selected, rejected
    match_score = db.Column(db.Float, default=0.0)  # Skill match percentage
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Placement(db.Model):
    """Placement record for selected students"""
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    internship_id = db.Column(db.Integer, db.ForeignKey('internship.id'), nullable=False)
    position = db.Column(db.String(200), nullable=False)
    package = db.Column(db.String(50))
    placement_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='active')  # active, completed

# ==================== HELPER FUNCTIONS ====================

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def student_required(f):
    """Decorator to require student role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'error')
            return redirect(url_for('login'))
        if session.get('user_type') != 'student':
            flash('This page is only accessible to students.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def company_required(f):
    """Decorator to require company role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'error')
            return redirect(url_for('login'))
        if session.get('user_type') != 'company':
            flash('This page is only accessible to companies.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def calculate_skill_match(student_skills, required_skills):
    """
    Calculate skill match percentage between student and internship requirements
    Returns a percentage score (0-100)
    """
    if not student_skills or not required_skills:
        return 0.0
    
    # Normalize skills (lowercase, strip whitespace)
    student_set = set(skill.strip().lower() for skill in student_skills.split(',') if skill.strip())
    required_set = set(skill.strip().lower() for skill in required_skills.split(',') if skill.strip())
    
    if not required_set:
        return 100.0
    
    # Calculate intersection
    matching_skills = student_set.intersection(required_set)
    
    # Calculate percentage
    match_percentage = (len(matching_skills) / len(required_set)) * 100
    
    return round(match_percentage, 2)

def get_matched_skills(student_skills, required_skills):
    """Get list of matched skills"""
    if not student_skills or not required_skills:
        return []
    
    student_set = set(skill.strip().lower() for skill in student_skills.split(',') if skill.strip())
    required_set = set(skill.strip().lower() for skill in required_skills.split(',') if skill.strip())
    
    return list(student_set.intersection(required_set))

def get_missing_skills(student_skills, required_skills):
    """Get list of missing skills"""
    if not required_skills:
        return []
    
    student_set = set(skill.strip().lower() for skill in student_skills.split(',') if skill.strip()) if student_skills else set()
    required_set = set(skill.strip().lower() for skill in required_skills.split(',') if skill.strip())
    
    return list(required_set - student_set)

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Home page"""
    # Get featured internships
    featured_internships = Internship.query.filter_by(status='active').order_by(Internship.created_at.desc()).limit(6).all()
    
    # Get statistics
    stats = {
        'total_students': Student.query.count(),
        'total_companies': Company.query.count(),
        'total_internships': Internship.query.filter_by(status='active').count(),
        'total_placements': Placement.query.count()
    }
    
    return render_template('index.html', internships=featured_internships, stats=stats)

# ==================== AUTHENTICATION ROUTES ====================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user_type = request.form.get('user_type')
        
        user = User.query.filter_by(email=email, user_type=user_type).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['user_type'] = user.user_type
            session['email'] = user.email
            
            flash('Login successful!', 'success')
            
            if user.user_type == 'student':
                return redirect(url_for('student_dashboard'))
            else:
                return redirect(url_for('company_dashboard'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registration page"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        user_type = request.form.get('user_type')
        
        # Validation
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('register'))
        
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered.', 'error')
            return redirect(url_for('register'))
        
        # Create user
        hashed_password = generate_password_hash(password)
        new_user = User(email=email, password=hashed_password, user_type=user_type)
        db.session.add(new_user)
        db.session.commit()
        
        # Create profile based on user type
        if user_type == 'student':
            name = request.form.get('name')
            new_student = Student(user_id=new_user.id, name=name, email=email)
            db.session.add(new_student)
        else:
            company_name = request.form.get('company_name')
            new_company = Company(user_id=new_user.id, name=company_name, email=email)
            db.session.add(new_company)
        
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """Logout"""
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

# ==================== STUDENT ROUTES ====================

@app.route('/student/dashboard')
@student_required
def student_dashboard():
    """Student dashboard"""
    user_id = session.get('user_id')
    student = Student.query.filter_by(user_id=user_id).first()
    
    if not student:
        return redirect(url_for('student_profile'))
    
    # Get recommended internships based on skill matching
    all_internships = Internship.query.filter_by(status='active').all()
    recommended = []
    
    for internship in all_internships:
        match_score = calculate_skill_match(student.skills, internship.required_skills)
        if match_score > 0:
            recommended.append({
                'internship': internship,
                'match_score': match_score,
                'matched_skills': get_matched_skills(student.skills, internship.required_skills)
            })
    
    # Sort by match score
    recommended.sort(key=lambda x: x['match_score'], reverse=True)
    recommended = recommended[:10]  # Top 10 recommendations
    
    # Get student's applications
    applications = Application.query.filter_by(student_id=student.id).order_by(Application.applied_at.desc()).all()
    
    # Get placement status
    placement = Placement.query.filter_by(student_id=student.id).first()
    
    return render_template('student_dashboard.html', 
                         student=student, 
                         recommended=recommended, 
                         applications=applications,
                         placement=placement)

@app.route('/student/profile', methods=['GET', 'POST'])
@student_required
def student_profile():
    """Student profile management"""
    user_id = session.get('user_id')
    student = Student.query.filter_by(user_id=user_id).first()
    
    if request.method == 'POST':
        if not student:
            student = Student(user_id=user_id)
            db.session.add(student)
        
        student.name = request.form.get('name')
        student.phone = request.form.get('phone')
        student.college = request.form.get('college')
        student.degree = request.form.get('degree')
        student.graduation_year = request.form.get('graduation_year')
        student.skills = request.form.get('skills')
        student.experience = request.form.get('experience')
        student.cgpa = float(request.form.get('cgpa', 0) or 0)
        
        # Handle resume upload
        if 'resume' in request.files:
            file = request.files['resume']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{student.name}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                student.resume_path = filename
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('student_dashboard'))
    
    return render_template('student_profile.html', student=student)

@app.route('/internships')
def internships():
    """Browse all internships"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    skill_filter = request.args.get('skill', '')
    
    query = Internship.query.filter_by(status='active')
    
    if search:
        query = query.filter(Internship.title.contains(search) | 
                           Internship.description.contains(search))
    
    if skill_filter:
        query = query.filter(Internship.required_skills.contains(skill_filter))
    
    internships_list = query.order_by(Internship.created_at.desc()).paginate(page=page, per_page=10)
    
    return render_template('internships.html', internships=internships_list, search=search, skill_filter=skill_filter)

@app.route('/internship/<int:internship_id>')
def internship_detail(internship_id):
    """Internship detail page"""
    internship = Internship.query.get_or_404(internship_id)
    
    match_score = 0
    matched_skills = []
    missing_skills = []
    already_applied = False
    
    if 'user_id' in session and session.get('user_type') == 'student':
        student = Student.query.filter_by(user_id=session['user_id']).first()
        if student:
            match_score = calculate_skill_match(student.skills, internship.required_skills)
            matched_skills = get_matched_skills(student.skills, internship.required_skills)
            missing_skills = get_missing_skills(student.skills, internship.required_skills)
            already_applied = Application.query.filter_by(student_id=student.id, internship_id=internship_id).first() is not None
    
    return render_template('internship_detail.html', 
                         internship=internship, 
                         match_score=match_score,
                         matched_skills=matched_skills,
                         missing_skills=missing_skills,
                         already_applied=already_applied)

@app.route('/apply/<int:internship_id>', methods=['GET', 'POST'])
@student_required
def apply_internship(internship_id):
    """Apply for internship"""
    user_id = session.get('user_id')
    student = Student.query.filter_by(user_id=user_id).first()
    internship = Internship.query.get_or_404(internship_id)
    
    # Check if already applied
    existing = Application.query.filter_by(student_id=student.id, internship_id=internship_id).first()
    if existing:
        flash('You have already applied for this internship.', 'error')
        return redirect(url_for('internship_detail', internship_id=internship_id))
    
    if request.method == 'POST':
        cover_letter = request.form.get('cover_letter')
        match_score = calculate_skill_match(student.skills, internship.required_skills)
        
        application = Application(
            student_id=student.id,
            internship_id=internship_id,
            cover_letter=cover_letter,
            match_score=match_score
        )
        
        db.session.add(application)
        db.session.commit()
        
        flash('Application submitted successfully!', 'success')
        return redirect(url_for('student_dashboard'))
    
    return render_template('apply.html', internship=internship, student=student)

# ==================== COMPANY ROUTES ====================

@app.route('/company/dashboard')
@company_required
def company_dashboard():
    """Company dashboard"""
    user_id = session.get('user_id')
    company = Company.query.filter_by(user_id=user_id).first()
    
    if not company:
        return redirect(url_for('company_profile'))
    
    # Get company's internships
    internships_list = Internship.query.filter_by(company_id=company.id).order_by(Internship.created_at.desc()).all()
    
    # Get statistics
    total_applications = 0
    shortlisted = 0
    selected = 0
    
    for internship in internships_list:
        total_applications += len(internship.applications)
        shortlisted += Application.query.filter_by(internship_id=internship.id, status='shortlisted').count()
        selected += Application.query.filter_by(internship_id=internship.id, status='selected').count()
    
    stats = {
        'total_internships': len(internships_list),
        'total_applications': total_applications,
        'shortlisted': shortlisted,
        'selected': selected
    }
    
    return render_template('company_dashboard.html', company=company, internships=internships_list, stats=stats)

@app.route('/company/profile', methods=['GET', 'POST'])
@company_required
def company_profile():
    """Company profile management"""
    user_id = session.get('user_id')
    company = Company.query.filter_by(user_id=user_id).first()
    
    if request.method == 'POST':
        if not company:
            company = Company(user_id=user_id)
            db.session.add(company)
        
        company.name = request.form.get('name')
        company.website = request.form.get('website')
        company.description = request.form.get('description')
        company.industry = request.form.get('industry')
        company.location = request.form.get('location')
        
        db.session.commit()
        flash('Company profile updated successfully!', 'success')
        return redirect(url_for('company_dashboard'))
    
    return render_template('company_profile.html', company=company)

@app.route('/company/post-internship', methods=['GET', 'POST'])
@company_required
def post_internship():
    """Post new internship"""
    user_id = session.get('user_id')
    company = Company.query.filter_by(user_id=user_id).first()
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        required_skills = request.form.get('required_skills')
        duration = request.form.get('duration')
        stipend = request.form.get('stipend')
        location = request.form.get('location')
        placement_opportunity = request.form.get('placement_opportunity') == 'on'
        min_cgpa = float(request.form.get('min_cgpa', 0) or 0)
        vacancies = int(request.form.get('vacancies', 1) or 1)
        deadline_str = request.form.get('deadline')
        
        deadline = None
        if deadline_str:
            deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
        
        internship = Internship(
            company_id=company.id,
            title=title,
            description=description,
            required_skills=required_skills,
            duration=duration,
            stipend=stipend,
            location=location,
            placement_opportunity=placement_opportunity,
            min_cgpa=min_cgpa,
            vacancies=vacancies,
            deadline=deadline
        )
        
        db.session.add(internship)
        db.session.commit()
        
        flash('Internship posted successfully!', 'success')
        return redirect(url_for('company_dashboard'))
    
    return render_template('post_internship.html')

@app.route('/company/applications/<int:internship_id>')
@company_required
def view_applications(internship_id):
    """View applications for an internship"""
    user_id = session.get('user_id')
    company = Company.query.filter_by(user_id=user_id).first()
    internship = Internship.query.get_or_404(internship_id)
    
    # Verify ownership
    if internship.company_id != company.id:
        flash('Access denied.', 'error')
        return redirect(url_for('company_dashboard'))
    
    # Get filter
    status_filter = request.args.get('status', 'all')
    
    query = Application.query.filter_by(internship_id=internship_id)
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    applications = query.order_by(Application.match_score.desc()).all()
    
    return render_template('view_applications.html', 
                         internship=internship, 
                         applications=applications,
                         status_filter=status_filter)

@app.route('/company/application/<int:application_id>/update', methods=['POST'])
@company_required
def update_application_status(application_id):
    """Update application status"""
    application = Application.query.get_or_404(application_id)
    user_id = session.get('user_id')
    company = Company.query.filter_by(user_id=user_id).first()
    
    # Verify ownership
    if application.internship.company_id != company.id:
        return jsonify({'success': False, 'message': 'Access denied'})
    
    new_status = request.form.get('status')
    application.status = new_status
    application.updated_at = datetime.utcnow()
    
    # If selected, create placement record
    if new_status == 'selected':
        existing_placement = Placement.query.filter_by(
            student_id=application.student_id,
            internship_id=application.internship_id
        ).first()
        
        if not existing_placement:
            placement = Placement(
                student_id=application.student_id,
                company_id=company.id,
                internship_id=application.internship_id,
                position=application.internship.title
            )
            db.session.add(placement)
    
    db.session.commit()
    
    flash('Application status updated successfully!', 'success')
    return redirect(url_for('view_applications', internship_id=application.internship_id))

@app.route('/company/resume-filter/<int:internship_id>')
@company_required
def resume_filter(internship_id):
    """Resume filtering based on skills and CGPA"""
    user_id = session.get('user_id')
    company = Company.query.filter_by(user_id=user_id).first()
    internship = Internship.query.get_or_404(internship_id)
    
    # Verify ownership
    if internship.company_id != company.id:
        flash('Access denied.', 'error')
        return redirect(url_for('company_dashboard'))
    
    # Get filter parameters
    min_match_score = request.args.get('min_match', 0, type=float)
    min_cgpa = request.args.get('min_cgpa', 0, type=float)
    
    # Get all applications with filters
    applications = Application.query.filter_by(internship_id=internship_id).all()
    
    filtered = []
    for app in applications:
        student = app.student
        if app.match_score >= min_match_score and (not student.cgpa or student.cgpa >= min_cgpa):
            filtered.append({
                'application': app,
                'student': student,
                'match_score': app.match_score,
                'matched_skills': get_matched_skills(student.skills, internship.required_skills)
            })
    
    # Sort by match score
    filtered.sort(key=lambda x: x['match_score'], reverse=True)
    
    return render_template('resume_filter.html',
                         internship=internship,
                         filtered_applications=filtered,
                         min_match=min_match_score,
                         min_cgpa=min_cgpa)

@app.route('/download/resume/<int:student_id>')
@company_required
def download_resume(student_id):
    """Download student resume"""
    student = Student.query.get_or_404(student_id)
    
    if not student.resume_path:
        flash('No resume available.', 'error')
        return redirect(request.referrer)
    
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], student.resume_path)
    
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        flash('Resume file not found.', 'error')
        return redirect(request.referrer)

# ==================== API ROUTES ====================

@app.route('/api/skills/suggest')
def suggest_skills():
    """Suggest skills based on input"""
    query = request.args.get('q', '').lower()
    
    # Common technical skills
    all_skills = [
        'Python', 'Java', 'JavaScript', 'C++', 'C#', 'Ruby', 'Go', 'Rust', 'Swift', 'Kotlin',
        'HTML', 'CSS', 'React', 'Angular', 'Vue.js', 'Node.js', 'Django', 'Flask', 'Spring',
        'SQL', 'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Oracle', 'SQLite',
        'Machine Learning', 'Deep Learning', 'Data Science', 'TensorFlow', 'PyTorch', 'NLP',
        'AWS', 'Azure', 'Google Cloud', 'Docker', 'Kubernetes', 'DevOps', 'CI/CD',
        'Git', 'GitHub', 'GitLab', 'Jira', 'Agile', 'Scrum',
        'Data Structures', 'Algorithms', 'Problem Solving', 'System Design',
        'Communication', 'Leadership', 'Team Work', 'Project Management',
        'Android', 'iOS', 'React Native', 'Flutter', 'Mobile Development',
        'Testing', 'Selenium', 'Jenkins', 'Quality Assurance',
        'UI/UX Design', 'Figma', 'Adobe XD', 'Photoshop'
    ]
    
    suggestions = [skill for skill in all_skills if query in skill.lower()]
    
    return jsonify({'suggestions': suggestions[:10]})

@app.route('/api/match-score/<int:student_id>/<int:internship_id>')
def get_match_score(student_id, internship_id):
    """Get skill match score"""
    student = Student.query.get_or_404(student_id)
    internship = Internship.query.get_or_404(internship_id)
    
    match_score = calculate_skill_match(student.skills, internship.required_skills)
    matched = get_matched_skills(student.skills, internship.required_skills)
    missing = get_missing_skills(student.skills, internship.required_skills)
    
    return jsonify({
        'match_score': match_score,
        'matched_skills': matched,
        'missing_skills': missing
    })

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

# ==================== INITIALIZE DATABASE ====================

def init_db():
    """Initialize database with sample data"""
    with app.app_context():
        db.create_all()
        
        # Check if database is empty
        if User.query.first() is None:
            # Create sample companies
            companies_data = [
                {'name': 'Infosys', 'email': 'hr@infosys.com', 'industry': 'IT Services', 'location': 'Bangalore', 'description': 'Global leader in technology services and consulting.'},
                {'name': 'Wipro', 'email': 'careers@wipro.com', 'industry': 'IT Services', 'location': 'Bangalore', 'description': 'Leading information technology, consulting, and business process services company.'},
                {'name': 'Siemens', 'email': 'recruitment@siemens.com', 'industry': 'Engineering', 'location': 'Mumbai', 'description': 'Global powerhouse in electronics and electrical engineering.'},
                {'name': 'TCS', 'email': 'careers@tcs.com', 'industry': 'IT Services', 'location': 'Mumbai', 'description': 'IT services, consulting, and business solutions organization.'},
                {'name': 'Google', 'email': 'careers@google.com', 'industry': 'Technology', 'location': 'Bangalore', 'description': 'Multinational technology company specializing in Internet-related services.'}
            ]
            
            for company_data in companies_data:
                password = generate_password_hash('company123')
                user = User(email=company_data['email'], password=password, user_type='company')
                db.session.add(user)
                db.session.flush()
                
                company = Company(
                    user_id=user.id,
                    name=company_data['name'],
                    email=company_data['email'],
                    industry=company_data['industry'],
                    location=company_data['location'],
                    description=company_data['description']
                )
                db.session.add(company)
            
            # Create sample internships
            internships_data = [
                {'company_name': 'Infosys', 'title': 'Software Engineer Intern', 'skills': 'Python, Java, SQL, Data Structures', 'duration': '6 months', 'stipend': '₹25,000/month', 'placement': True},
                {'company_name': 'Wipro', 'title': 'Full Stack Developer Intern', 'skills': 'JavaScript, React, Node.js, MongoDB', 'duration': '6 months', 'stipend': '₹22,000/month', 'placement': True},
                {'company_name': 'Siemens', 'title': 'Embedded Systems Intern', 'skills': 'C, C++, Embedded Systems, Arduino', 'duration': '3 months', 'stipend': '₹20,000/month', 'placement': False},
                {'company_name': 'TCS', 'title': 'Data Analyst Intern', 'skills': 'Python, SQL, Machine Learning, Data Visualization', 'duration': '6 months', 'stipend': '₹20,000/month', 'placement': True},
                {'company_name': 'Google', 'title': 'Software Development Intern', 'skills': 'Python, Algorithms, Data Structures, Machine Learning', 'duration': '3 months', 'stipend': '₹50,000/month', 'placement': True}
            ]
            
            for internship_data in internships_data:
                company = Company.query.filter_by(name=internship_data['company_name']).first()
                if company:
                    internship = Internship(
                        company_id=company.id,
                        title=internship_data['title'],
                        description=f"Exciting internship opportunity at {internship_data['company_name']}. Learn and grow with industry experts.",
                        required_skills=internship_data['skills'],
                        duration=internship_data['duration'],
                        stipend=internship_data['stipend'],
                        location=company.location,
                        placement_opportunity=internship_data['placement'],
                        vacancies=3
                    )
                    db.session.add(internship)
            
            db.session.commit()
            print("Database initialized with sample data!")

if __name__ == '__main__':
    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Initialize database
    init_db()
    
    # Run app
    app.run(debug=True, host='0.0.0.0', port=5000)
