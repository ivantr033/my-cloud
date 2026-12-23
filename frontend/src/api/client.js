function getCookie(name) {
    const cookies = document.cookie ? document.cookie.split('; ') : [];
    for (const cookie of cookies) {
        const separatorIndex = cookie.indexOf('=');
        const key = cookie.slice(0, separatorIndex);
        if (key === name) {
            return decodeURIComponent(cookie.slice(separatorIndex + 1));
        }
    }
    return null;
}

export async function apiRequest(url, options = {}) {
    const method = (options.method || 'GET').toUpperCase();
    const headers = { ...(options.headers || {}) };
    const isFormData = options.body instanceof FormData;

    if (!isFormData && options.body && !headers['Content-Type']) {
        headers['Content-Type'] = 'application/json';
    }

    if (!['GET', 'HEAD', 'OPTIONS', 'TRACE'].includes(method)) {
        const csrfToken = getCookie('csrftoken');
        if (csrfToken) {
            headers['X-CSRFToken'] = csrfToken;
        }
    }

    const response = await fetch(url, {
        ...options,
        method,
        headers,
        credentials: 'same-origin',
    });

    const contentType = response.headers.get('content-type') || '';
    const isJson = contentType.includes('application/json');
    const data = isJson ? await response.json() : null;

    if (!response.ok) {
        const error = new Error(data?.detail || 'Ошибка при выполнении запроса к серверу.');
        error.status = response.status;
        error.data = data;
        throw error;
    }

    return data;
}
