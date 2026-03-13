import os
import smtplib
from email.mime.text import MIMEText
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from flask import (Flask, render_template, redirect, url_for,
                   request, flash, jsonify, session)
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from config import Config
from models import db, login_manager, User, Experience, Project, Contact, ReferenceContact

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

# ─────────────────────────────────────────────
#  App factory
# ─────────────────────────────────────────────
def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'admin_login'
    login_manager.login_message = 'Please log in to access the admin panel.'
    login_manager.login_message_category = 'warning'

    with app.app_context():
        db.create_all()
        # Temporary auto-migration for job_role column
        try:
            from sqlalchemy import text
            db.session.execute(text("ALTER TABLE reference_contacts ADD COLUMN IF NOT EXISTS job_role VARCHAR(200);"))
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print(f"Auto-migration failed: {e}")
        seed_admin(app)

    return app


def seed_admin(app):
    """Create default admin user if not exists."""
    with app.app_context():
        if not User.query.filter_by(username=app.config['ADMIN_USERNAME']).first():
            admin = User(username=app.config['ADMIN_USERNAME'])
            admin.set_password(app.config['ADMIN_PASSWORD'])
            db.session.add(admin)
            db.session.commit()


def send_email_notification(name, email, message):
    """Send contact form email via SMTP."""
    try:
        mail_user = Config.MAIL_USERNAME
        mail_pass = Config.MAIL_PASSWORD
        if not mail_pass:
            return False
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'New Portfolio Contact from {name}'
        msg['From'] = mail_user
        msg['To'] = Config.ADMIN_EMAIL
        body = f"""
        <html><body>
        <h2>New Contact Form Submission</h2>
        <p><strong>Name:</strong> {name}</p>
        <p><strong>Email:</strong> {email}</p>
        <p><strong>Message:</strong></p>
        <p>{message}</p>
        </body></html>
        """
        msg.attach(MIMEText(body, 'html'))
        server = smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT)
        server.starttls()
        server.login(mail_user, mail_pass)
        server.sendmail(mail_user, Config.ADMIN_EMAIL, msg.as_string())
        server.quit()
        return True
    except Exception:
        return False


app = create_app()


# ─────────────────────────────────────────────
#  Public Routes
# ─────────────────────────────────────────────

@app.route('/')
def home():
    return render_template('home.html')


@app.route('/about')
def about():
    skills = [
        'Python', 'Django', 'Flask Framework', 'Tailwind CSS',
        'NodeJS', 'Angular Framework', 'HTML', 'JavaScript', 'AutoCAD'
    ]
    return render_template('about.html', skills=skills)


@app.route('/experience')
def experience():
    experiences = Experience.query.all()
    return render_template('experience.html', experiences=experiences)


@app.route('/projects')
def projects():
    all_projects = Project.query.all()
    return render_template('projects.html', projects=all_projects)


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name    = request.form.get('name', '').strip()
        email   = request.form.get('email', '').strip()
        message = request.form.get('message', '').strip()
        if not (name and email and message):
            flash('All fields are required.', 'error')
            return redirect(url_for('contact'))
        new_contact = Contact(name=name, email=email, message=message)
        db.session.add(new_contact)
        db.session.commit()
        send_email_notification(name, email, message)
        flash('Message sent successfully! I will get back to you soon.', 'success')
        return redirect(url_for('contact'))
    return render_template('contact.html')


@app.route('/api/references')
def api_references():
    refs = ReferenceContact.query.all()
    return jsonify([
        {'id': r.id, 'name': r.name, 'email': r.email, 'phone': r.phone, 'job_role': r.job_role}
        for r in refs
    ])


