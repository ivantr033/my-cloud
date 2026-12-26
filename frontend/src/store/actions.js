export const AUTH_SET_USER = 'auth/SET_USER';
export const AUTH_CLEAR_USER = 'auth/CLEAR_USER';
export const AUTH_SET_INITIALIZED = 'auth/SET_INITIALIZED';

export const FILES_SET_LIST = 'files/SET_LIST';
export const FILES_ADD_ITEM = 'files/ADD_ITEM';
export const FILES_SET_LOADING = 'files/SET_LOADING';
export const FILES_SET_ERROR = 'files/SET_ERROR';
export const FILES_UPDATE_ITEM = 'files/UPDATE_ITEM';
export const FILES_REMOVE_ITEM = 'files/REMOVE_ITEM';

export const ADMIN_SET_USERS = 'admin/SET_USERS';
export const ADMIN_UPDATE_USER = 'admin/UPDATE_USER';
export const ADMIN_REMOVE_USER = 'admin/REMOVE_USER';
export const ADMIN_SET_LOADING = 'admin/SET_LOADING';
export const ADMIN_SET_ERROR = 'admin/SET_ERROR';

export function setAuthUser(user) {
    return { type: AUTH_SET_USER, payload: user };
}

export function clearAuthUser() {
    return { type: AUTH_CLEAR_USER };
}

export function setAuthInitialized() {
    return { type: AUTH_SET_INITIALIZED };
}

export function setFilesList(payload) {
    return { type: FILES_SET_LIST, payload };
}

export function addFileItem(file) {
    return { type: FILES_ADD_ITEM, payload: file };
}

export function setFilesLoading(loading) {
    return { type: FILES_SET_LOADING, payload: loading };
}

export function setFilesError(error) {
    return { type: FILES_SET_ERROR, payload: error };
}

export function updateFileItem(file) {
    return { type: FILES_UPDATE_ITEM, payload: file };
}

export function removeFileItem(fileId) {
    return { type: FILES_REMOVE_ITEM, payload: fileId };
}

export function setAdminUsers(users) {
    return { type: ADMIN_SET_USERS, payload: users };
}

export function updateAdminUserItem(user) {
    return { type: ADMIN_UPDATE_USER, payload: user };
}

export function removeAdminUserItem(userId) {
    return { type: ADMIN_REMOVE_USER, payload: userId };
}

export function setAdminLoading(loading) {
    return { type: ADMIN_SET_LOADING, payload: loading };
}

export function setAdminError(error) {
    return { type: ADMIN_SET_ERROR, payload: error };
}
