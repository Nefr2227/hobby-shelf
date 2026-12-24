import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { validateLogin } from '../utils/validation'
import { getApiError } from '../utils/apiErrors'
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

  const handleChange = (e) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }))
    setErrors((prev) => ({ ...prev, [e.target.name]: undefined }))
    setApiError('')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    const validation = validateLogin(form)
    if (Object.keys(validation).length > 0) {
      setErrors(validation)
      return
    }

    try {
      const result = await login({ email: form.email.trim(), password: form.password }).unwrap()
      dispatch(loginSuccess({ token: result.access_token }))
      navigate('/collections')
    } catch (err) {
      setApiError(getApiError(err, 'Не удалось войти. Попробуйте позже.'))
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

        {apiError && <p className="api-error" role="alert">{apiError}</p>}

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
