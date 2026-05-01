import { request } from './request'
import type { LoginResponse, RefreshTokenResponse, User } from '@/types'

export const authApi = {
  login(data: { username: string; password: string }) {
    return request.post<LoginResponse>('/token/', data)
  },

  refreshToken(refresh: string) {
    return request.post<RefreshTokenResponse>('/token/refresh/', { refresh })
  },

  getCurrentUser() {
    return request.get<User>('/users/me/')
  },

  changePassword(data: { old_password: string; new_password: string }) {
    return request.post('/users/change-password/', data)
  },
}
