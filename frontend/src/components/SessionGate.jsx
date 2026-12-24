import { useEffect } from 'react'
import { useGetMeQuery } from '../api/authApi'
import { useAppDispatch, useAppSelector } from '../store/hooks'
import { logout, setUser } from '../store/authSlice'
import { getTokenExpiration } from '../utils/token'
import { getApiError } from '../utils/apiErrors'

export default function SessionGate({ children }) {
  const dispatch = useAppDispatch()
  const { token, user } = useAppSelector((state) => state.auth)

  // Параметр token используется как ключ кеша RTK Query.
  // Фактический JWT передаётся только в Authorization (см. baseQuery).
  const { currentData, isError, error, refetch } = useGetMeQuery(token, {
    skip: !token,
    refetchOnMountOrArgChange: true,
  })

  useEffect(() => {
    if (token && currentData) {
      dispatch(setUser({ token, user: currentData }))
    }
  }, [dispatch, token, currentData])

  // Сервер уже подтвердил токен через /auth/me. Локально используем exp
  // только для своевременного выхода, а не как доказательство подлинности.
  useEffect(() => {
    if (!token || !currentData) return undefined

    const expiresAt = getTokenExpiration(token)
    if (expiresAt === null) return undefined

    let timerId
    const checkExpiration = () => {
      const remaining = expiresAt - Date.now()
      if (remaining <= 0) {
        dispatch(logout())
      } else {
        timerId = window.setTimeout(checkExpiration, Math.min(remaining, 2147483647))
      }
    }

    checkExpiration()
    return () => window.clearTimeout(timerId)
  }, [dispatch, token, currentData])

  if (!token) return children

  // При проблеме соединения не выдаём её за успешную авторизацию.
  // Пользователь может повторить запрос или выйти из аккаунта.
  if (isError) {
    return (
      <section className="auth-page">
        <p className="api-error" role="alert">
          {getApiError(error, 'Не удалось проверить сессию. Проверьте подключение к API.')}
        </p>
        <p>
          <button type="button" className="btn-primary" onClick={() => refetch()}>
            Повторить
          </button>{' '}
          <button type="button" onClick={() => dispatch(logout())}>
            Выйти
          </button>
        </p>
      </section>
    )
  }

  if (!currentData || !user) {
    return <p className="auth-page" role="status">Проверка сессии…</p>
  }

  return children
}
