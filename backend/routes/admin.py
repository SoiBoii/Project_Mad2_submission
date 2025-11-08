from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from ..extensions import db, cache
from ..models.models import ParkingLot, ParkingSpot, User, Reservation
from .utils import role_required

admin_bp = Blueprint('admin', __name__)


@admin_bp.get('/users')
@jwt_required()
@role_required('admin')
def list_users():
	users = User.query.all()
	return jsonify([
		{
			"id": u.id,
			"username": u.username,
			"email": u.email,
			"role": u.role,
			"created_at": u.created_at.isoformat() if u.created_at else None
		}
		for u in users
	])


@admin_bp.get('/lots')
@jwt_required()
@role_required('admin')
@cache.cached(timeout=60)
def list_lots():
	lots = ParkingLot.query.all()
	resp = []
	for lot in lots:
		total = lot.number_of_spots
		occupied = ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
		available = total - occupied
		resp.append({
			"id": lot.id,
			"prime_location_name": lot.prime_location_name,
			"price_per_hour": lot.price_per_hour,
			"address": lot.address,
			"pin_code": lot.pin_code,
			"number_of_spots": total,
			"available_spots": available
		})
	return jsonify(resp)


@admin_bp.get('/lots/<int:lot_id>/spots')
@jwt_required()
@role_required('admin')
def lot_spots(lot_id: int):
	lot = ParkingLot.query.get_or_404(lot_id)
	spots = ParkingSpot.query.filter_by(lot_id=lot.id).order_by(ParkingSpot.id).all()
	result = []
	for s in spots:
		current = None
		if s.status == 'O':
			current = Reservation.query.filter_by(
				spot_id=s.id, 
				end_time=None
			).order_by(Reservation.start_time.desc()).first()
		result.append({
			"id": s.id,
			"status": s.status,
			"current_reservation": (
				{
					"id": current.id,
					"user_id": current.user_id,
					"start_time": current.start_time.isoformat(),
				}
				if current else None
			)
		})
	return jsonify({
		"lot": {
			"id": lot.id, 
			"prime_location_name": lot.prime_location_name,
			"address": lot.address,
			"pin_code": lot.pin_code,
			"price_per_hour": lot.price_per_hour,
			"number_of_spots": lot.number_of_spots
		}, 
		"spots": result
	})


@admin_bp.get('/stats')
@jwt_required()
@role_required('admin')
@cache.cached(timeout=60)
def admin_stats():
	total_users = User.query.count()
	total_lots = ParkingLot.query.count()
	total_spots = ParkingSpot.query.count()
	occupied = ParkingSpot.query.filter_by(status='O').count()
	available = total_spots - occupied
	per_lot = []
	for lot in ParkingLot.query.all():
		lot_occupied = ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
		per_lot.append({
			"lot_id": lot.id,
			"name": lot.prime_location_name,
			"occupied": lot_occupied,
			"available": lot.number_of_spots - lot_occupied,
		})
	return jsonify({
		"users": total_users,
		"lots": total_lots,
		"spots": {"total": total_spots, "occupied": occupied, "available": available},
		"per_lot": per_lot,
	})


@admin_bp.post('/lots')
@jwt_required()
@role_required('admin')
def create_lot():
	data = request.get_json() or {}
	name = data.get('prime_location_name', '').strip()
	address = data.get('address', '').strip() if data.get('address') else None
	pin_code = data.get('pin_code', '').strip() if data.get('pin_code') else None
	
	if not name:
		return jsonify({"msg": "location name is required"}), 400
	
	if len(name) < 3:
		return jsonify({"msg": "location name must be at least 3 characters"}), 400
	
	try:
		price = float(data.get('price_per_hour', 20))
		num_spots = int(data.get('number_of_spots', 0))
	except (ValueError, TypeError):
		return jsonify({"msg": "invalid numeric values"}), 400
	
	if num_spots < 1:
		return jsonify({"msg": "at least 1 spot is required"}), 400
	
	if num_spots > 1000:
		return jsonify({"msg": "maximum 1000 spots allowed"}), 400
	
	if price < 0:
		return jsonify({"msg": "price cannot be negative"}), 400
	
	try:
		lot = ParkingLot(
			prime_location_name=name,
			price_per_hour=price,
			address=address,
			pin_code=pin_code,
			number_of_spots=num_spots,
		)
		db.session.add(lot)
		db.session.flush()
		spots = [ParkingSpot(lot_id=lot.id, status='A') for _ in range(num_spots)]
		db.session.add_all(spots)
		db.session.commit()
		cache.clear()
		return jsonify({"id": lot.id, "msg": "lot created successfully"}), 201
	except Exception as e:
		db.session.rollback()
		return jsonify({"msg": "failed to create lot"}), 500


@admin_bp.put('/lots/<int:lot_id>')
@jwt_required()
@role_required('admin')
def update_lot(lot_id: int):
	data = request.get_json() or {}
	lot = ParkingLot.query.get_or_404(lot_id)
	old_num = lot.number_of_spots
	
	if 'prime_location_name' in data:
		name = data.get('prime_location_name', '').strip()
		if not name:
			return jsonify({"msg": "location name cannot be empty"}), 400
		if len(name) < 3:
			return jsonify({"msg": "location name must be at least 3 characters"}), 400
		lot.prime_location_name = name
	
	try:
		if 'price_per_hour' in data:
			price = float(data.get('price_per_hour'))
			if price < 0:
				return jsonify({"msg": "price cannot be negative"}), 400
			lot.price_per_hour = price
		
		new_num = int(data.get('number_of_spots', old_num))
		if new_num < 1:
			return jsonify({"msg": "at least 1 spot is required"}), 400
		if new_num > 1000:
			return jsonify({"msg": "maximum 1000 spots allowed"}), 400
		except (ValueError, TypeError):
		return jsonify({"msg": "invalid numeric values"}), 400
	
	if 'address' in data:
		lot.address = data.get('address', '').strip() if data.get('address') else None
	if 'pin_code' in data:
		lot.pin_code = data.get('pin_code', '').strip() if data.get('pin_code') else None

	try:
		if new_num < old_num:
			surplus = old_num - new_num
			free_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').limit(surplus).all()
			if len(free_spots) < surplus:
				return jsonify({"msg": "cannot reduce spots: occupied spots present"}), 400
			for s in free_spots:
				db.session.delete(s)
		elif new_num > old_num:
			add_count = new_num - old_num
			spots = [ParkingSpot(lot_id=lot.id, status='A') for _ in range(add_count)]
			db.session.add_all(spots)
		
		lot.number_of_spots = new_num
		db.session.commit()
		cache.clear()
		return jsonify({"msg": "updated successfully"}), 200
	except Exception as e:
		db.session.rollback()
		return jsonify({"msg": "failed to update lot"}), 500


@admin_bp.delete('/lots/<int:lot_id>')
@jwt_required()
@role_required('admin')
def delete_lot(lot_id: int):
	lot = ParkingLot.query.get_or_404(lot_id)
	occupied = ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
	if occupied > 0:
		return jsonify({"msg": "cannot delete lot with occupied spots"}), 400
	
	try:
		db.session.delete(lot)
		db.session.commit()
		cache.clear()
		return jsonify({"msg": "deleted successfully"}), 200
	except Exception as e:
		db.session.rollback()
		return jsonify({"msg": "failed to delete lot"}), 500
