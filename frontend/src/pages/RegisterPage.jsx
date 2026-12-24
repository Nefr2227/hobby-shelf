import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { validateRegister } from '../utils/validation'
import { getApiError } from '../utils/apiErrors'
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

  const handleChange = (e) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }))
    setErrors((prev) => ({ ...prev, [e.target.name]: undefined }))
    setApiError('')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    const validation = validateRegister(form)
    if (Object.keys(validation).length > 0) {
      setErrors(validation)
      return
    }

    try {
      await register({
        email: form.email.trim(),
        username: form.username.trim(),
        password: form.password,
      }).unwrap()
      navigate('/login')
    } catch (err) {
      setApiError(getApiError(err, 'Не удалось зарегистрироваться. Проверьте данные.'))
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

        {apiError && <p className="api-error" role="alert">{apiError}</p>}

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
