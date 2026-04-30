from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    role = db.Column(db.String(20), default='user')
    
    real_name = db.Column(db.String(64))
    id_card = db.Column(db.String(18), unique=True)
    phone = db.Column(db.String(20))
    blood_type = db.Column(db.String(5))
    gender = db.Column(db.String(10))
    birth_date = db.Column(db.Date)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    appointments = db.relationship('Appointment', backref='user', lazy='dynamic')
    screenings = db.relationship('HealthScreening', backref='user', lazy='dynamic')
    donations = db.relationship('DonationRecord', backref='user', lazy='dynamic')
    certificates = db.relationship('BloodDonationCertificate', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_operator(self):
        return self.role in ['admin', 'operator']
    
    def __repr__(self):
        return f'<User {self.username}>'

class DonationCenter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20))
    working_hours = db.Column(db.String(100))
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    appointments = db.relationship('Appointment', backref='center', lazy='dynamic')
    donations = db.relationship('DonationRecord', backref='center', lazy='dynamic')
    
    def __repr__(self):
        return f'<DonationCenter {self.name}>'

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    center_id = db.Column(db.Integer, db.ForeignKey('donation_center.id'), nullable=False)
    
    appointment_date = db.Column(db.Date, nullable=False)
    time_slot = db.Column(db.String(20), nullable=False)
    
    status = db.Column(db.String(20), default='pending')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Appointment {self.id} - {self.appointment_date} {self.time_slot}>'

class HealthScreening(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    screening_date = db.Column(db.Date, nullable=False)
    
    blood_pressure = db.Column(db.String(20))
    pulse = db.Column(db.Integer)
    temperature = db.Column(db.Float)
    hemoglobin = db.Column(db.Float)
    weight = db.Column(db.Float)
    
    has_infectious_disease = db.Column(db.Boolean)
    has_chronic_disease = db.Column(db.Boolean)
    recent_surgery = db.Column(db.Boolean)
    recent_vaccination = db.Column(db.Boolean)
    pregnancy = db.Column(db.Boolean)
    
    additional_notes = db.Column(db.Text)
    
    result = db.Column(db.String(20), default='pending')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<HealthScreening {self.id} - {self.screening_date}>'

class DonationRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    center_id = db.Column(db.Integer, db.ForeignKey('donation_center.id'), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'))
    screening_id = db.Column(db.Integer, db.ForeignKey('health_screening.id'))
    
    donation_date = db.Column(db.Date, nullable=False)
    blood_type = db.Column(db.String(5), nullable=False)
    blood_volume = db.Column(db.Integer, default=400)
    
    blood_pressure = db.Column(db.String(20))
    pulse = db.Column(db.Integer)
    hemoglobin = db.Column(db.Float)
    
    donation_type = db.Column(db.String(20), default='whole_blood')
    
    status = db.Column(db.String(20), default='completed')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<DonationRecord {self.id} - {self.donation_date}>'

class BloodDonationCertificate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    donation_record_id = db.Column(db.Integer, db.ForeignKey('donation_record.id'), nullable=False)
    
    certificate_number = db.Column(db.String(50), unique=True, nullable=False)
    issue_date = db.Column(db.Date, nullable=False)
    valid_until = db.Column(db.Date)
    
    blood_type = db.Column(db.String(5))
    blood_volume = db.Column(db.Integer)
    donation_date = db.Column(db.Date)
    
    status = db.Column(db.String(20), default='active')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<BloodDonationCertificate {self.certificate_number}>'

class Reminder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    reminder_type = db.Column(db.String(50), nullable=False)
    reminder_date = db.Column(db.Date, nullable=False)
    message = db.Column(db.Text)
    
    is_sent = db.Column(db.Boolean, default=False)
    sent_at = db.Column(db.DateTime)
    
    is_read = db.Column(db.Boolean, default=False)
    read_at = db.Column(db.DateTime)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Reminder {self.id} - {self.reminder_type}>'
