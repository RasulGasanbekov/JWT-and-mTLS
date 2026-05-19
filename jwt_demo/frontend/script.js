// Конфигурация API
const API_BASE_URL = 'http://localhost:5000/api';

// Глобальные переменные
let currentToken = null;
let tokenExpiry = null;

// DOM элементы
const getTokenBtn = document.getElementById('getTokenBtn');
const fetchProtectedBtn = document.getElementById('fetchProtectedBtn');
const fetchPublicBtn = document.getElementById('fetchPublicBtn');
const testValidTokenBtn = document.getElementById('testValidTokenBtn');
const testInvalidTokenBtn = document.getElementById('testInvalidTokenBtn');
const testNoTokenBtn = document.getElementById('testNoTokenBtn');
const clearResponsesBtn = document.getElementById('clearResponsesBtn');
const tokenDisplay = document.getElementById('tokenDisplay');
const tokenValue = document.getElementById('tokenValue');
const tokenStatus = document.getElementById('token-status');
const tokenExpirySpan = document.getElementById('token-expiry');
const responseArea = document.getElementById('responseArea');
const copyTokenBtn = document.getElementById('copyTokenBtn');

// Вспомогательные функции
function updateTokenUI() {
    if (currentToken && tokenExpiry && new Date() < tokenExpiry) {
        tokenStatus.textContent = 'Токен активен';
        tokenStatus.className = 'status-badge has-token';
        tokenExpirySpan.textContent = tokenExpiry.toLocaleTimeString();
        fetchProtectedBtn.disabled = false;
    } else {
        tokenStatus.textContent = 'Нет токена / Истек';
        tokenStatus.className = 'status-badge no-token';
        tokenExpirySpan.textContent = '—';
        fetchProtectedBtn.disabled = true;
        currentToken = null;
    }
}

function addResponse(title, data, isError = false) {
    const timestamp = new Date().toLocaleTimeString();
    const entry = document.createElement('div');
    entry.className = `response-entry ${isError ? 'error' : 'success'}`;
    
    entry.innerHTML = `
        <div class="timestamp">[${timestamp}]</div>
        <div class="status ${isError ? 'error' : 'success'}">
            ${isError ? '❌ ОШИБКА' : '✅ УСПЕХ'}${title ? `: ${title}` : ''}
        </div>
        <pre>${JSON.stringify(data, null, 2)}</pre>
    `;
    
    // Убираем placeholder если есть
    const placeholder = responseArea.querySelector('.placeholder');
    if (placeholder) {
        placeholder.remove();
    }
    
    responseArea.insertBefore(entry, responseArea.firstChild);
    
    // Ограничиваем количество записей (оставляем последние 20)
    while (responseArea.children.length > 20) {
        responseArea.removeChild(responseArea.lastChild);
    }
}

function clearResponses() {
    responseArea.innerHTML = '<div class="placeholder">Нажмите на любую кнопку, чтобы увидеть ответ сервера...</div>';
}

async function getToken() {
    try {
        addResponse('Запрос JWT токена...', { status: 'pending' });
        
        const response = await fetch(`${API_BASE_URL}/auth/token`);
        const data = await response.json();
        
        if (data.success) {
            currentToken = data.token;
            tokenExpiry = new Date(Date.now() + data.expires_in * 1000);
            tokenValue.textContent = currentToken;
            tokenDisplay.classList.remove('hidden');
            updateTokenUI();
            addResponse('JWT токен получен', {
                token: currentToken.substring(0, 50) + '...',
                expires_in: data.expires_in,
                full_token: currentToken
            });
        } else {
            addResponse('Ошибка получения токена', data, true);
        }
    } catch (error) {
        addResponse('Ошибка соединения с сервером', { error: error.message }, true);
    }
}

async function fetchProtectedData(customToken = null) {
    const token = customToken || currentToken;
    
    if (!token) {
        addResponse('Нет JWT токена', { error: 'Невозможно выполнить запрос: токен отсутствует' }, true);
        return;
    }
    
    try {
        addResponse('Запрос защищенных данных (с JWT)', { token_preview: token.substring(0, 50) + '...' });
        
        const response = await fetch(`${API_BASE_URL}/protected/data`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            addResponse('Защищенные данные получены', data);
        } else {
            addResponse(`Ошибка ${response.status}`, data, true);
        }
    } catch (error) {
        addResponse('Ошибка соединения с сервером', { error: error.message }, true);
    }
}

async function fetchPublicData() {
    try {
        addResponse('Запрос публичных данных (без JWT)', {});
        
        const response = await fetch(`${API_BASE_URL}/public/info`);
        const data = await response.json();
        
        if (response.ok) {
            addResponse('Публичные данные получены', data);
        } else {
            addResponse(`Ошибка ${response.status}`, data, true);
        }
    } catch (error) {
        addResponse('Ошибка соединения с сервером', { error: error.message }, true);
    }
}

async function testInvalidToken() {
    const fakeToken = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkhhY2tlciIsImlhdCI6MTUxNjIzOTAyMn0.fake_signature';
    addResponse('Тест: Невалидный JWT', { token: fakeToken.substring(0, 50) + '...' });
    await fetchProtectedData(fakeToken);
}

async function testNoToken() {
    addResponse('Тест: Запрос без JWT заголовка', {});
    
    try {
        const response = await fetch(`${API_BASE_URL}/protected/data`);
        const data = await response.json();
        addResponse(`Ошибка ${response.status} (ожидалось)`, data, true);
    } catch (error) {
        addResponse('Ошибка соединения', { error: error.message }, true);
    }
}

// Обработчики событий
getTokenBtn.addEventListener('click', getToken);
fetchProtectedBtn.addEventListener('click', () => fetchProtectedData());
fetchPublicBtn.addEventListener('click', fetchPublicData);
testValidTokenBtn.addEventListener('click', () => fetchProtectedData());
testInvalidTokenBtn.addEventListener('click', testInvalidToken);
testNoTokenBtn.addEventListener('click', testNoToken);
clearResponsesBtn.addEventListener('click', clearResponses);

copyTokenBtn.addEventListener('click', () => {
    if (currentToken) {
        navigator.clipboard.writeText(currentToken);
        const originalText = copyTokenBtn.textContent;
        copyTokenBtn.textContent = '✅ Скопировано!';
        setTimeout(() => {
            copyTokenBtn.textContent = originalText;
        }, 2000);
    }
});

// Инициализация
updateTokenUI();

console.log('JWT Demo Frontend загружен');
console.log('API URL:', API_BASE_URL);