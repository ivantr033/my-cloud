import { useSelector } from 'react-redux';
import { Link } from 'react-router-dom';

function HomePage() {
    const user = useSelector((state) => state.auth.user);

    return (
        <section className="hero-card">
            <h1>Облачное хранилище My Cloud</h1>
            <p className="hero-subtitle">
                Веб-приложение для безопасного хранения, организации и передачи файлов.
            </p>

            <ul className="feature-list">
                <li>Загрузка файлов в персональное хранилище с описанием и комментариями</li>
                <li>Просмотр, скачивание, переименование и удаление файлов</li>
                <li>Формирование специальных публичных ссылок для обмена с другими пользователями</li>
                <li>Панель администратора для управления пользователями и их хранилищами</li>
            </ul>

            <div className="hero-actions">
                {user ? (
                    <>
                        <Link to="/storage" className="btn btn-primary">
                            Перейти в хранилище
                        </Link>
                        {user.is_admin && (
                            <Link to="/admin" className="btn btn-secondary">
                                Панель администратора
                            </Link>
                        )}
                    </>
                ) : (
                    <>
                        <Link to="/login" className="btn btn-primary">
                            Вход
                        </Link>
                        <Link to="/register" className="btn btn-secondary">
                            Регистрация
                        </Link>
                    </>
                )}
            </div>
        </section>
    );
}

export default HomePage;
