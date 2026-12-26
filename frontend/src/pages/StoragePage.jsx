import { useEffect, useRef, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { formatDateTime, formatFileSize } from '../utils/formatters';
import { Link, useSearchParams } from 'react-router-dom';

import { 
    deleteFile,
    fetchFiles,
    updateFile,
    uploadFile,
    getFileDownloadUrl,
    regenerateShareLink 
} from '../api/filesApi';

import {
    addFileItem,
    removeFileItem,
    setFilesError,
    setFilesList,
    setFilesLoading,
    updateFileItem,
} from '../store/actions';

function StoragePage() {
    const dispatch = useDispatch();
    const { items, loading, error } = useSelector((state) => state.files);

    const fileInputRef = useRef(null);
    const [selectedFile, setSelectedFile] = useState(null);
    const [comment, setComment] = useState('');
    const [uploading, setUploading] = useState(false);
    const [uploadError, setUploadError] = useState('');
    const [uploadSuccess, setUploadSuccess] = useState('');

    const [editingId, setEditingId] = useState(null);
    const [editName, setEditName] = useState('');
    const [editComment, setEditComment] = useState('');
    const [savingEdit, setSavingEdit] = useState(false);
    const [actionError, setActionError] = useState('');
    const [actionSuccess, setActionSuccess] = useState('');

    const [searchParams] = useSearchParams();
    const targetUserId = searchParams.get('userId');
    const currentUser = useSelector((state) => state.auth.user);
    const owner = useSelector((state) => state.files.owner);

    useEffect(() => {
        async function loadFiles() {
            dispatch(setFilesLoading(true));
            try {
                const data = await fetchFiles(targetUserId);
                dispatch(setFilesList(data));
            } catch (err) {
                dispatch(setFilesError(err.message || 'Не удалось загрузить список файлов.'));
            }
        }

        loadFiles();
    }, [dispatch, targetUserId]);

    async function handleUpload(event) {
        event.preventDefault();
        setUploadError('');
        setUploadSuccess('');

        if (!selectedFile) {
            setUploadError('Выберите файл для загрузки.');
            return;
        }

        setUploading(true);
        try {
            const data = await uploadFile({ file: selectedFile, comment, userId: targetUserId });
            dispatch(addFileItem(data.file));
            setSelectedFile(null);
            setComment('');
            if (fileInputRef.current) {
                fileInputRef.current.value = '';
            }
            setUploadSuccess('Файл успешно загружен.');
        } catch (err) {
            if (err.data?.file && Array.isArray(err.data.file)) {
                setUploadError(err.data.file[0]);
            } else {
                setUploadError(err.message || 'Не удалось загрузить файл.');
            }
        } finally {
            setUploading(false);
        }
    }

    function startEditing(file) {
        setEditingId(file.id);
        setEditName(file.original_name);
        setEditComment(file.comment || '');
        setActionError('');
        setActionSuccess('');
    }

    function cancelEditing() {
        setEditingId(null);
        setEditName('');
        setEditComment('');
    }

    async function handleSaveEdit(fileId) {
        setActionError('');
        setActionSuccess('');

        const trimmedName = editName.trim();
        if (!trimmedName) {
            setActionError('Имя файла не может быть пустым.');
            return;
        }

        setSavingEdit(true);
        try {
            const data = await updateFile(fileId, {
                original_name: trimmedName,
                comment: editComment,
            });
            dispatch(updateFileItem(data.file));
            setEditingId(null);
            setActionSuccess('Изменения сохранены.');
        } catch (err) {
            if (err.data?.original_name && Array.isArray(err.data.original_name)) {
                setActionError(err.data.original_name[0]);
            } else if (err.data?.comment && Array.isArray(err.data.comment)) {
                setActionError(err.data.comment[0]);
            } else {
                setActionError(err.message || 'Не удалось обновить данные файла.');
            }
        } finally {
            setSavingEdit(false);
        }
    }

    async function handleDelete(file) {
        setActionError('');
        setActionSuccess('');

        if (!window.confirm(`Удалить файл «${file.original_name}»?`)) {
            return;
        }

        try {
            await deleteFile(file.id);
            dispatch(removeFileItem(file.id));
            if (editingId === file.id) {
                cancelEditing();
            }
            setActionSuccess('Файл удалён.');
        } catch (err) {
            setActionError(err.message || 'Не удалось удалить файл.');
        }
    }

    function refreshFilesAfterDownload() {
        setTimeout(async () => {
            try {
                const data = await fetchFiles(targetUserId);
                dispatch(setFilesList(data));
            } catch {
                // Ignore background refresh errors
            }
        }, 500);
    }

    async function copyToClipboard(url) {
        if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(url);
        } else {
            window.prompt('Скопируйте ссылку:', url);
        }
    }

    async function handleCopyShareLink(file) {
        setActionError('');
        setActionSuccess('');
        try {
            await copyToClipboard(file.share_url);
            setActionSuccess(`Публичная ссылка для «${file.original_name}» скопирована.`);
        } catch {
            setActionError('Не удалось скопировать ссылку.');
        }
    }

    async function handleRegenerateShareLink(file) {
        setActionError('');
        setActionSuccess('');
        try {
            const data = await regenerateShareLink(file.id);
            dispatch(updateFileItem(data.file));
            await copyToClipboard(data.file.share_url);
            setActionSuccess(`Новая публичная ссылка для «${file.original_name}» создана и скопирована.`);
        } catch (err) {
            setActionError(err.message || 'Не удалось обновить публичную ссылку.');
        }
    }

    return (
        <section>
            <h1>Файловое хранилище</h1>

            {owner && currentUser && owner.id !== currentUser.id && (
                <div className="storage-owner-banner">
                    <span>
                        Хранилище пользователя: <strong>{owner.full_name}</strong> ({owner.username})
                    </span>
                    <Link to="/admin" className="btn">
                        Назад к пользователям
                    </Link>
                </div>
            )}

            <div className="upload-box">
                <h2>Загрузить новый файл</h2>
                {uploadError && <div className="form-error">{uploadError}</div>}
                {uploadSuccess && <div className="form-success">{uploadSuccess}</div>}

                <form onSubmit={handleUpload} noValidate>
                    <div className="form-group">
                        <label htmlFor="file-upload">Файл</label>
                        <input
                            ref={fileInputRef}
                            id="file-upload"
                            type="file"
                            onChange={(e) => {
                                setSelectedFile(e.target.files?.[0] || null);
                                setUploadError('');
                                setUploadSuccess('');
                            }}
                        />
                    </div>

                    <div className="form-group">
                        <label htmlFor="file-comment">Комментарий</label>
                        <input
                            id="file-comment"
                            type="text"
                            className="form-input"
                            value={comment}
                            onChange={(e) => setComment(e.target.value)}
                            placeholder="Необязательное описание файла"
                        />
                    </div>

                    <button type="submit" className="btn btn-primary" disabled={uploading}>
                        {uploading ? 'Загрузка...' : 'Загрузить файл'}
                    </button>
                </form>
            </div>

            {error && <div className="form-error">{error}</div>}
            {actionError && <div className="form-error">{actionError}</div>}
            {actionSuccess && <div className="form-success">{actionSuccess}</div>}

            {loading ? (
                <p>Загрузка списка файлов...</p>
            ) : items.length === 0 ? (
                <p>В хранилище пока нет файлов.</p>
            ) : (
                <table className="data-table">
                    <thead>
                        <tr>
                            <th>Имя файла</th>
                            <th>Комментарий</th>
                            <th>Размер</th>
                            <th>Дата загрузки</th>
                            <th>Последнее скачивание</th>
                            <th>Действия</th>
                        </tr>
                    </thead>
                    <tbody>
                        {items.map((file) => {
                            const isEditing = editingId === file.id;
                            return (
                                <tr key={file.id}>
                                    <td>
                                        {isEditing ? (
                                            <input
                                                type="text"
                                                className="form-input"
                                                value={editName}
                                                onChange={(e) => setEditName(e.target.value)}
                                            />
                                        ) : (
                                            file.original_name
                                        )}
                                    </td>
                                    <td>
                                        {isEditing ? (
                                            <input
                                                type="text"
                                                className="form-input"
                                                value={editComment}
                                                onChange={(e) => setEditComment(e.target.value)}
                                            />
                                        ) : (
                                            file.comment || '—'
                                        )}
                                    </td>
                                    <td>{formatFileSize(file.size)}</td>
                                    <td>{formatDateTime(file.uploaded_at)}</td>
                                    <td>{formatDateTime(file.last_downloaded_at)}</td>
                                    <td>
                                        <div className="table-actions">
                                            {isEditing ? (
                                                <>
                                                    <button
                                                        type="button"
                                                        className="btn"
                                                        disabled={savingEdit}
                                                        onClick={() => handleSaveEdit(file.id)}
                                                    >
                                                        Сохранить
                                                    </button>
                                                    <button
                                                        type="button"
                                                        className="btn"
                                                        disabled={savingEdit}
                                                        onClick={cancelEditing}
                                                    >
                                                        Отмена
                                                    </button>
                                                </>
                                            ) : (
                                                    <>
                                                        <a
                                                            href={getFileDownloadUrl(file.id, { inline: true })}
                                                            target="_blank"
                                                            rel="noopener noreferrer"
                                                            className="btn"
                                                            onClick={refreshFilesAfterDownload}
                                                        >
                                                            Просмотр
                                                        </a>
                                                        <a
                                                            href={getFileDownloadUrl(file.id)}
                                                            download={file.original_name}
                                                            className="btn"
                                                            onClick={refreshFilesAfterDownload}
                                                        >
                                                            Скачать
                                                        </a>
                                                        <button
                                                            type="button"
                                                            className="btn"
                                                            onClick={() => handleCopyShareLink(file)}
                                                        >
                                                            Копировать ссылку
                                                        </button>
                                                        <button
                                                            type="button"
                                                            className="btn"
                                                            onClick={() => handleRegenerateShareLink(file)}
                                                        >
                                                            Обновить ссылку
                                                        </button>
                                                        <button
                                                            type="button"
                                                            className="btn"
                                                            onClick={() => startEditing(file)}
                                                        >
                                                            Переименовать / Комментарий
                                                        </button>
                                                        <button
                                                            type="button"
                                                            className="btn btn-danger"
                                                            onClick={() => handleDelete(file)}
                                                        >
                                                            Удалить
                                                        </button>
                                                    </>
                                            )}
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

export default StoragePage;
