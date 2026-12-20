import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useLoginMutation } from '../api/authApi'
import { useAppDispatch } from '../store/hooks'
import { loginSuccess } from '../store/authSlice'

export default function LoginPage() {
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const [login, { isLoading }] = useLoginMutation()

  const [form, setForm] = useState({ email: '', password: '' })
  const [errors, setErrors] = useState({})
  const [apiError, setApiError] = useState('')

  const validate = () => {
    const next = {}
    if (!form.email.trim()) next.email = 'Введите email'
    else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) next.email = 'Некорректный email'
    if (!form.password) next.password = 'Введите пароль'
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
      const result = await login(form).unwrap()
      dispatch(loginSuccess({ token: result.access_token }))
      navigate('/collections')
    } catch (err) {
      const detail = err?.data?.detail
      if (typeof detail === 'string') {
        setApiError(detail === 'Invalid email or password' ? 'Неверный email или пароль' : detail)
      } else {
        setApiError('Не удалось войти. Попробуйте позже.')
      }
    }
  }

  return (
    <section className="auth-page">
      <h2>Вход</h2>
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
          Пароль
          <input
            name="password"
            type="password"
            value={form.password}
            onChange={handleChange}
            placeholder="••••••"
            autoComplete="current-password"
          />
          {errors.password && <span className="field-error">{errors.password}</span>}
        </label>

        {apiError && <p className="api-error">{apiError}</p>}

        <button type="submit" className="btn-primary" disabled={isLoading}>
          {isLoading ? 'Вход…' : 'Войти'}
        </button>
      </form>

      <p className="auth-hint">
        Нет аккаунта? <Link to="/register">Зарегистрироваться</Link>
      </p>
    </section>
  )
}