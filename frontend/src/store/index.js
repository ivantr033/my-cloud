import { combineReducers, legacy_createStore as createStore } from 'redux';
import { authReducer } from './authReducer';
import { filesReducer } from './filesReducer';
import { adminReducer } from './adminReducer';

const rootReducer = combineReducers({
    auth: authReducer,
    files: filesReducer,
    admin: adminReducer,
});

export const store = createStore(rootReducer);
