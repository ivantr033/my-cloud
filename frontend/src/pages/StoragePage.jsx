import { useEffect, useRef, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchFiles, uploadFile } from '../api/filesApi';
import {
    addFileItem,
    setFilesError,
    setFilesList,
    setFilesLoading,
} from '../store/actions';
import { formatDateTime, formatFileSize } from '../utils/formatters';

function StoragePage() {
    const dispatch = useDispatch();
    const { items, loading, error } = useSelector((state) => state.files);

    const fileInputRef = useRef(null);
    const [selectedFile, setSelectedFile] = useState(null);
    const [comment, setComment] = useState('');
    const [uploading, setUploading] = useState(false);
    const [uploadError, setUploadError] = useState('');
    const [uploadSuccess, setUploadSuccess] = useState('');

    useEffect(() => {
        async function loadFiles() {
            dispatch(setFilesLoading(true));
            try {
                const data = await fetchFiles();
                dispatch(setFilesList(data.files));
            } catch (err) {
                dispatch(setFilesError(err.message || 'Не удалось загрузить список файлов.'));
            }
        }

        loadFiles();
    }, [dispatch]);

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
            const data = await uploadFile({ file: selectedFile, comment });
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

    return (
        <section>
            <h1>Файловое хранилище</h1>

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
                        </tr>
                    </thead>
                    <tbody>
                        {items.map((file) => (
                            <tr key={file.id}>
                                <td>{file.original_name}</td>
                                <td>{file.comment || '—'}</td>
                                <td>{formatFileSize(file.size)}</td>
                                <td>{formatDateTime(file.uploaded_at)}</td>
                                <td>{formatDateTime(file.last_downloaded_at)}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </section>
    );
}

export default StoragePage;
