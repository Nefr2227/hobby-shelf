import { test } from 'node:test'
import assert from 'node:assert/strict'
import { createServer } from 'vite'

test('JWT, Bearer, обработка 401 и сброс кеша при смене аккаунта', async (t) => {
  const values = new Map()
  const originalStorage = Object.getOwnPropertyDescriptor(globalThis, 'localStorage')
  const originalFetch = globalThis.fetch
  Object.defineProperty(globalThis, 'localStorage', {
    configurable: true,
    value: {
      getItem: (key) => values.get(key) ?? null,
      setItem: (key, value) => values.set(key, value),
      removeItem: (key) => values.delete(key),
    },
  })

  let rejectMe = false
  let header
  let loginHeader
  const json = (body, status = 200) =>
    new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })

  // Реальный Redux Store и RTK Query; HTTP-ответы имитируем без сервера.
  globalThis.fetch = async (request) => {
    const path = new URL(request.url).pathname
    header = request.headers.get('Authorization')
    if (path === '/auth/login') {
      loginHeader = header
      return json({ detail: 'Invalid email or password' }, 401)
    }
    if (path === '/auth/me') {
      if (rejectMe) return json({ detail: 'Invalid or expired token' }, 401)
      return json({ id: 1, username: 'alice', email: 'alice@example.com', role: 'user' })
    }
    if (path === '/collections') return json([{ id: 10, title: 'Private' }])
    throw new Error(`Unexpected path: ${path}`)
  }

  const vite = await createServer({ server: { middlewareMode: true, hmr: false }, appType: 'custom' })
  t.after(async () => {
    await vite.close()
    globalThis.fetch = originalFetch
    if (originalStorage) Object.defineProperty(globalThis, 'localStorage', originalStorage)
    else delete globalThis.localStorage
  })

  const { store } = await vite.ssrLoadModule('/src/store/store.js')
  const { loginSuccess, logout, setUser } = await vite.ssrLoadModule('/src/store/authSlice.js')
  const { authApi } = await vite.ssrLoadModule('/src/api/authApi.js')
  const { collectionsApi } = await vite.ssrLoadModule('/src/api/collectionsApi.js')

  store.dispatch(loginSuccess({ token: 'first-token' }))
  assert.equal(values.get('oden_token'), 'first-token')
  const me = await store.dispatch(authApi.endpoints.getMe.initiate('first-token', { subscribe: false })).unwrap()
  assert.equal(header, 'Bearer first-token')
  store.dispatch(setUser({ token: 'first-token', user: me }))
  assert.equal(store.getState().auth.user.username, 'alice')

  await store.dispatch(collectionsApi.endpoints.getCollections.initiate(undefined, { subscribe: false })).unwrap()
  assert.ok(Object.keys(store.getState().collectionsApi.queries).length > 0)

  // Неверные данные входа не завершают действующую сессию.
  await store.dispatch(authApi.endpoints.login.initiate({ email: 'alice@example.com', password: 'bad' }))
  assert.equal(loginHeader, null)
  assert.equal(store.getState().auth.token, 'first-token')

  store.dispatch(loginSuccess({ token: 'second-token' }))
  assert.equal(store.getState().auth.user, null)
  assert.deepEqual(store.getState().collectionsApi.queries, {})
  assert.deepEqual(store.getState().authApi.queries, {})
  store.dispatch(setUser({ token: 'first-token', user: me }))
  assert.equal(store.getState().auth.user, null)

  rejectMe = true
  await store.dispatch(authApi.endpoints.getMe.initiate('second-token', { subscribe: false }))
  assert.equal(header, 'Bearer second-token')
  assert.equal(store.getState().auth.token, null)
  assert.equal(values.has('oden_token'), false)

  store.dispatch(loginSuccess({ token: 'third-token' }))
  store.dispatch(logout())
  assert.equal(store.getState().auth.user, null)
  assert.equal(values.has('oden_token'), false)
})
