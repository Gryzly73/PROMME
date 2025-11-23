import { useEffect } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/authStore'
import { useProfileStore } from './store/profileStore'
import Layout from './components/Layout'
import HomePage from './pages/HomePage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import CreateProfilePage from './pages/CreateProfilePage'
import EditProfilePage from './pages/EditProfilePage'
import GenerateVideoPage from './pages/GenerateVideoPage'
import PublicProfilePage from './pages/PublicProfilePage'
import ProfilesCatalogPage from './pages/ProfilesCatalogPage'

function PrivateRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" replace />
}

function App() {
  const initialize = useProfileStore((state) => state.initialize)

  useEffect(() => {
    // Инициализируем IndexedDB и мигрируем данные при загрузке приложения
    initialize().catch((error) => {
      console.error('Ошибка при инициализации:', error)
    })
  }, [initialize])

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<HomePage />} />
          <Route path="login" element={<LoginPage />} />
          <Route path="register" element={<RegisterPage />} />
          <Route
            path="dashboard"
            element={
              <PrivateRoute>
                <DashboardPage />
              </PrivateRoute>
            }
          />
          <Route
            path="profile/create"
            element={
              <PrivateRoute>
                <CreateProfilePage />
              </PrivateRoute>
            }
          />
          <Route
            path="profile/:id/edit"
            element={
              <PrivateRoute>
                <EditProfilePage />
              </PrivateRoute>
            }
          />
          <Route
            path="profile/:id/generate"
            element={
              <PrivateRoute>
                <GenerateVideoPage />
              </PrivateRoute>
            }
          />
          <Route path="profile/:id" element={<PublicProfilePage />} />
          <Route path="catalog/:type" element={<ProfilesCatalogPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App

