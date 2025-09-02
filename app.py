# app.py

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Replace with a secure key

# Configuration for MySQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/studentdbms'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Configure connection pool
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_size': 10,         # Adjust based on your needs
    'max_overflow': 20,      # Adjust based on your needs
    'pool_timeout': 30,      # Timeout in seconds
    'pool_recycle': 1800,    # Recycle connections after this many seconds
}

db = SQLAlchemy(app)

# Models
class Student(db.Model):
    __tablename__ = 'student'
    student_id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)
    place = db.Column(db.String(100))
    enrollments = db.relationship('Enrollment', backref='student', cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Student {self.student_name}>'

class Club(db.Model):
    __tablename__ = 'club'
    club_id = db.Column(db.Integer, primary_key=True)
    club_name = db.Column(db.String(100), nullable=False)
    enrollments = db.relationship('Enrollment', backref='club', cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Club {self.club_name}>'

class Enrollment(db.Model):
    __tablename__ = 'enrollment'
    enrollment_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.student_id'), nullable=False)
    club_id = db.Column(db.Integer, db.ForeignKey('club.club_id'), nullable=False)

    # Unique constraint to prevent duplicate enrollments for the same student and club
    __table_args__ = (db.UniqueConstraint('student_id', 'club_id', name='unique_student_club'),)

    def __repr__(self):
        return f'<Enrollment {self.enrollment_id}>'

# Routes

@app.route('/')
def index():
    return render_template('index.html')

# ----------------- Student Routes -----------------

@app.route('/students')
def list_students():
    try:
        students = Student.query.all()
        return render_template('list_students.html', students=students)
    except SQLAlchemyError as e:
        db.session.rollback()
        flash('Error fetching students.', 'error')
        print(f"Error in list_students: {e}")
        return redirect(url_for('index'))

@app.route('/student/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        try:
            name = request.form['name']
            age = request.form['age']
            place = request.form['place']
            new_student = Student(student_name=name, age=age, place=place)
            db.session.add(new_student)
            db.session.commit()
            flash('Student added successfully!', 'success')
            return redirect(url_for('list_students'))
        except SQLAlchemyError as e:
            db.session.rollback()
            flash('Error adding student.', 'error')
            print(f"Error in add_student: {e}")
            return redirect(url_for('add_student'))
    return render_template('add_student.html')

@app.route('/student/edit/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    if request.method == 'POST':
        try:
            student.student_name = request.form['name']
            student.age = request.form['age']
            student.place = request.form['place']
            db.session.commit()
            flash('Student updated successfully!', 'success')
            return redirect(url_for('list_students'))
        except SQLAlchemyError as e:
            db.session.rollback()
            flash('Error updating student.', 'error')
            print(f"Error in edit_student: {e}")
            return redirect(url_for('edit_student', student_id=student_id))
    return render_template('edit_student.html', student=student)

@app.route('/student/delete/<int:student_id>', methods=['POST'])
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    try:
        db.session.delete(student)
        db.session.commit()
        flash('Student deleted successfully!', 'success')
    except SQLAlchemyError as e:
        db.session.rollback()
        flash('Error deleting student.', 'error')
        print(f"Error in delete_student: {e}")
    return redirect(url_for('list_students'))

# ----------------- Club Routes -----------------

@app.route('/clubs')
def list_clubs():
    try:
        clubs = Club.query.all()
        return render_template('list_clubs.html', clubs=clubs)
    except SQLAlchemyError as e:
        db.session.rollback()
        flash('Error fetching clubs.', 'error')
        print(f"Error in list_clubs: {e}")
        return redirect(url_for('index'))

@app.route('/club/add', methods=['GET', 'POST'])
def add_club():
    if request.method == 'POST':
        try:
            name = request.form['name']
            new_club = Club(club_name=name)
            db.session.add(new_club)
            db.session.commit()
            flash('Club added successfully!', 'success')
            return redirect(url_for('list_clubs'))
        except SQLAlchemyError as e:
            db.session.rollback()
            flash('Error adding club.', 'error')
            print(f"Error in add_club: {e}")
            return redirect(url_for('add_club'))
    return render_template('add_club.html')

@app.route('/club/edit/<int:club_id>', methods=['GET', 'POST'])
def edit_club(club_id):
    club = Club.query.get_or_404(club_id)
    if request.method == 'POST':
        try:
            club.club_name = request.form['name']
            db.session.commit()
            flash('Club updated successfully!', 'success')
            return redirect(url_for('list_clubs'))
        except SQLAlchemyError as e:
            db.session.rollback()
            flash('Error updating club.', 'error')
            print(f"Error in edit_club: {e}")
            return redirect(url_for('edit_club', club_id=club_id))
    return render_template('edit_club.html', club=club)

@app.route('/club/delete/<int:club_id>', methods=['POST'])
def delete_club(club_id):
    club = Club.query.get_or_404(club_id)
    try:
        db.session.delete(club)
        db.session.commit()
        flash('Club deleted successfully!', 'success')
    except SQLAlchemyError as e:
        db.session.rollback()
        flash('Error deleting club.', 'error')
        print(f"Error in delete_club: {e}")
    return redirect(url_for('list_clubs'))

# ----------------- Enrollment Routes -----------------

@app.route('/enrollments')
def list_enrollments():
    try:
        enrollments = Enrollment.query.all()
        return render_template('list_enrollments.html', enrollments=enrollments)
    except SQLAlchemyError as e:
        db.session.rollback()
        flash('Error fetching enrollments.', 'error')
        print(f"Error in list_enrollments: {e}")
        return redirect(url_for('index'))

@app.route('/enrollment/add', methods=['GET', 'POST'])
def add_enrollment():
    try:
        students = Student.query.all()
        clubs = Club.query.all()
        if request.method == 'POST':
            student_id = request.form['student_id']
            club_id = request.form['club_id']
            # Check if enrollment already exists
            existing_enrollment = Enrollment.query.filter_by(student_id=student_id, club_id=club_id).first()
            if existing_enrollment:
                flash('This student is already enrolled in this club.', 'error')
                return redirect(url_for('add_enrollment'))
            new_enrollment = Enrollment(student_id=student_id, club_id=club_id)
            db.session.add(new_enrollment)
            db.session.commit()
            flash('Enrollment added successfully!', 'success')
            return redirect(url_for('list_enrollments'))
        return render_template('add_enrollment.html', students=students, clubs=clubs)
    except SQLAlchemyError as e:
        db.session.rollback()
        flash('Error adding enrollment.', 'error')
        print(f"Error in add_enrollment: {e}")
        return redirect(url_for('add_enrollment'))

@app.route('/enrollment/edit/<int:enrollment_id>', methods=['GET', 'POST'])
def edit_enrollment(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    try:
        students = Student.query.all()
        clubs = Club.query.all()
        if request.method == 'POST':
            enrollment.student_id = request.form['student_id']
            enrollment.club_id = request.form['club_id']
            db.session.commit()
            flash('Enrollment updated successfully!', 'success')
            return redirect(url_for('list_enrollments'))
        return render_template('edit_enrollment.html', enrollment=enrollment, students=students, clubs=clubs)
    except SQLAlchemyError as e:
        db.session.rollback()
        flash('Error updating enrollment.', 'error')
        print(f"Error in edit_enrollment: {e}")
        return redirect(url_for('edit_enrollment', enrollment_id=enrollment_id))

@app.route('/enrollment/delete/<int:enrollment_id>', methods=['POST'])
def delete_enrollment(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    try:
        db.session.delete(enrollment)
        db.session.commit()
        flash('Enrollment deleted successfully!', 'success')
    except SQLAlchemyError as e:
        db.session.rollback()
        flash('Error deleting enrollment.', 'error')
        print(f"Error in delete_enrollment: {e}")
    return redirect(url_for('list_enrollments'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
