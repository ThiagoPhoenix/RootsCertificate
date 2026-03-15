import { useState, useCallback } from 'react'
import { authService } from '../services/api'
import type { AuthState } from '../types'

function getInitialState(): AuthState {
  return {
    token: localStorage.getItem('token'),
    userId: localStorage.getItem('userId'),
    userName: localStorage.getItem('userName'),
    role: localStorage.getItem('role') as AuthState['role'],
  }
}

export function useAuth() {
  const [auth, setAuth] = useState<AuthState>(getInitialState)

  const login = useCallback(async (email: string, password: string) => {
    const result = await authService.login(email, password)
    localStorage.setItem('token', result.access_token)
    localStorage.setItem('userId', result.user_id)
    localStorage.setItem('userName', result.user_name)
    localStorage.setItem('role', result.role)
    setAuth({
      token: result.access_token,
      userId: result.user_id,
      userName: result.user_name,
      role: result.role,
    })
  }, [])

  const logout = useCallback(() => {
    localStorage.clear()
    setAuth({ token: null, userId: null, userName: null, role: null })
  }, [])

  return { ...auth, login, logout }
}
