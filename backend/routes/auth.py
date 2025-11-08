from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from ..extensions import db
from ..models.models import User
import re

auth_bp = Blueprint('auth', __name__)


def validate_email(email):
	pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
	return re.match(pattern, email) is not None


@auth_bp.post('/register')
def register():
	data = request.get_json() or {}
	username = data.get('username', '').strip()
	email = data.get('email', '').strip().lower()
	password = data.get('password', '')
	
	if not username or not email or not password:
		return jsonify({"msg": "username, email, password required"}), 400
	
	if len(username) < 3:
		return jsonify({"msg": "username must be at least 3 characters"}), 400
	
	if len(password) < 6:
		return jsonify({"msg": "password must be at least 6 characters"}), 400
	
	if not validate_email(email):
		return jsonify({"msg": "invalid email format"}), 400
	
	if User.query.filter((User.username == username) | (User.email == email)).first():
		return jsonify({"msg": "user already exists"}), 409
	
	try:
		user = User(username=username, email=email)
		user.set_password(password)
		db.session.add(user)
		db.session.commit()
		return jsonify({"msg": "registered"}), 201
	except Exception as e:
		db.session.rollback()
		return jsonify({"msg": "registration failed"}), 500


@auth_bp.post('/login')
def login():
	data = request.get_json() or {}
	username = data.get('username', '').strip()
	password = data.get('password', '')
	if not username or not password:
		return jsonify({"msg": "username, password required"}), 400
	user = User.query.filter_by(username=username).first()
	if not user or not user.check_password(password):
		return jsonify({"msg": "invalid credentials"}), 401
	claims = {"role": user.role}
	access = create_access_token(identity=str(user.id), additional_claims=claims)
	refresh = create_refresh_token(identity=str(user.id), additional_claims=claims)
	return jsonify({"access_token": access, "refresh_token": refresh, "role": user.role}), 200


@auth_bp.post('/refresh')
@jwt_required(refresh=True)
def refresh():
	uid = get_jwt_identity()
	user = User.query.get(int(uid))
	if not user:
		return jsonify({"msg": "user not found"}), 404
	claims = {"role": user.role}
	access = create_access_token(identity=str(user.id), additional_claims=claims)
	return jsonify({"access_token": access}), 200


@auth_bp.get('/me')
@jwt_required()
def me():
	uid = get_jwt_identity()
	user = User.query.get(int(uid))
	if not user:
		return jsonify({"msg": "user not found"}), 404
	return jsonify({"id": user.id, "username": user.username, "email": user.email, "role": user.role})
