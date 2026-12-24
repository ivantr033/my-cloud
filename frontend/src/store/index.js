import { combineReducers, legacy_createStore as createStore } from 'redux';
import { authReducer } from './authReducer';
import { filesReducer } from './filesReducer';

const rootReducer = combineReducers({
    auth: authReducer,
    files: filesReducer,
});

export const store = createStore(rootReducer);
