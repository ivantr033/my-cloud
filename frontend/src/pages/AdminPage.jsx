import { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { Link } from 'react-router-dom';
import { deleteAdminUser, fetchAdminUsers, updateAdminUser } from '../api/adminApi';
import {
    removeAdminUserItem,
    setAdminError,
    setAdminLoading,
    setAdminUsers,
    updateAdminUserItem,
} from '../store/actions';
import { formatFileSize } from '../utils/formatters';

function AdminPage() {
    const dispatch = useDispatch();
    const currentUser = useSelector((state) => state.auth.user);
    const { users, loading, error } = useSelector((state) => state.admin);

    const [actionError, setActionError] = useState('');
    const [actionSuccess, setActionSuccess] = useState('');

    useEffect(() => {
        async function loadUsers() {
            dispatch(setAdminLoading(true));
            try {
                const data = await fetchAdminUsers();
                dispatch(setAdminUsers(data.users));
            } catch (err) {
                dispatch(setAdminError(err.message || 'Не удалось загрузить список пользователей.'));
            }
        }

        loadUsers();
    }, [dispatch]);

    async function handleToggleAdmin(targetUser) {
        setActionError('');
        setActionSuccess('');
        try {
            const data = await updateAdminUser(targetUser.id, {
                is_admin: !targetUser.is_admin,
            });
            dispatch(updateAdminUserItem(data.user));
            setActionSuccess(
                `Права администратора для «${targetUser.username}» обновлены.`
            );
        } catch (err) {
            setActionError(err.message || 'Не удалось изменить права пользователя.');
        }
    }

    async function handleDeleteUser(targetUser) {
        setActionError('');
        setActionSuccess('');

        if (!window.confirm(`Удалить пользователя «${targetUser.username}» и все его файлы?`)) {
            return;
        }

        try {
            await deleteAdminUser(targetUser.id);
            dispatch(removeAdminUserItem(targetUser.id));
            setActionSuccess(`Пользователь «${targetUser.username}» удалён.`);
        } catch (err) {
            setActionError(err.message || 'Не удалось удалить пользователя.');
        }
    }

    return (
        <section>
            <h1>Панель администратора</h1>

            {error && <div className="form-error">{error}</div>}
            {actionError && <div className="form-error">{actionError}</div>}
            {actionSuccess && <div className="form-success">{actionSuccess}</div>}

            {loading ? (
                <p>Загрузка списка пользователей...</p>
            ) : users.length === 0 ? (
                <p>Пользователи не найдены.</p>
            ) : (
                <table className="data-table">
                    <thead>
                        <tr>
                            <th>Логин</th>
                            <th>Полное имя</th>
                            <th>Email</th>
                            <th>Администратор</th>
                            <th>Файлов</th>
                            <th>Размер хранилища</th>
                            <th>Действия</th>
                        </tr>
                    </thead>
                    <tbody>
                        {users.map((u) => {
                            const isSelf = currentUser && u.id === currentUser.id;
                            return (
                                <tr key={u.id}>
                                    <td>{u.username}</td>
                                    <td>{u.full_name}</td>
                                    <td>{u.email}</td>
                                    <td>{u.is_admin ? 'Да' : 'Нет'}</td>
                                    <td>{u.files_count}</td>
                                    <td>{formatFileSize(u.total_size)}</td>
                                    <td>
                                        <div className="table-actions">
                                            <Link to={`/storage?userId=${u.id}`} className="btn">
                                                Хранилище
                                            </Link>
                                            <button
                                                type="button"
                                                className="btn"
                                                disabled={isSelf}
                                                onClick={() => handleToggleAdmin(u)}
                                            >
                                                {u.is_admin ? 'Снять права' : 'Назначить админом'}
                                            </button>
                                            <button
                                                type="button"
                                                className="btn btn-danger"
                                                disabled={isSelf}
                                                onClick={() => handleDeleteUser(u)}
                                            >
                                                Удалить
                                            </button>
                                        </div>
                                    </td>
                                </tr>
                            );
                        })}
                    </tbody>
                </table>
            )}
        </section>
    );
}

export default AdminPage;
