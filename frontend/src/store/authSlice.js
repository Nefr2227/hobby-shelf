import { createSlice } from '@reduxjs/toolkit'
import { getToken } from '../utils/token'

const authSlice = createSlice({
  name: 'auth',
  initialState: {
    token: getToken() || null,
    user: null,
  },
  reducers: {
    loginSuccess: (state, action) => {
      state.token = action.payload.token
      state.user = null
    },
    logout: (state) => {
      state.token = null
      state.user = null
    },
    setUser: (state, action) => {
      const { token, user } = action.payload
      // Запоздалый ответ от старой сессии не должен менять нового пользователя.
      if (state.token === token) state.user = user
    },
  },
})

export const { loginSuccess, logout, setUser } = authSlice.actions
export default authSlice.reducer
