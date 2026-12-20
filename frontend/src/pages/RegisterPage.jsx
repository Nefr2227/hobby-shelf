import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useRegisterMutation } from '../api/authApi'

export default function RegisterPage() {
  const navigate = useNavigate()
  const [register, { isLoading }] = useRegisterMutation()

  const [form, setForm] = useState({
    email: '',
    username: '',
    password: '',
    confirm: '',
  })
  const [errors, setErrors] = useState({})
  const [apiError, setApiError] = useState('')

  const validate = () => {
    const next = {}
    if (!form.email.trim()) next.email = 'Введите email'
    else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) next.email = 'Некорректный email'
    if (!form.username.trim()) next.username = 'Введите имя пользователя'
    else if (form.username.length < 3) next.username = 'Минимум 3 символа'
    if (!form.password) next.password = 'Введите пароль'
    else if (form.password.length < 6) next.password = 'Минимум 6 символов'
    if (form.confirm !== form.password) next.confirm = 'Пароли не совпадают'
    return next
  }

  const handleChange = (e) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }))
    setErrors((prev) => ({ ...prev, [e.target.name]: undefined }))
    setApiError('')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    const validation = validate()
    if (Object.keys(validation).length > 0) {
      setErrors(validation)
      return
    }

    try {
      await register({
        email: form.email,
        username: form.username,
        password: form.password,
      }).unwrap()
      navigate('/login')
    } catch (err) {
      const detail = err?.data?.detail
      if (typeof detail === 'string') {
        setApiError(
          detail === 'Email or username already taken'
            ? 'Email или имя пользователя уже заняты'
            : detail
        )
      } else {
        setApiError('Не удалось зарегистрироваться. Проверьте данные.')
      }
    }
  }

  return (
    <section className="auth-page">
      <h2>Регистрация</h2>
      <form className="auth-form" onSubmit={handleSubmit} noValidate>
        <label>
          Email
          <input
            name="email"
            type="email"
            value={form.email}
            onChange={handleChange}
            placeholder="you@example.com"
            autoComplete="email"
          />
          {errors.email && <span className="field-error">{errors.email}</span>}
        </label>

        <label>
          Имя пользователя
          <input
            name="username"
            type="text"
            value={form.username}
            onChange={handleChange}
            placeholder="nickname"
            autoComplete="username"
          />
          {errors.username && <span className="field-error">{errors.username}</span>}
        </label>

        <label>
          Пароль
          <input
            name="password"
            type="password"
            value={form.password}
            onChange={handleChange}
            placeholder="Минимум 6 символов"
            autoComplete="new-password"
          />
          {errors.password && <span className="field-error">{errors.password}</span>}
        </label>

        <label>
          Повтор пароля
          <input
            name="confirm"
            type="password"
            value={form.confirm}
            onChange={handleChange}
            placeholder="Ещё раз"
            autoComplete="new-password"
          />
          {errors.confirm && <span className="field-error">{errors.confirm}</span>}
        </label>

        {apiError && <p className="api-error">{apiError}</p>}

        <button type="submit" className="btn-primary" disabled={isLoading}>
          {isLoading ? 'Регистрация…' : 'Создать аккаунт'}
        </button>
      </form>

      <p className="auth-hint">
        Уже есть аккаунт? <Link to="/login">Войти</Link>
      </p>
    </section>
  )
}