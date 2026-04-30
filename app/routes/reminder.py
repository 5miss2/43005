from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Reminder, DonationRecord, User
from datetime import datetime, timedelta
from config import Config

reminder = Blueprint('reminder', __name__)

def check_and_create_reminders():
    today = datetime.now().date()
    
    users = User.query.all()
    
    for user in users:
        last_donation = DonationRecord.query.filter_by(
            user_id=user.id
        ).order_by(DonationRecord.donation_date.desc()).first()
        
        if last_donation:
            next_eligible_date = last_donation.donation_date + timedelta(
                days=Config.DONATION_INTERVAL_DAYS
            )
            
            reminder_dates = [
                next_eligible_date - timedelta(days=7),
                next_eligible_date - timedelta(days=3),
                next_eligible_date
            ]
            
            for reminder_date in reminder_dates:
                if reminder_date >= today:
                    existing = Reminder.query.filter_by(
                        user_id=user.id,
                        reminder_type='donation_interval',
                        reminder_date=reminder_date
                    ).first()
                    
                    if not existing:
                        days_until = (reminder_date - today).days
                        if days_until == 0:
                            message = f'您今天可以再次献血了！距离上次献血已满{Config.DONATION_INTERVAL_DAYS}天。'
                        else:
                            message = f'您距离上次献血已满{Config.DONATION_INTERVAL_DAYS - days_until}天，还有{days_until}天可以再次献血。'
                        
                        reminder_obj = Reminder(
                            user_id=user.id,
                            reminder_type='donation_interval',
                            reminder_date=reminder_date,
                            message=message
                        )
                        db.session.add(reminder_obj)
    
    db.session.commit()

@reminder.route('/')
@login_required
def list():
    check_and_create_reminders()
    
    if current_user.is_operator():
        reminders = Reminder.query.order_by(
            Reminder.reminder_date.desc()
        ).all()
    else:
        reminders = Reminder.query.filter_by(
            user_id=current_user.id
        ).order_by(Reminder.reminder_date.desc()).all()
    
    return render_template('reminder/list.html', reminders=reminders)

@reminder.route('/my')
@login_required
def my_reminders():
    check_and_create_reminders()
    
    reminders = Reminder.query.filter_by(
        user_id=current_user.id
    ).order_by(Reminder.is_read, Reminder.reminder_date.desc()).all()
    
    return render_template('reminder/my.html', reminders=reminders)

@reminder.route('/<int:id>')
@login_required
def detail(id):
    reminder_obj = Reminder.query.get_or_404(id)
    
    if not current_user.is_operator() and reminder_obj.user_id != current_user.id:
        flash('您没有权限查看此提醒。', 'danger')
        return redirect(url_for('reminder.my_reminders'))
    
    return render_template('reminder/detail.html', reminder=reminder_obj)

@reminder.route('/<int:id>/read', methods=['POST'])
@login_required
def mark_as_read(id):
    reminder_obj = Reminder.query.get_or_404(id)
    
    if reminder_obj.user_id != current_user.id and not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('reminder.my_reminders'))
    
    reminder_obj.is_read = True
    reminder_obj.read_at = datetime.utcnow()
    db.session.commit()
    
    flash('提醒已标记为已读。', 'info')
    return redirect(url_for('reminder.my_reminders'))

@reminder.route('/unread_count')
@login_required
def unread_count():
    count = Reminder.query.filter_by(
        user_id=current_user.id,
        is_read=False
    ).count()
    
    return jsonify({'count': count})

@reminder.route('/check')
@login_required
def check_reminders():
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('main.index'))
    
    check_and_create_reminders()
    flash('提醒检查完成。', 'success')
    return redirect(url_for('reminder.list'))
