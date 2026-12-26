import { useEffect } from 'react';
import { useDispatch } from 'react-redux';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { fetchCsrfToken, fetchCurrentUser } from './api/authApi';
import Navbar from './components/Navbar';
import ProtectedRoute from './components/ProtectedRoute';
import HomePage from './pages/HomePage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import { clearAuthUser, setAuthUser } from './store/actions';
import StoragePage from './pages/StoragePage';
import AdminPage from './pages/AdminPage';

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
                    <Route path="/login" element={<LoginPage />} />
                    <Route path="/register" element={<RegisterPage />} />
                    <Route
                        path="/storage"
                        element={
                            <ProtectedRoute>
                                <StoragePage />
                            </ProtectedRoute>
                        }
                    />
                    <Route
                        path="/admin"
                        element={
                            <ProtectedRoute requireAdmin>
                                <AdminPage />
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
