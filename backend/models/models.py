from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import db


class User(db.Model):
	id = db.Column(db.Integer, primary_key=True)
	username = db.Column(db.String(80), unique=True, nullable=False)
	email = db.Column(db.String(120), unique=True, nullable=False)
	password_hash = db.Column(db.String(255), nullable=False)
	role = db.Column(db.String(20), default='user', nullable=False)
	created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

	reservations = db.relationship('Reservation', backref='user', lazy=True)

	def set_password(self, password: str) -> None:
		self.password_hash = generate_password_hash(password)

	def check_password(self, password: str) -> bool:
		return check_password_hash(self.password_hash, password)


class ParkingLot(db.Model):
	id = db.Column(db.Integer, primary_key=True)
	prime_location_name = db.Column(db.String(120), nullable=False)
	price_per_hour = db.Column(db.Float, nullable=False, default=20.0)
	address = db.Column(db.String(255), nullable=True)
	pin_code = db.Column(db.String(20), nullable=True)
	number_of_spots = db.Column(db.Integer, nullable=False, default=0)
	created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

	spots = db.relationship('ParkingSpot', backref='lot', cascade='all, delete-orphan', lazy=True)


class ParkingSpot(db.Model):
	id = db.Column(db.Integer, primary_key=True)
	lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
	status = db.Column(db.String(1), nullable=False, default='A')

	reservations = db.relationship('Reservation', backref='spot', lazy=True)


class Reservation(db.Model):
	id = db.Column(db.Integer, primary_key=True)
	spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)
	user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
	start_time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
	end_time = db.Column(db.DateTime, nullable=True)
	parking_cost = db.Column(db.Float, nullable=True)
	remarks = db.Column(db.String(255), nullable=True)


def seed_admin_if_missing() -> None:
	from flask import current_app
	admin_username = current_app.config['ADMIN_DEFAULT_USERNAME']
	admin_email = current_app.config['ADMIN_DEFAULT_EMAIL']
	admin_password = current_app.config['ADMIN_DEFAULT_PASSWORD']

	existing = User.query.filter_by(role='admin').first()
	if existing:
		return

	admin = User(username=admin_username, email=admin_email, role='admin')
	admin.set_password(admin_password)
	db.session.add(admin)
	db.session.commit()
