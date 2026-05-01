import { request } from './request'
import type { LoginResponse, RefreshTokenResponse, User, ApiResponse } from '@/types'

export const authApi = {
  login(data: { username: string; password: string }) {
    return request.post<ApiResponse<LoginResponse>>('/auth/login/', data)
  },

  refreshToken(refresh: string) {
    return request.post<RefreshTokenResponse>('/token/refresh/', { refresh })
  },

  getCurrentUser() {
    return request.get<ApiResponse<User>>('/auth/user-info/')
  },

  logout() {
    return request.post('/auth/logout/', {})
  },

  changePassword(data: { old_password: string; new_password: string }) {
    return request.post('/auth/change-password/', data)
  },
}
