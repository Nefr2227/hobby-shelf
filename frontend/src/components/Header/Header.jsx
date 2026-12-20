import { Link, useNavigate } from 'react-router-dom'
import { useAppDispatch, useAppSelector } from '../../store/hooks'
import { logout } from '../../store/authSlice'
import './Header.css'

export default function Header() {
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const { token, user } = useAppSelector((state) => state.auth)

  const handleLogout = () => {
    dispatch(logout())
    navigate('/')
  }

  return (
    <header className="header">
      <div className="header__inner">
        <Link to="/" className="header__brand">
          ОДэн
        </Link>

        <nav className="header__nav">
          {token ? (
            <>
              {user?.username && (
                <span className="header__user">{user.username}</span>
              )}
              <Link to="/collections" className="header__btn header__btn--ghost">
                Коллекции
              </Link>
              <button
                type="button"
                className="header__btn header__btn--primary"
                onClick={handleLogout}
              >
                Выход
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="header__btn header__btn--ghost">
                Вход
              </Link>
              <Link to="/register" className="header__btn header__btn--primary">
                Регистрация
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  )
}