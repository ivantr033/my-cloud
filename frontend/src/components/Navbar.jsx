import { useDispatch, useSelector } from 'react-redux';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { logoutUser } from '../api/authApi';
import { clearAuthUser } from '../store/actions';

function Navbar() {
    const user = useSelector((state) => state.auth.user);
    const dispatch = useDispatch();
    const navigate = useNavigate();

    async function handleLogout() {
        try {
            await logoutUser();
        } catch {
            // Clear local auth state even if session already expired
        } finally {
            dispatch(clearAuthUser());
            navigate('/login');
        }
    }

    return (
        <header className="navbar">
            <div className="container navbar-inner">
                <Link to="/" className="navbar-brand">
                    My Cloud
                </Link>

                <nav className="navbar-links">
                    <NavLink to="/" end className="nav-link">
                        Главная
                    </NavLink>

                    {user ? (
                        <>
                            <NavLink to="/storage" className="nav-link">
                                Хранилище
                            </NavLink>
                            {user.is_admin && (
                                <NavLink to="/admin" className="nav-link">
                                    Администрирование
                                </NavLink>
                            )}
                            <span className="nav-user">
                                {user.full_name} ({user.username})
                            </span>
                            <button
                                type="button"
                                className="btn btn-secondary"
                                onClick={handleLogout}
                            >
                                Выход
                            </button>
                        </>
                    ) : (
                        <>
                            <NavLink to="/login" className="nav-link">
                                Вход
                            </NavLink>
                            <NavLink to="/register" className="btn btn-primary">
                                Регистрация
                            </NavLink>
                        </>
                    )}
                </nav>
            </div>
        </header>
    );
}

export default Navbar;
