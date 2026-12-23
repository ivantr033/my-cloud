import { useEffect } from 'react';
import { useDispatch } from 'react-redux';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { fetchCsrfToken, fetchCurrentUser } from './api/authApi';
import Navbar from './components/Navbar';
import ProtectedRoute from './components/ProtectedRoute';
import HomePage from './pages/HomePage';
import { clearAuthUser, setAuthUser } from './store/actions';

function App() {
    const dispatch = useDispatch();

    useEffect(() => {
        async function initAuth() {
            try {
                await fetchCsrfToken();
                const data = await fetchCurrentUser();
                dispatch(setAuthUser(data.user));
            } catch {
                dispatch(clearAuthUser());
            }
        }

        initAuth();
    }, [dispatch]);

    return (
        <BrowserRouter>
            <Navbar />
            <main className="container page-content">
                <Routes>
                    <Route path="/" element={<HomePage />} />
                    <Route path="/login" element={<div>Вход</div>} />
                    <Route path="/register" element={<div>Регистрация</div>} />
                    <Route
                        path="/storage"
                        element={
                            <ProtectedRoute>
                                <div>Файловое хранилище</div>
                            </ProtectedRoute>
                        }
                    />
                    <Route
                        path="/admin"
                        element={
                            <ProtectedRoute requireAdmin>
                                <div>Панель администратора</div>
                            </ProtectedRoute>
                        }
                    />
                    <Route path="*" element={<Navigate to="/" replace />} />
                </Routes>
            </main>
        </BrowserRouter>
    );
}

export default App;
