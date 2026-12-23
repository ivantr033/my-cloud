import { apiRequest } from './client';

export function fetchCsrfToken() {
    return apiRequest('/api/auth/csrf/');
}

export function fetchCurrentUser() {
    return apiRequest('/api/auth/me/');
}

export function registerUser(payload) {
    return apiRequest('/api/auth/register/', {
        method: 'POST',
        body: JSON.stringify(payload),
    });
}

export function loginUser(payload) {
    return apiRequest('/api/auth/login/', {
        method: 'POST',
        body: JSON.stringify(payload),
    });
}

export function logoutUser() {
    return apiRequest('/api/auth/logout/', {
        method: 'POST',
    });
}
