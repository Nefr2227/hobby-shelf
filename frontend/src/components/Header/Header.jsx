import { Link } from 'react-router-dom'
import './Header.css'

export default function Header() {
  // Этап 1: кнопки нерабочие.
  // На этапе 7 заменим на навигацию + логику выхода.
  const handleLoginClick = () => {
    console.log('TODO: переход на /login (этап 7)')
  }

  const handleRegisterClick = () => {
    console.log('TODO: переход на /register (этап 7)')
  }

  return (
    <header className="header">
      <div className="header__inner">
        <Link to="/" className="header__brand">
          ОДэн
        </Link>

        <nav className="header__nav">
          <button
            type="button"
            className="header__btn header__btn--ghost"
            onClick={handleLoginClick}
          >
            Вход
          </button>
          <button
            type="button"
            className="header__btn header__btn--primary"
            onClick={handleRegisterClick}
          >
            Регистрация
          </button>
        </nav>
      </div>
    </header>
  )
}