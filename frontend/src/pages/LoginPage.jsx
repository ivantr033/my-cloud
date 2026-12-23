import { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom';
import { loginUser } from '../api/authApi';
import { setAuthUser } from '../store/actions';

function LoginPage() {
    const { user, initialized } = useSelector((state) => state.auth);
    const dispatch = useDispatch();
    const navigate = useNavigate();
    const location = useLocation();

    const successMessage = location.state?.message || '';

    const [formValues, setFormValues] = useState({
        username: '',
        password: '',
    });
    const [fieldErrors, setFieldErrors] = useState({});
    const [serverError, setServerError] = useState('');
    const [submitting, setSubmitting] = useState(false);

    if (initialized && user) {
        return <Navigate to={user.is_admin ? '/admin' : '/storage'} replace />;
    }

    function handleChange(event) {
        const { name, value } = event.target;
        setFormValues((prev) => ({ ...prev, [name]: value }));
        setFieldErrors((prev) => ({ ...prev, [name]: '' }));
        setServerError('');
    }

    async function handleSubmit(event) {
        event.preventDefault();
        setServerError('');

        const errors = {};
        if (!formValues.username.trim()) {
            errors.username = 'Введите логин.';
        }
        if (!formValues.password) {
            errors.password = 'Введите пароль.';
        }

        if (Object.keys(errors).length > 0) {
            setFieldErrors(errors);
            return;
        }

        setSubmitting(true);
        try {
            const data = await loginUser({
                username: formValues.username.trim(),
                password: formValues.password,
            });
            dispatch(setAuthUser(data.user));
            navigate(data.user.is_admin ? '/admin' : '/storage', { replace: true });
        } catch (error) {
            setServerError(error.message || 'Ошибка входа в систему.');
        } finally {
            setSubmitting(false);
        }
    }

    return (
        <section className="form-container">
            <h1>Вход в систему</h1>

            {successMessage && <div className="form-success">{successMessage}</div>}
            {serverError && <div className="form-error">{serverError}</div>}

            <form onSubmit={handleSubmit} noValidate>
                <div className="form-group">
                    <label htmlFor="login-username">Логин</label>
                    <input
                        id="login-username"
                        name="username"
                        type="text"
                        className="form-input"
                        value={formValues.username}
                        onChange={handleChange}
                        autoComplete="username"
                    />
                    {fieldErrors.username && (
                        <div className="field-error">{fieldErrors.username}</div>
                    )}
                </div>

                <div className="form-group">
                    <label htmlFor="login-password">Пароль</label>
                    <input
                        id="login-password"
                        name="password"
                        type="password"
                        className="form-input"
                        value={formValues.password}
                        onChange={handleChange}
                        autoComplete="current-password"
                    />
                    {fieldErrors.password && (
                        <div className="field-error">{fieldErrors.password}</div>
                    )}
                </div>

                <button type="submit" className="btn btn-primary" disabled={submitting}>
                    {submitting ? 'Вход...' : 'Войти'}
                </button>
            </form>

            <p className="form-footer">
                Нет аккаунта? <Link to="/register">Зарегистрироваться</Link>
            </p>
        </section>
    );
}

export default LoginPage;
