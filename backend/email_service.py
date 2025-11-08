from flask_mail import Message
from flask import current_app, render_template_string
from .extensions import mail, db
from datetime import datetime, timedelta


def send_email(to, subject, text_body, html_body=None):
    try:
        msg = Message(subject, recipients=[to])
        msg.body = text_body
        if html_body:
            msg.html = html_body
        mail.send(msg)
        current_app.logger.info(f"Email sent to {to} with subject: {subject}")
        return True
    except Exception as e:
        current_app.logger.error(f"Failed to send email to {to}: {e}")
        return False


def send_daily_reminders():
    with current_app.app_context():
        from .models.models import User, ParkingLot, ParkingSpot
        
        users = User.query.filter(User.role == 'user').all()
        sent_count = 0
        
        for user in users:
            try:
                available_lots = ParkingLot.query.all()
                lots_with_spots = []
                
                for lot in available_lots:
                    occupied = ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
                    available = lot.number_of_spots - occupied
                    if available > 0:
                        lots_with_spots.append(lot)
                
                if lots_with_spots:
                    lot_names = ", ".join([lot.prime_location_name for lot in lots_with_spots])
                    
                    subject = "Don't Forget to Book Your Parking Spot!"
                    text_body = f"""Hi {user.username},

There are available parking spots in: {lot_names}. Book now!

Best regards,
Parking App Team"""
                    
                    html_body = f"""<html>
<body>
<h2>Hi {user.username}!</h2>
<p>There are available parking spots in: <strong>{lot_names}</strong>. Book now!</p>
<p>Best regards,<br>Parking App Team</p>
</body>
</html>"""
                    
                    if send_email(user.email, subject, text_body, html_body):
                        sent_count += 1
            except Exception as e:
                current_app.logger.error(f"Failed to send reminder to {user.email}: {e}")
        
        current_app.logger.info(f"Sent daily reminders to {sent_count} users.")
        return f"reminders_sent:{sent_count}"


def send_monthly_report(user_id):
    with current_app.app_context():
        from .models.models import User, Reservation, ParkingLot, ParkingSpot
        
        user = User.query.get(user_id)
        if not user:
            return False
        
        since = datetime.utcnow() - timedelta(days=30)
        reservations = Reservation.query.filter(
            Reservation.user_id == user_id,
            Reservation.start_time >= since
        ).all()
        
        total_spent = sum(r.parking_cost for r in reservations if r.parking_cost)
        bookings_count = len(reservations)
        
        most_used_lot_query = db.session.query(
            ParkingLot.prime_location_name,
            db.func.count(Reservation.id).label('booking_count')
        ).join(ParkingSpot, ParkingSpot.lot_id == ParkingLot.id)\
        .join(Reservation, Reservation.spot_id == ParkingSpot.id)\
        .filter(Reservation.user_id == user_id, Reservation.start_time >= since)\
        .group_by(ParkingLot.prime_location_name)\
        .order_by(db.func.count(Reservation.id).desc())\
        .first()
        
        most_used_lot = most_used_lot_query.prime_location_name if most_used_lot_query else "N/A"
        
        subject = "Your Monthly Parking Activity Report"
        text_body = f"""Hi {user.username},

Here's your monthly parking activity report:

Bookings: {bookings_count}
Spent: ₹{total_spent:.2f}
Most Used Lot: {most_used_lot}

Best regards,
Parking App Team"""
        
        html_body = f"""<html>
<body>
<h2>Hi {user.username}!</h2>
<h3>Your Monthly Parking Activity Report</h3>
<table border="1" cellpadding="10">
<tr><th>Bookings</th><td>{bookings_count}</td></tr>
<tr><th>Total Spent</th><td>₹{total_spent:.2f}</td></tr>
<tr><th>Most Used Lot</th><td>{most_used_lot}</td></tr>
</table>
<p>Best regards,<br>Parking App Team</p>
</body>
</html>"""
        
        return send_email(user.email, subject, text_body, html_body)

