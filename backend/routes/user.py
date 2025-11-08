from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..extensions import db, cache
from ..models.models import ParkingLot, ParkingSpot, Reservation
import os
import uuid

user_bp = Blueprint('user', __name__)


@user_bp.get('/lots')
@jwt_required()
@cache.cached(timeout=30)
def list_lots_available():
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
			"available_spots": available,
			"number_of_spots": total
		})
	return jsonify(resp)


@user_bp.get('/stats')
@jwt_required()
def user_stats():
	uid = int(get_jwt_identity())
	since = datetime.utcnow() - timedelta(days=30)
	res_last_30 = Reservation.query.filter(Reservation.user_id == uid, Reservation.start_time >= since).count()
	most_used_lot = db.session.query(ParkingLot.prime_location_name, db.func.count(Reservation.id)) \
		.join(ParkingSpot, ParkingSpot.lot_id == ParkingLot.id) \
		.join(Reservation, Reservation.spot_id == ParkingSpot.id) \
		.filter(Reservation.user_id == uid) \
		.group_by(ParkingLot.prime_location_name) \
		.order_by(db.func.count(Reservation.id).desc()) \
		.first()
	spent_last_30 = db.session.query(db.func.coalesce(db.func.sum(Reservation.parking_cost), 0.0)) \
		.filter(Reservation.user_id == uid, Reservation.start_time >= since).scalar() or 0.0
	return jsonify({
		"bookings_last_30_days": res_last_30,
		"most_used_lot": most_used_lot[0] if most_used_lot else None,
		"amount_spent_last_30_days": spent_last_30,
	})


@user_bp.post('/book')
@jwt_required()
def book_spot():
	data = request.get_json() or {}
	try:
		lot_id = int(data.get('lot_id', 0))
	except (ValueError, TypeError):
		return jsonify({"msg": "invalid lot_id"}), 400
	
	if not lot_id:
		return jsonify({"msg": "lot_id required"}), 400
	
	lot = ParkingLot.query.get_or_404(lot_id)
	spot = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').first()
	if not spot:
		return jsonify({"msg": "no spots available"}), 409
	
	try:
		uid = int(get_jwt_identity())
		spot.status = 'O'
		res = Reservation(spot_id=spot.id, user_id=uid, start_time=datetime.utcnow())
		db.session.add(res)
		db.session.commit()
		cache.clear()
		return jsonify({"reservation_id": res.id, "spot_id": spot.id}), 201
	except Exception as e:
		db.session.rollback()
		return jsonify({"msg": "booking failed"}), 500


@user_bp.post('/release')
@jwt_required()
def release_spot():
	data = request.get_json() or {}
	try:
		reservation_id = int(data.get('reservation_id', 0))
	except (ValueError, TypeError):
		return jsonify({"msg": "invalid reservation_id"}), 400
	
	if not reservation_id:
		return jsonify({"msg": "reservation_id required"}), 400
	
	res = Reservation.query.get_or_404(reservation_id)
	uid = int(get_jwt_identity())
	
	if res.user_id != uid:
		return jsonify({"msg": "not allowed"}), 403
	
	if res.end_time is not None:
		return jsonify({"msg": "already released"}), 400
	
	try:
		res.end_time = datetime.utcnow()
		lot = ParkingLot.query.join(ParkingSpot, ParkingSpot.lot_id == ParkingLot.id).filter(ParkingSpot.id == res.spot_id).first()
		seconds = (res.end_time - res.start_time).total_seconds()
		hours = max(1, int((seconds + 3599) // 3600))
		res.parking_cost = hours * (lot.price_per_hour if lot else 0)
		spot = ParkingSpot.query.get(res.spot_id)
		if spot:
			spot.status = 'A'
		db.session.commit()
		cache.clear()
		return jsonify({"msg": "released", "cost": res.parking_cost}), 200
	except Exception as e:
		db.session.rollback()
		return jsonify({"msg": "release failed"}), 500


@user_bp.get('/reservations')
@jwt_required()
def my_reservations():
	uid = int(get_jwt_identity())
	reservations = Reservation.query.filter_by(user_id=uid).order_by(Reservation.start_time.desc()).all()
	return jsonify([
		{
			"id": r.id,
			"spot_id": r.spot_id,
			"start_time": r.start_time.isoformat(),
			"end_time": r.end_time.isoformat() if r.end_time else None,
			"parking_cost": r.parking_cost,
		}
		for r in reservations
	])


@user_bp.post('/export')
@jwt_required()
def trigger_export():
	uid = int(get_jwt_identity())
	
	try:
		reservations = Reservation.query.filter_by(user_id=uid).order_by(Reservation.start_time.asc()).all()
		rows = ["id,spot_id,lot_name,start_time,end_time,parking_cost"]
		
		for r in reservations:
			lot = ParkingLot.query.join(ParkingSpot, ParkingSpot.lot_id == ParkingLot.id).filter(ParkingSpot.id == r.spot_id).first()
			lot_name = (lot.prime_location_name if lot else '').replace('"', '""')
			rows.append(
				f"{r.id},{r.spot_id},\"{lot_name}\",{r.start_time.isoformat()},{r.end_time.isoformat() if r.end_time else ''},{r.parking_cost or 0}"
			)
		
		instance_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance')
		exports_dir = os.path.join(instance_dir, 'exports')
		os.makedirs(exports_dir, exist_ok=True)
		
		task_id = str(uuid.uuid4())
		file_path = os.path.join(exports_dir, f"reservations_{task_id}.csv")
		
		with open(file_path, 'w', encoding='utf-8') as f:
			f.write("\n".join(rows))
		
		try:
			from ..email_service import send_email
			from ..models.models import User
			user = User.query.get(uid)
			if user:
				subject = "Your Parking Reservation Export is Ready"
				text_body = f"Hi {user.username},\n\nYour parking reservation export is ready for download.\n\nBest regards,\nParking App Team"
				send_email(user.email, subject, text_body)
		except Exception as e:
			pass
		
		return jsonify({"task_id": task_id, "ready": True}), 200
	except Exception as e:
		return jsonify({"msg": "export failed", "error": str(e)}), 500


@user_bp.get('/export/<task_id>')
@jwt_required()
def download_export(task_id: str):
	if not task_id or not isinstance(task_id, str):
		return jsonify({"msg": "task_id required"}), 400
	
	task_id = task_id.strip()
	if not all(c.isalnum() or c in '-_' for c in task_id):
		return jsonify({"msg": "invalid task_id format"}), 400
	
	if not task_id:
		return jsonify({"msg": "task_id cannot be empty"}), 400
	
	instance_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance')
	exports_dir = os.path.join(instance_dir, 'exports')
	file_path = os.path.join(exports_dir, f"reservations_{task_id}.csv")
	
	exports_dir_abs = os.path.abspath(exports_dir)
	file_path_abs = os.path.abspath(file_path)
	if not file_path_abs.startswith(exports_dir_abs):
		return jsonify({"msg": "invalid path"}), 400
	
	if not os.path.exists(file_path_abs):
		return jsonify({"msg": "not ready"}), 404
	
	return send_file(file_path_abs, as_attachment=True, download_name=f"reservations_{task_id}.csv", mimetype='text/csv')
