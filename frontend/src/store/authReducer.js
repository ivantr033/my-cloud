import { AUTH_CLEAR_USER, AUTH_SET_INITIALIZED, AUTH_SET_USER } from './actions';

const initialState = {
    user: null,
    initialized: false,
};

export function authReducer(state = initialState, action) {
    switch (action.type) {
        case AUTH_SET_USER:
            return {
                ...state,
                user: action.payload,
                initialized: true,
            };
        case AUTH_CLEAR_USER:
            return {
                ...state,
                user: null,
                initialized: true,
            };
        case AUTH_SET_INITIALIZED:
            return {
                ...state,
                initialized: true,
            };
        default:
            return state;
    }
}
