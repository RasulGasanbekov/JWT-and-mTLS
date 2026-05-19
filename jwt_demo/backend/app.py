from flask import Flask, request, jsonify
from flask_cors import CORS
import jwt
import datetime
from functools import wraps

app = Flask(__name__)
CORS(app)  


SECRET_KEY = "my-super-secret-key-2025"

CLIENT_ID = "edutrack-frontend"
CLIENT_SECRET = "client-secret-123"

def generate_jwt():
    """Генерация JWT для клиента (фронтенда)"""
    payload = {
        'client_id': CLIENT_ID,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=30),
        'iat': datetime.datetime.utcnow(),
        'type': 'service_auth'
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')
    return token

def token_required(f):
    """Декоратор для проверки JWT"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization')
        
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
        
        if not token:
            return jsonify({'error': 'Token is missing', 'success': False}), 401
        
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            request.client_payload = payload
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired', 'success': False}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token', 'success': False}), 401
        
        return f(*args, **kwargs)
    return decorated

@app.route('/api/auth/token', methods=['GET'])
def get_token():
    """Эндпоинт для получения JWT (фронтенд может запросить токен)"""
    # В реальном сценарии тут была бы проверка client_secret
    # Но для демо - просто отдаем токен
    token = generate_jwt()
    return jsonify({
        'success': True,
        'token': token,
        'expires_in': 1800  
    })

@app.route('/api/protected/data', methods=['GET'])
@token_required
def get_protected_data():
    """Защищенный эндпоинт - требует валидный JWT"""
    return jsonify({
        'success': True,
        'message': 'Доступ к защищенным данным разрешен!',
        'data': {
            'student_name': 'Иван Иванов',
            'group': 'РИ-310012',
            'subjects': [
                {'name': 'Математика', 'score': 85, 'max_score': 100},
                {'name': 'Физика', 'score': 78, 'max_score': 100},
                {'name': 'Программирование', 'score': 92, 'max_score': 100}
            ],
            'overall_progress': 85
        },
        'client_info': request.client_payload  # для демонстрации - показываем кто запросил
    })

@app.route('/api/public/info', methods=['GET'])
def public_info():
    """Открытый эндпоинт - без JWT"""
    return jsonify({
        'success': True,
        'message': 'Это публичный эндпоинт, JWT не требуется',
        'available_endpoints': [
            'GET /api/auth/token - получить JWT токен',
            'GET /api/protected/data - защищенные данные (нужен JWT)',
            'GET /api/public/info - этот эндпоинт'
        ]
    })

if __name__ == '__main__':
    print("=" * 50)
    print("JWT Demo Backend запущен")
    print("=" * 50)
    print(f"Секретный ключ: {SECRET_KEY}")
    print(f"Client ID: {CLIENT_ID}")
    print("\nЭндпоинты:")
    print("  GET /api/auth/token     - получить JWT")
    print("  GET /api/protected/data - защищенные данные (нужен JWT)")
    print("  GET /api/public/info    - публичные данные")
    print("\nЗапуск на http://localhost:5000")
    print("=" * 50)
    app.run(host='localhost', port=5000, debug=True)