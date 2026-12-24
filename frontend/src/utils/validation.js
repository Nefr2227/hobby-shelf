const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
const length = (value) => [...value].length

function validateEmail(value) {
  const email = value.trim()
  if (!email) return 'Введите email'
  if (length(email) > 254 || !emailPattern.test(email)) return 'Некорректный email'
  return undefined
}

function validatePassword(password, minLength) {
  if (!password) return 'Введите пароль'
  if (length(password) < minLength) return `Минимум ${minLength} символов`
  if (password.includes('\0')) return 'Пароль содержит недопустимый символ'
  if (new TextEncoder().encode(password).length > 72) {
    return 'Пароль должен занимать не более 72 байт'
  }
  return undefined
}

export function validateLogin(form) {
  const errors = {}
  const email = validateEmail(form.email)
  const password = validatePassword(form.password, 1)
  if (email) errors.email = email
  if (password) errors.password = password
  return errors
}

export function validateRegister(form) {
  const errors = {}
  const email = validateEmail(form.email)
  const username = form.username.trim()
  const password = validatePassword(form.password, 6)

  if (email) errors.email = email
  if (!username) errors.username = 'Введите имя пользователя'
  else if (length(username) < 3) errors.username = 'Минимум 3 символа'
  else if (length(username) > 64) errors.username = 'Максимум 64 символа'
  if (password) errors.password = password
  if (form.confirm !== form.password) errors.confirm = 'Пароли не совпадают'

  return errors
}
