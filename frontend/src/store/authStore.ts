import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { User, AccountingPeriod } from '@/types'
import { authApi } from '@/services/auth'
import { accountingPeriodApi } from '@/services/finance'

interface AuthState {
  token: string | null
  refreshToken: string | null
  user: User | null
  currentPeriod: AccountingPeriod | null
  setToken: (token: string, refreshToken: string) => void
  setUser: (user: User) => void
  logout: () => void
  refreshCurrentPeriod: () => Promise<void>
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      token: null,
      refreshToken: null,
      user: null,
      currentPeriod: null,

      setToken: (token, refreshToken) => {
        set({ token, refreshToken })
      },

      setUser: (user) => {
        set({ user })
      },

      logout: () => {
        set({ token: null, refreshToken: null, user: null, currentPeriod: null })
      },

      refreshCurrentPeriod: async () => {
        try {
          const period = await accountingPeriodApi.getCurrent()
          set({ currentPeriod: period })
        } catch (error) {
          console.error('Failed to fetch current period:', error)
        }
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        token: state.token,
        refreshToken: state.refreshToken,
        user: state.user,
      }),
    }
  )
)

interface SidebarState {
  collapsed: boolean
  toggleCollapsed: () => void
  setCollapsed: (collapsed: boolean) => void
}

export const useSidebarStore = create<SidebarState>((set) => ({
  collapsed: false,
  toggleCollapsed: () => set((state) => ({ collapsed: !state.collapsed })),
  setCollapsed: (collapsed) => set({ collapsed }),
}))
