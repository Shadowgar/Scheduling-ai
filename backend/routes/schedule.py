from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, current_user
from models import db, ScheduleSnapshot, Shift, Employee
import pickle
from datetime import datetime

from services.workflow.pipeline import SchedulingWorkflow


workflow = SchedulingWorkflow()

schedule_bp = Blueprint('schedule', __name__, url_prefix='/api/schedule')

@schedule_bp.route('/snapshot', methods=['POST'])
@jwt_required()
def save_snapshot():
    try:
        # Serialize all shifts
        shifts = Shift.query.all()
        data = pickle.dumps([{
            'id': s.id,
            'employee_id': s.employee_id,
            'start_time': s.start_time,
            'end_time': s.end_time,
            'notes': s.notes
        } for s in shifts])

        snap = ScheduleSnapshot(
            created_by=current_user.id,
            description=request.json.get('description', 'Snapshot'),
            data=data
        )
        db.session.add(snap)
        db.session.commit()
        return jsonify({'message': 'Snapshot saved', 'id': snap.id}), 201
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error saving snapshot: {e}", exc_info=True)
        return jsonify({'error': 'Failed to save snapshot'}), 500

@schedule_bp.route('/snapshot/<int:snap_id>/restore', methods=['POST'])
@jwt_required()
def restore_snapshot(snap_id):
    try:
        snap = ScheduleSnapshot.query.get_or_404(snap_id)
        data = pickle.loads(snap.data)

        # Delete all current shifts
        Shift.query.delete()

        # Restore shifts
        for s in data:
            shift = Shift(
                id=s['id'],
                employee_id=s['employee_id'],
                start_time=s['start_time'],
                end_time=s['end_time'],
                notes=s['notes']
            )
            db.session.add(shift)

        db.session.commit()
        return jsonify({'message': 'Schedule restored'}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error restoring snapshot: {e}", exc_info=True)
        return jsonify({'error': 'Failed to restore snapshot'}), 500

@schedule_bp.route('/snapshots', methods=['GET'])
@jwt_required()
def list_snapshots():
    try:
        snaps = ScheduleSnapshot.query.order_by(ScheduleSnapshot.created_at.desc()).all()
        return jsonify([{
            'id': s.id,
            'created_at': s.created_at.isoformat(),
            'description': s.description
        } for s in snaps]), 200
    except Exception as e:
        current_app.logger.error(f"Error listing snapshots: {e}", exc_info=True)
        return jsonify({'error': 'Failed to list snapshots'}), 500
@schedule_bp.route('/generate', methods=['POST'])
@jwt_required()
def generate_schedule():
    payload = request.get_json(silent=True) or {}
    schedule_window = payload.get(
        'window',
        {
            'start': payload.get('start_date', datetime.utcnow().date().isoformat()),
            'end': payload.get('end_date', datetime.utcnow().date().isoformat()),
        }
    )
    historic_files = payload.get('historic_files', ['historic_stub.xlsx'])
    policy_terms = payload.get('policy_terms', ['rest period', 'overtime'])
    request_id = payload.get('request_id', f"generate-{datetime.utcnow().isoformat()}")

    response = workflow.generate_schedule(
        request_id=request_id,
        schedule_window=schedule_window,
        historic_files=historic_files,
        policy_terms=policy_terms,
    )

    return jsonify({
        'request_id': request_id,
        'reasoning': response.plan.narrative,
        'schedule': response.to_dict(),
    }), 200


@schedule_bp.route('/calloff', methods=['POST'])
@jwt_required()
def handle_calloff():
    payload = request.get_json(silent=True) or {}
    officer_name = payload.get('officer_name', 'Unknown Officer')
    date_str = payload.get('date', datetime.utcnow().date().isoformat())
    request_id = payload.get('request_id', f"calloff-{datetime.utcnow().isoformat()}")

    response = workflow.record_call_off(
        request_id=request_id,
        officer_name=officer_name,
        date_str=date_str,
    )

    return jsonify({
        'request_id': request_id,
        'officer': officer_name,
        'schedule': response.to_dict(),
    }), 200


@schedule_bp.route('/<path:range_spec>', methods=['GET'])
@jwt_required()
def get_schedule_range(range_spec):
    start, _, end = range_spec.partition(':')
    schedule_window = {'start': start or datetime.utcnow().date().isoformat(), 'end': end or start or datetime.utcnow().date().isoformat()}
    request_id = f"fetch-{datetime.utcnow().isoformat()}"
    response = workflow.generate_schedule(
        request_id=request_id,
        schedule_window=schedule_window,
        historic_files=['range_stub.xlsx'],
        policy_terms=['range retrieval'],
    )
    return jsonify({
        'request_id': request_id,
        'window': schedule_window,
        'schedule': response.to_dict(),
    }), 200
