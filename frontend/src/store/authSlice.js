import { createSlice } from '@reduxjs/toolkit'
import { getToken, setToken, clearToken } from '../utils/token'

const authSlice = createSlice({
  name: 'auth',
  initialState: {
    token: getToken() || null,
    user: null,
  },
  reducers: {
    loginSuccess: (state, action) => {
      const { token, user } = action.payload
      state.token = token
      if (user) state.user = user
      setToken(token)
    },
    logout: (state) => {
      state.token = null
      state.user = null
      clearToken()
    },
    setUser: (state, action) => {
      state.user = action.payload
    },
  },
})

export const { loginSuccess, logout, setUser } = authSlice.actions
export default authSlice.reducer