import { configureStore } from '@reduxjs/toolkit'
import authReducer from './authSlice'
import { authApi } from '../api/authApi'
import { collectionsApi } from '../api/collectionsApi'

export const store = configureStore({
  reducer: {
    auth: authReducer,
    [authApi.reducerPath]: authApi.reducer,
    [collectionsApi.reducerPath]: collectionsApi.reducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware().concat(authApi.middleware, collectionsApi.middleware),
})