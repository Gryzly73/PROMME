import { create } from 'zustand'
import { persist, createJSONStorage } from 'zustand/middleware'

interface AuthState {
  isAuthenticated: boolean
  user: { login: string } | null
  login: (login: string, password: string) => boolean
  logout: () => void
  register: (login: string, password: string) => boolean
  deleteAccount: () => void
}

const STORAGE_KEY = 'promme-auth'

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      isAuthenticated: false,
      user: null,

      login: (login: string, password: string) => {
        // Получаем данные из LocalStorage
        const storedData = localStorage.getItem('promme-data')
        if (!storedData) return false

        const appData = JSON.parse(storedData)
        if (
          appData.user &&
          appData.user.login === login &&
          appData.user.password === password
        ) {
          set({ isAuthenticated: true, user: { login } })
          return true
        }
        return false
      },

      register: (login: string, password: string) => {
        // Проверяем, не существует ли уже пользователь
        const storedData = localStorage.getItem('promme-data')
        if (storedData) {
          const appData = JSON.parse(storedData)
          if (appData.user && appData.user.login === login) {
            return false // Пользователь уже существует
          }
        }

        // Создаем нового пользователя
        const newUser = { login, password }
        const appData = storedData
          ? JSON.parse(storedData)
          : { user: newUser, profiles: [] }
        appData.user = newUser

        localStorage.setItem('promme-data', JSON.stringify(appData))
        set({ isAuthenticated: true, user: { login } })
        return true
      },

      logout: () => {
        set({ isAuthenticated: false, user: null })
      },

      deleteAccount: () => {
        const storedData = localStorage.getItem('promme-data')
        if (storedData) {
          const appData = JSON.parse(storedData)
          const currentLogin = appData.user?.login
          
          // Удаляем только профили текущего пользователя
          if (currentLogin && appData.profiles) {
            appData.profiles = appData.profiles.filter((p: any) => p.owner_login !== currentLogin)
            appData.user = null
            localStorage.setItem('promme-data', JSON.stringify(appData))
          } else {
            localStorage.removeItem('promme-data')
          }
        }
        set({ isAuthenticated: false, user: null })
      },
    }),
    {
      name: STORAGE_KEY,
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        isAuthenticated: state.isAuthenticated,
        user: state.user,
      }),
    }
  )
)

