import { fetchBaseQuery } from '@reduxjs/toolkit/query/react'
import { logout } from '../store/authSlice'

const publicEndpoints = new Set(['login', 'register'])

const rawBaseQuery = fetchBaseQuery({
  baseUrl: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  prepareHeaders: (headers, { getState, endpoint }) => {
    const token = getState().auth.token

    if (token && !publicEndpoints.has(endpoint)) {
      headers.set('Authorization', `Bearer ${token}`)
    }

    return headers
  },
})

export const baseQuery = async (args, api, extraOptions) => {
  const requestToken = api.getState().auth.token
  const result = await rawBaseQuery(args, api, extraOptions)

  // 401 при входе означает неверные данные, а не истечение сессии.
  // Также не завершаем новую сессию из-за запоздалого старого запроса.
  if (
    result.error?.status === 401 &&
    !publicEndpoints.has(api.endpoint) &&
    requestToken &&
    api.getState().auth.token === requestToken
  ) {
    api.dispatch(logout())
  }

  return result
}
