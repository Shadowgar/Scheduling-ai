"""Preference management endpoints for scheduling intelligence."""
from __future__ import annotations

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, current_user

from services.preferences.profile_service import OfficerProfileService


preferences_bp = Blueprint('preferences', __name__, url_prefix='/api/preferences')
profile_service = OfficerProfileService()


@preferences_bp.route('', methods=['POST'])
@jwt_required()
def upsert_preferences():
    payload = request.get_json(silent=True) or {}
    officer_id = payload.get('officer_id', current_user.id if current_user else None)
    preferences = payload.get('preferences', {})

    # Stub implementation; in production this will persist to the database.
    preview_profiles = profile_service.list_profiles()
    updated = {
        'officer_id': officer_id,
        'received_preferences': preferences,
        'preview_profile_count': len(preview_profiles),
    }
    return jsonify({'message': 'Preference stub received', 'result': updated}), 200


@preferences_bp.route('', methods=['GET'])
@jwt_required()
def list_preferences():
    profiles = profile_service.list_profiles()
    return jsonify({
        'count': len(profiles),
        'profiles': [
            {
                'id': profile.id,
                'name': profile.name,
                'preferred_shifts': list(profile.preference.preferred_shifts),
                'days_off': list(profile.preference.days_off),
            }
            for profile in profiles
        ],
    }), 200
