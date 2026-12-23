import { useSelector } from 'react-redux';
import { Navigate } from 'react-router-dom';

function ProtectedRoute({ children, requireAdmin = false }) {
    const { user, initialized } = useSelector((state) => state.auth);

    if (!initialized) {
        return <div className="container page-content">Загрузка...</div>;
    }

    if (!user) {
        return <Navigate to="/login" replace />;
    }

    if (requireAdmin && !user.is_admin) {
        return <Navigate to="/storage" replace />;
    }

    return children;
}

export default ProtectedRoute;
