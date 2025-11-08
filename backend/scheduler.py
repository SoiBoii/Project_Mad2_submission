from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from flask import current_app
import atexit


scheduler = None


def send_monthly_reports_job():
    with current_app.app_context():
        from .email_service import send_monthly_report
        from .models.models import User
        
        users = User.query.filter(User.role == 'user').all()
        sent_count = 0
        for user in users:
            try:
                if send_monthly_report(user.id):
                    sent_count += 1
            except Exception as e:
                current_app.logger.error(f"Failed to send monthly report to {user.email}: {e}")
        
        current_app.logger.info(f"Sent monthly reports to {sent_count} users")
        return sent_count


def init_scheduler(app):
    global scheduler
    
    if scheduler is not None:
        return
    
    with app.app_context():
        from .email_service import send_daily_reminders
        
        scheduler = BackgroundScheduler()
        scheduler.start()
        
        scheduler.add_job(
            func=send_daily_reminders,
            trigger=CronTrigger(hour=18, minute=0),
            id='daily_reminders',
            name='Send daily parking reminders',
            replace_existing=True
        )
        
        scheduler.add_job(
            func=send_monthly_reports_job,
            trigger=CronTrigger(day=1, hour=9, minute=0),
            id='monthly_reports',
            name='Send monthly activity reports',
            replace_existing=True
        )
        
        app.logger.info("Scheduler started with daily reminders (6 PM) and monthly reports (1st of month, 9 AM)")
        
        atexit.register(lambda: scheduler.shutdown() if scheduler else None)

