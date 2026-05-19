#!/bin/bash

echo "=========================================="
echo "Генерация сертификатов для mTLS"
echo "=========================================="

cd "$(dirname "$0")"

# Удаляем старые файлы
rm -f *.pem *.p12 *.srl *.csr

echo ""
echo "1. Создаём Корневой сертификат (CA)..."

# Приватный ключ CA
openssl genrsa -out ca-key.pem 2048

# Корневой сертификат (самоподписанный)
openssl req -x509 -new -nodes -key ca-key.pem -sha256 -days 365 -out ca-cert.pem \
    -subj "//CN=MTLS Demo Root CA"

echo "   ✅ CA создан"

echo ""
echo "2. Создаём сертификат для СЕРВЕРА..."

# Приватный ключ сервера
openssl genrsa -out server-key.pem 2048

# Запрос на сертификат (CSR)
openssl req -new -key server-key.pem -out server.csr \
    -subj "//CN=localhost"

# Подписываем сертификат сервера нашим CA
openssl x509 -req -in server.csr -CA ca-cert.pem -CAkey ca-key.pem -CAcreateserial \
    -out server-cert.pem -days 365 -sha256

echo "   ✅ Серверный сертификат создан"

echo ""
echo "3. Создаём сертификат для КЛИЕНТА..."

# Приватный ключ клиента
openssl genrsa -out client-key.pem 2048

# Запрос на сертификат
openssl req -new -key client-key.pem -out client.csr \
    -subj "//CN=edutrack-client"

# Подписываем сертификат клиента нашим CA
openssl x509 -req -in client.csr -CA ca-cert.pem -CAkey ca-key.pem -CAcreateserial \
    -out client-cert.pem -days 365 -sha256

echo "   ✅ Клиентский сертификат создан"

echo ""
echo "4. Создаём PKCS#12 для браузера (опционально)..."

openssl pkcs12 -export -out client.p12 -inkey client-key.pem -in client-cert.pem \
    -certfile ca-cert.pem -password pass:changeit 2>/dev/null

echo "   ✅ client.p12 (пароль: changeit)"

echo ""
echo "5. Очищаем временные файлы..."

rm -f server.csr client.csr *.srl

# Защищаем приватные ключи 
chmod 600 ca-key.pem server-key.pem client-key.pem 2>/dev/null

echo ""
echo "=========================================="
echo "✅ Готово! Созданные файлы:"
echo "=========================================="
ls -la *.pem *.p12 2>/dev/null
echo ""
echo "ВАЖНО: ca-key.pem — секретный ключ"