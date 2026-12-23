export const AUTH_SET_USER = 'auth/SET_USER';
export const AUTH_CLEAR_USER = 'auth/CLEAR_USER';
export const AUTH_SET_INITIALIZED = 'auth/SET_INITIALIZED';

export function setAuthUser(user) {
    return { type: AUTH_SET_USER, payload: user };
}

export function clearAuthUser() {
    return { type: AUTH_CLEAR_USER };
}

export function setAuthInitialized() {
    return { type: AUTH_SET_INITIALIZED };
}