# ─────────────────────────────────────────────
#  Admin Authentication
# ─────────────────────────────────────────────

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if current_user.is_authenticated:
        return redirect(url_for('admin_dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user, remember=True)
            flash('Welcome back, Admin!', 'success')
            return redirect(url_for('admin_dashboard'))
        flash('Invalid credentials.', 'error')
    return render_template('admin/login.html')


@app.route('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('admin_login'))


# ─────────────────────────────────────────────
#  Admin Dashboard
# ─────────────────────────────────────────────

@app.route('/admin')
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    exp_count  = Experience.query.count()
    proj_count = Project.query.count()
    msg_count  = Contact.query.count()
    ref_count  = ReferenceContact.query.count()
    recent_msgs = Contact.query.order_by(Contact.created_at.desc()).limit(5).all()
    return render_template(
        'admin/dashboard.html',
        exp_count=exp_count,
        proj_count=proj_count,
        msg_count=msg_count,
        ref_count=ref_count,
        recent_msgs=recent_msgs
    )


# ─────────────────────────────────────────────
#  Admin – Experience CRUD
# ─────────────────────────────────────────────

@app.route('/admin/experience')
@login_required
def admin_experience():
    experiences = Experience.query.all()
    return render_template('admin/experience.html', experiences=experiences)


@app.route('/admin/experience/add', methods=['GET', 'POST'])
@login_required
def admin_experience_add():
    if request.method == 'POST':
        exp = Experience(
            title       = request.form.get('title', '').strip(),
            company     = request.form.get('company', '').strip(),
            duration    = request.form.get('duration', '').strip(),
            description = request.form.get('description', '').strip()
        )
        db.session.add(exp)
        db.session.commit()
        flash('Experience added successfully!', 'success')
        return redirect(url_for('admin_experience'))
    return render_template('admin/experience_form.html', exp=None, action='Add')


@app.route('/admin/experience/edit/<int:exp_id>', methods=['GET', 'POST'])
@login_required
def admin_experience_edit(exp_id):
    exp = Experience.query.get_or_404(exp_id)
    if request.method == 'POST':
        exp.title       = request.form.get('title', '').strip()
        exp.company     = request.form.get('company', '').strip()
        exp.duration    = request.form.get('duration', '').strip()
        exp.description = request.form.get('description', '').strip()
        db.session.commit()
        flash('Experience updated successfully!', 'success')
        return redirect(url_for('admin_experience'))
    return render_template('admin/experience_form.html', exp=exp, action='Edit')


@app.route('/admin/experience/delete/<int:exp_id>', methods=['POST'])
@login_required
def admin_experience_delete(exp_id):
    exp = Experience.query.get_or_404(exp_id)
    db.session.delete(exp)
    db.session.commit()
    flash('Experience deleted.', 'info')
    return redirect(url_for('admin_experience'))


# ─────────────────────────────────────────────
#  Admin – Projects CRUD
# ─────────────────────────────────────────────

@app.route('/admin/projects')
@login_required
def admin_projects():
    all_projects = Project.query.all()
    return render_template('admin/projects.html', projects=all_projects)


@app.route('/admin/projects/add', methods=['GET', 'POST'])
@login_required
def admin_projects_add():
    if request.method == 'POST':
        image_url = request.form.get('image', '').strip()
        
        # Handle file upload
        file = request.files.get('image_file')
        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Create a unique filename to avoid collisions
            name_parts = filename.rsplit('.', 1)
            filename = f"{name_parts[0]}_{int(datetime.utcnow().timestamp())}.{name_parts[1]}"
            
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            # Relative path for the DB
            image_url = f"uploads/projects/{filename}"

        proj = Project(
            title       = request.form.get('title', '').strip(),
            description = request.form.get('description', '').strip(),
            github_link = request.form.get('github_link', '').strip(),
            live_link   = request.form.get('live_link', '').strip(),
            image       = image_url
        )
        db.session.add(proj)
        db.session.commit()
        flash('Project added successfully!', 'success')
        return redirect(url_for('admin_projects'))
    return render_template('admin/project_form.html', proj=None, action='Add')


@app.route('/admin/projects/edit/<int:proj_id>', methods=['GET', 'POST'])
@login_required
def admin_projects_edit(proj_id):
    proj = Project.query.get_or_404(proj_id)
    if request.method == 'POST':
        image_url = request.form.get('image', '').strip()
        
        # Handle file upload
        file = request.files.get('image_file')
        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            name_parts = filename.rsplit('.', 1)
            filename = f"{name_parts[0]}_{int(datetime.utcnow().timestamp())}.{name_parts[1]}"
            
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            image_url = f"uploads/projects/{filename}"

        proj.title       = request.form.get('title', '').strip()
        proj.description = request.form.get('description', '').strip()
        proj.github_link = request.form.get('github_link', '').strip()
        proj.live_link   = request.form.get('live_link', '').strip()
        proj.image       = image_url
        db.session.commit()
        flash('Project updated successfully!', 'success')
        return redirect(url_for('admin_projects'))
    return render_template('admin/project_form.html', proj=proj, action='Edit')


@app.route('/admin/projects/delete/<int:proj_id>', methods=['POST'])
@login_required
def admin_projects_delete(proj_id):
    proj = Project.query.get_or_404(proj_id)
    db.session.delete(proj)
    db.session.commit()
    flash('Project deleted.', 'info')
    return redirect(url_for('admin_projects'))


# ─────────────────────────────────────────────
#  Admin – Reference Contacts CRUD
# ─────────────────────────────────────────────

@app.route('/admin/references')
@login_required
def admin_references():
    refs = ReferenceContact.query.all()
    return render_template('admin/references.html', refs=refs)


@app.route('/admin/references/add', methods=['GET', 'POST'])
@login_required
def admin_references_add():
    if request.method == 'POST':
        ref = ReferenceContact(
            name  = request.form.get('name', '').strip(),
            email = request.form.get('email', '').strip(),
            phone = request.form.get('phone', '').strip(),
            job_role = request.form.get('job_role', '').strip()
        )
        db.session.add(ref)
        db.session.commit()
        flash('Reference contact added!', 'success')
        return redirect(url_for('admin_references'))
    return render_template('admin/reference_form.html', ref=None, action='Add')


@app.route('/admin/references/edit/<int:ref_id>', methods=['GET', 'POST'])
@login_required
def admin_references_edit(ref_id):
    ref = ReferenceContact.query.get_or_404(ref_id)
    if request.method == 'POST':
        ref.name  = request.form.get('name', '').strip()
        ref.email = request.form.get('email', '').strip()
        ref.phone = request.form.get('phone', '').strip()
        ref.job_role = request.form.get('job_role', '').strip()
        db.session.commit()
        flash('Reference contact updated!', 'success')
        return redirect(url_for('admin_references'))
    return render_template('admin/reference_form.html', ref=ref, action='Edit')


@app.route('/admin/references/delete/<int:ref_id>', methods=['POST'])
@login_required
def admin_references_delete(ref_id):
    ref = ReferenceContact.query.get_or_404(ref_id)
    db.session.delete(ref)
    db.session.commit()
    flash('Reference contact deleted.', 'info')
    return redirect(url_for('admin_references'))


# ─────────────────────────────────────────────
#  Admin – Contact Messages
# ─────────────────────────────────────────────

@app.route('/admin/messages')
@login_required
def admin_messages():
    messages = Contact.query.order_by(Contact.created_at.desc()).all()
    return render_template('admin/messages.html', messages=messages)


@app.route('/admin/messages/delete/<int:msg_id>', methods=['POST'])
@login_required
def admin_messages_delete(msg_id):
    msg = Contact.query.get_or_404(msg_id)
    db.session.delete(msg)
    db.session.commit()
    flash('Message deleted.', 'info')
    return redirect(url_for('admin_messages'))


# ─────────────────────────────────────────────
#  Error Handlers
# ─────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500


# ─────────────────────────────────────────────
#  Run
# ─────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
