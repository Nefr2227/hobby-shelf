import { configureStore, createListenerMiddleware, isAnyOf } from '@reduxjs/toolkit'
import authReducer, { loginSuccess, logout } from './authSlice'
import { authApi } from '../api/authApi'
import { collectionsApi } from '../api/collectionsApi'
import { setToken, clearToken } from '../utils/token'

const sessionListener = createListenerMiddleware()

// Побочные эффекты вынесены из Redux-редьюсеров.
sessionListener.startListening({
  matcher: isAnyOf(loginSuccess, logout),
  effect: (action, listenerApi) => {
    if (loginSuccess.match(action)) {
      setToken(action.payload.token)
    } else {
      clearToken()
    }

    // Не показываем данные предыдущего аккаунта.
    listenerApi.dispatch(authApi.util.resetApiState())
    listenerApi.dispatch(collectionsApi.util.resetApiState())
  },
})

export const store = configureStore({
  reducer: {
    auth: authReducer,
    [authApi.reducerPath]: authApi.reducer,
    [collectionsApi.reducerPath]: collectionsApi.reducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware()
      .prepend(sessionListener.middleware)
      .concat(authApi.middleware, collectionsApi.middleware),
})
