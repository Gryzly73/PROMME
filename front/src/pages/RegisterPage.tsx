import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'

export default function RegisterPage() {
  const [login, setLogin] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const { register } = useAuthStore()
  const navigate = useNavigate()

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setError('')

    if (!login.trim() || !password.trim()) {
      setError('Заполните все поля')
      return
    }

    if (password.length < 1) {
      setError('Пароль должен содержать хотя бы 1 символ')
      return
    }

    if (register(login, password)) {
      navigate('/dashboard')
    } else {
      setError('Пользователь с таким логином уже существует')
    }
  }

  return (
    <div className="max-w-md mx-auto card">
      <div className="mb-4 flex justify-end">
        <Link
          to="/"
          className="btn-secondary text-sm"
        >
          Вернуться в основное меню
        </Link>
      </div>
      <h2 className="text-2xl md:text-3xl font-bold mb-6 text-center text-gray-900">Регистрация</h2>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="login" className="block text-sm font-medium text-gray-700 mb-1">
            Логин (email)
          </label>
          <input
            id="login"
            type="text"
            value={login}
            onChange={(e) => setLogin(e.target.value)}
            className="input-field"
            placeholder="Введите логин"
          />
        </div>

        <div>
          <label htmlFor="password" className="block text-sm font-medium text-gray-700 mb-1">
            Пароль
          </label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="input-field"
            placeholder="Введите пароль"
          />
        </div>

        {error && (
          <div className="text-red-600 text-sm bg-red-50 border border-red-200 p-3 rounded">{error}</div>
        )}

        <button type="submit" className="btn-primary w-full">
          Зарегистрироваться
        </button>
      </form>

      <p className="mt-4 text-center text-sm text-gray-600">
        Уже есть аккаунт?{' '}
        <Link to="/login" className="text-primary hover:text-primary-dark transition-colors underline">
          Войти
        </Link>
      </p>
    </div>
  )
}

