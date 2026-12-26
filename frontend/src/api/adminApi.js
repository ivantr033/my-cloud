import { apiRequest } from './client';

export function fetchAdminUsers() {
    return apiRequest('/api/admin/users/');
}

export function updateAdminUser(userId, payload) {
    return apiRequest(`/api/admin/users/${userId}/`, {
        method: 'PATCH',
        body: JSON.stringify(payload),
    });
}

export function deleteAdminUser(userId) {
    return apiRequest(`/api/admin/users/${userId}/`, {
        method: 'DELETE',
    });
}
