from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from ..models import User

bp = Blueprint('auth', __name__)


@bp.post('/login')
def login():
    d = request.get_json() or {}
    u = User.query.filter_by(email=(d.get('email') or '').lower()).first()
    if not u or not u.is_active or not u.check_password(d.get('password', '')):
        return jsonify(error='Invalid credentials'), 401
    return jsonify(access_token=create_access_token(str(u.id),
                                                    additional_claims={
                                                        'role': u.role,
                                                        'email': u.email
                                                    }))
