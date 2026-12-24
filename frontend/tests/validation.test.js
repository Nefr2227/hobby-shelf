import { test } from 'node:test'
import assert from 'node:assert/strict'
import { validateLogin, validateRegister } from '../src/utils/validation.js'
import { getApiError } from '../src/utils/apiErrors.js'
import { getTokenExpiration } from '../src/utils/token.js'

const valid = {
  email: 'alice@example.com',
  username: 'alice',
  password: 'secret123',
  confirm: 'secret123',
}

test('Валидные данные регистрации', () => {
  assert.deepEqual(validateRegister(valid), {})
})

test('Пробелы и длина имени пользователя', () => {
  for (const username of ['   ', 'ab', 'a'.repeat(65)]) {
    assert.ok(validateRegister({ ...valid, username }).username)
  }
  assert.deepEqual(validateRegister({ ...valid, username: '  alice  ' }), {})
})

test('Пароль: длина в UTF-8, короткий пароль, подтверждение', () => {
  assert.ok(validateRegister({ ...valid, password: '123' }).password)
  assert.ok(validateRegister({ ...valid, password: 'я'.repeat(37) }).password)
  assert.ok(validateRegister({ ...valid, confirm: 'wrong' }).confirm)
  const password = 'я'.repeat(36)
  assert.deepEqual(validateRegister({ ...valid, password, confirm: password }), {})
})

test('Вход: обязательные поля, email и размер пароля', () => {
  assert.deepEqual(validateLogin(valid), {})
  assert.ok(validateLogin({ email: 'wrong', password: '' }).email)
  assert.ok(validateLogin({ email: valid.email, password: '' }).password)
  assert.ok(validateLogin({ email: valid.email, password: 'x'.repeat(73) }).password)
})

test('Понятные ошибки API', () => {
  assert.match(getApiError({ status: 'FETCH_ERROR' }), /Сервер недоступен/)
  assert.equal(getApiError({ data: { detail: 'Invalid email or password' } }), 'Неверный email или пароль')
  assert.match(getApiError({ data: { detail: [{ loc: ['body', 'username'], msg: 'bad' }] } }), /Имя пользователя/)
})

test('Таймер использует exp; битый токен не вызывает исключение', () => {
  const part = Buffer.from(JSON.stringify({ exp: 12345 })).toString('base64url')
  assert.equal(getTokenExpiration(`x.${part}.x`), 12345000)
  assert.equal(getTokenExpiration('not-a-token'), null)
})
