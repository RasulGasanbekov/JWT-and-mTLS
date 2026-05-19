import requests
import urllib3
urllib3.disable_warnings()


# Тест 1: Правильный сертификат 
print("\n1. Правильный сертификат:")
try:
    r = requests.get(
        'https://localhost:5001/api/mtls/data',
        cert=('certs/client-cert.pem', 'certs/client-key.pem'),
        verify=False
    )
    print(f"   ✅ {r.status_code} - {r.json().get('message')}")
except Exception as e:
    print(f"   ❌ {e}")

# Тест 2: Без сертификата 
print("\n2. Без сертификата:")
try:
    r = requests.get('https://localhost:5001/api/mtls/data', verify=False)
    print(f"   ⚠️ {r.status_code} (не должно быть!)")
except Exception as e:
    print(f"   ✅ Ожидаемая ошибка: {type(e).__name__}")

# Тест 3: Неправильный сертификат (фейковый)
print("\n3. Фейковый сертификат (не подписан нашим CA):")

# Создаём временный фейковый сертификат
import tempfile
import subprocess
import os

with tempfile.NamedTemporaryFile(mode='w', suffix='.pem', delete=False) as fake_key, \
     tempfile.NamedTemporaryFile(mode='w', suffix='.pem', delete=False) as fake_cert:
    
    fake_key_path = fake_key.name
    fake_cert_path = fake_cert.name

# Генерируем фейковый сертификат
subprocess.run([
    'openssl', 'req', '-x509', '-newkey', 'rsa:2048',
    '-keyout', fake_key_path, '-out', fake_cert_path,
    '-days', '1', '-nodes', '-subj', '/CN=fake-client',
    '-batch'
], capture_output=True)

try:
    r = requests.get(
        'https://localhost:5001/api/mtls/data',
        cert=(fake_cert_path, fake_key_path),
        verify=False,
        timeout=5
    )
    print(f"   ⚠️ Статус: {r.status_code} (должна быть ошибка!)")
except Exception as e:
    print(f"   ✅ Ожидаемая ошибка: {type(e).__name__}")

# Чистим
os.unlink(fake_key_path)
os.unlink(fake_cert_path)


