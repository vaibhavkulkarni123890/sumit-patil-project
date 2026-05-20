from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models.user import User
from app import db
import redis, os, json

auth_bp = Blueprint('auth', __name__)

redis_client = redis.from_url(
    os.environ.get('REDIS_URL', 'redis://localhost:6379/0'),
    decode_responses=True
)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    required = ['email', 'username', 'password']
    for field in required:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already taken'}), 409

    user = User(
        email=data['email'],
        username=data['username'],
        full_name=data.get('full_name', ''),
        is_vendor=data.get('is_vendor', False)
    )
    user.set_password(data['password'])

    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=user.id)
    return jsonify({'token': token, 'user': user.to_dict()}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    user = User.query.filter_by(email=data.get('email', '')).first()
    if not user or not user.check_password(data.get('password', '')):
        return jsonify({'error': 'Invalid email or password'}), 401

    if not user.is_active:
        return jsonify({'error': 'Account is deactivated'}), 403

    token = create_access_token(identity=user.id)

    # Cache user profile in Redis (30 min TTL)
    redis_client.setex(f'user:{user.id}', 1800, json.dumps(user.to_dict()))

    return jsonify({'token': token, 'user': user.to_dict()}), 200


@auth_bp.route('/verify', methods=['GET'])
@jwt_required()
def verify_token():
    user_id = get_jwt_identity()

    # Try Redis cache first
    cached = redis_client.get(f'user:{user_id}')
    if cached:
        return jsonify({'valid': True, 'user': json.loads(cached)}), 200

    user = User.query.get(user_id)
    if not user:
        return jsonify({'valid': False}), 404

    return jsonify({'valid': True, 'user': user.to_dict()}), 200


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    user_id = get_jwt_identity()
    redis_client.delete(f'user:{user_id}')
    return jsonify({'message': 'Logged out successfully'}), 200
