import { useState } from 'react';
import { useSelector } from 'react-redux';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import { registerUser } from '../api/authApi';
import { validateRegistrationForm } from '../utils/validation';

function RegisterPage() {
    const { user, initialized } = useSelector((state) => state.auth);
    const navigate = useNavigate();

    const [formValues, setFormValues] = useState({
        username: '',
        full_name: '',
        email: '',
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

        const clientErrors = validateRegistrationForm(formValues);
        if (Object.keys(clientErrors).length > 0) {
            setFieldErrors(clientErrors);
            return;
        }

        setSubmitting(true);
        try {
            await registerUser({
                username: formValues.username,
                full_name: formValues.full_name.trim(),
                email: formValues.email.trim(),
                password: formValues.password,
            });
            navigate('/login', {
                state: { message: 'Регистрация прошла успешно. Теперь выполните вход.' },
            });
        } catch (error) {
            if (error.data && typeof error.data === 'object') {
                const nextErrors = {};
                for (const [key, messages] of Object.entries(error.data)) {
                    if (key === 'detail') {
                        setServerError(String(messages));
                    } else if (Array.isArray(messages) && messages.length > 0) {
                        nextErrors[key] = messages[0];
                    } else if (typeof messages === 'string') {
                        nextErrors[key] = messages;
                    }
                }
                setFieldErrors(nextErrors);
            } else {
                setServerError(error.message || 'Не удалось выполнить регистрацию.');
            }
        } finally {
            setSubmitting(false);
        }
    }

    return (
        <section className="form-container">
            <h1>Регистрация</h1>

            {serverError && <div className="form-error">{serverError}</div>}

            <form onSubmit={handleSubmit} noValidate>
                <div className="form-group">
                    <label htmlFor="register-username">Логин</label>
                    <input
                        id="register-username"
                        name="username"
                        type="text"
                        className="form-input"
                        value={formValues.username}
                        onChange={handleChange}
                        autoComplete="username"
                    />
                    <div className="field-hint">
                        Латинские буквы и цифры, первый символ — буква, от 4 до 20 символов.
                    </div>
                    {fieldErrors.username && (
                        <div className="field-error">{fieldErrors.username}</div>
                    )}
                </div>

                <div className="form-group">
                    <label htmlFor="register-full-name">Полное имя</label>
                    <input
                        id="register-full-name"
                        name="full_name"
                        type="text"
                        className="form-input"
                        value={formValues.full_name}
                        onChange={handleChange}
                        autoComplete="name"
                    />
                    {fieldErrors.full_name && (
                        <div className="field-error">{fieldErrors.full_name}</div>
                    )}
                </div>

                <div className="form-group">
                    <label htmlFor="register-email">Email</label>
                    <input
                        id="register-email"
                        name="email"
                        type="email"
                        className="form-input"
                        value={formValues.email}
                        onChange={handleChange}
                        autoComplete="email"
                    />
                    {fieldErrors.email && (
                        <div className="field-error">{fieldErrors.email}</div>
                    )}
                </div>

                <div className="form-group">
                    <label htmlFor="register-password">Пароль</label>
                    <input
                        id="register-password"
                        name="password"
                        type="password"
                        className="form-input"
                        value={formValues.password}
                        onChange={handleChange}
                        autoComplete="new-password"
                    />
                    <div className="field-hint">
                        Минимум 6 символов: заглавная буква, цифра и специальный символ.
                    </div>
                    {fieldErrors.password && (
                        <div className="field-error">{fieldErrors.password}</div>
                    )}
                </div>

                <button type="submit" className="btn btn-primary" disabled={submitting}>
                    {submitting ? 'Регистрация...' : 'Зарегистрироваться'}
                </button>
            </form>

            <p className="form-footer">
                Уже есть аккаунт? <Link to="/login">Войти</Link>
            </p>
        </section>
    );
}

export default RegisterPage;
