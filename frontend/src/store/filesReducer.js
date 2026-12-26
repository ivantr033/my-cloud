import {
    AUTH_CLEAR_USER,
    FILES_ADD_ITEM,
    FILES_SET_ERROR,
    FILES_SET_LIST,
    FILES_SET_LOADING,
    FILES_UPDATE_ITEM,
    FILES_REMOVE_ITEM,
} from './actions';

const initialState = {
    items: [],
    owner: null,
    loading: false,
    error: '',
};

export function filesReducer(state = initialState, action) {
    switch (action.type) {
        case FILES_SET_LOADING:
            return { ...state, loading: action.payload, error: '' };
        case FILES_SET_LIST:
            return { ...state, items: action.payload.files || [], owner: action.payload.owner || null, loading: false, error: '' };
        case FILES_ADD_ITEM:
            return { ...state, items: [action.payload, ...state.items] };
        case FILES_UPDATE_ITEM:
            return { ...state, items: state.items.map(item => item.id === action.payload.id ? action.payload : item) };
        case FILES_REMOVE_ITEM:
            return { ...state, items: state.items.filter(item => item.id !== action.payload) };
        case FILES_SET_ERROR:
            return { ...state, items: [], owner: null, loading: false, error: action.payload };
        case AUTH_CLEAR_USER:
            return initialState;
        default:
            return state;
    }
}
