import {
    ADMIN_REMOVE_USER,
    ADMIN_SET_ERROR,
    ADMIN_SET_LOADING,
    ADMIN_SET_USERS,
    ADMIN_UPDATE_USER,
    AUTH_CLEAR_USER,
} from './actions';

const initialState = {
    users: [],
    loading: false,
    error: '',
};

export function adminReducer(state = initialState, action) {
    switch (action.type) {
        case ADMIN_SET_LOADING:
            return { ...state, loading: action.payload, error: '' };
        case ADMIN_SET_USERS:
            return { ...state, users: action.payload, loading: false, error: '' };
        case ADMIN_UPDATE_USER:
            return {
                ...state,
                users: state.users.map((u) =>
                    u.id === action.payload.id ? action.payload : u
                ),
            };
        case ADMIN_REMOVE_USER:
            return {
                ...state,
                users: state.users.filter((u) => u.id !== action.payload),
            };
        case ADMIN_SET_ERROR:
            return { ...state, loading: false, error: action.payload };
        case AUTH_CLEAR_USER:
            return initialState;
        default:
            return state;
    }
}
