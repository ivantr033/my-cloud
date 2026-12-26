import { apiRequest } from './client';

export function fetchFiles() {
    return apiRequest('/api/files/');
}

export function uploadFile({ file, comment }) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('comment', comment || '');

    return apiRequest('/api/files/', {
        method: 'POST',
        body: formData,
    });
}

export function updateFile(fileId, payload) {
    return apiRequest(`/api/files/${fileId}/`, {
        method: 'PATCH',
        body: JSON.stringify(payload),
    });
}

export function deleteFile(fileId) {
    return apiRequest(`/api/files/${fileId}/`, {
        method: 'DELETE',
    });
}

export function getFileDownloadUrl(fileId, { inline = false } = {}) {
    return `/api/files/${fileId}/download/${inline ? '?inline=1' : ''}`;
}

export function regenerateShareLink(fileId) {
    return apiRequest(`/api/files/${fileId}/share-link/`, {
        method: 'POST',
    });
}
