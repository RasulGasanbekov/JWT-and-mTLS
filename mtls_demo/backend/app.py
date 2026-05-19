from flask import Flask, jsonify, request
import ssl
import os

app = Flask(__name__)

certs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'certs')
server_cert = os.path.join(certs_dir, 'server-cert.pem')
server_key = os.path.join(certs_dir, 'server-key.pem')
ca_cert = os.path.join(certs_dir, 'ca-cert.pem')

@app.route('/api/mtls/data')
def mtls_data():
    cert = request.environ.get('SSL_CLIENT_CERT')
    if cert:
        return jsonify({
            'success': True,
            'message': '✅ mTLS работает!',
            'data': {
                'student': 'Анна Смирнова',
                'grades': [94, 88, 96]
            }
        })
    else:
        return jsonify({'success': False, 'message': 'Требуется сертификат'}), 401

@app.route('/api/public/info')
def public_info():
    return jsonify({'message': 'Публичный эндпоинт', 'status': 'ok'})

if __name__ == '__main__':
    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    context.load_cert_chain(server_cert, server_key)
    context.load_verify_locations(ca_cert)
    context.verify_mode = ssl.CERT_REQUIRED
    
    app.run(host='0.0.0.0', port=5001, ssl_context=context, debug=True)