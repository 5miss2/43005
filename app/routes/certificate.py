from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import BloodDonationCertificate, DonationRecord
from datetime import datetime, timedelta
import random
import string

certificate = Blueprint('certificate', __name__)

def generate_certificate_number():
    date_str = datetime.now().strftime('%Y%m%d')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f'BD-{date_str}-{random_str}'

@certificate.route('/')
@login_required
def list():
    if current_user.is_operator():
        certificates = BloodDonationCertificate.query.order_by(
            BloodDonationCertificate.issue_date.desc()
        ).all()
    else:
        certificates = BloodDonationCertificate.query.filter_by(
            user_id=current_user.id
        ).order_by(BloodDonationCertificate.issue_date.desc()).all()
    
    return render_template('certificate/list.html', certificates=certificates)

@certificate.route('/my')
@login_required
def my_certificates():
    certificates = BloodDonationCertificate.query.filter_by(
        user_id=current_user.id
    ).order_by(BloodDonationCertificate.issue_date.desc()).all()
    
    return render_template('certificate/my.html', certificates=certificates)

@certificate.route('/<int:id>')
@login_required
def detail(id):
    cert = BloodDonationCertificate.query.get_or_404(id)
    
    if not current_user.is_operator() and cert.user_id != current_user.id:
        flash('您没有权限查看此献血证。', 'danger')
        return redirect(url_for('certificate.my_certificates'))
    
    return render_template('certificate/detail.html', certificate=cert)

@certificate.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        donation_record_id = request.form.get('donation_record_id')
        
        if not donation_record_id:
            flash('请选择献血记录。', 'danger')
            return redirect(url_for('certificate.create'))
        
        existing = BloodDonationCertificate.query.filter_by(
            donation_record_id=donation_record_id
        ).first()
        
        if existing:
            flash('该献血记录已发放献血证。', 'danger')
            return redirect(url_for('certificate.create'))
        
        donation_record = DonationRecord.query.get(donation_record_id)
        if not donation_record:
            flash('献血记录不存在。', 'danger')
            return redirect(url_for('certificate.create'))
        
        certificate_number = generate_certificate_number()
        while BloodDonationCertificate.query.filter_by(certificate_number=certificate_number).first():
            certificate_number = generate_certificate_number()
        
        issue_date = datetime.now().date()
        valid_until = issue_date + timedelta(days=365 * 5)
        
        cert = BloodDonationCertificate(
            user_id=donation_record.user_id,
            donation_record_id=donation_record_id,
            certificate_number=certificate_number,
            issue_date=issue_date,
            valid_until=valid_until,
            blood_type=donation_record.blood_type,
            blood_volume=donation_record.blood_volume,
            donation_date=donation_record.donation_date
        )
        
        db.session.add(cert)
        db.session.commit()
        
        flash('献血证发放成功！', 'success')
        return redirect(url_for('certificate.detail', id=cert.id))
    
    donations_without_cert = DonationRecord.query.outerjoin(
        BloodDonationCertificate
    ).filter(
        BloodDonationCertificate.id == None
    ).order_by(DonationRecord.donation_date.desc()).all()
    
    return render_template('certificate/form.html', 
                         certificate=None,
                         donations=donations_without_cert)

@certificate.route('/<int:id>/print')
@login_required
def print_certificate(id):
    cert = BloodDonationCertificate.query.get_or_404(id)
    
    if not current_user.is_operator() and cert.user_id != current_user.id:
        flash('您没有权限打印此献血证。', 'danger')
        return redirect(url_for('certificate.my_certificates'))
    
    return render_template('certificate/print.html', certificate=cert)
