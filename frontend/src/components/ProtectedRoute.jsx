import { Navigate } from 'react-router-dom'
import { useAppSelector } from '../store/hooks'

export default function ProtectedRoute({ children }) {
  const { token, user } = useAppSelector((state) => state.auth)

  if (!token) return <Navigate to="/login" replace />

  // user появляется только после успешного GET /auth/me.
  if (!user) return <p role="status">Проверка сессии…</p>

  return children
}
