import { Link } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'

export default function HomePage() {
  const { isAuthenticated } = useAuthStore()

  return (
    <div className="text-center">
      <h1 className="text-4xl font-bold text-gray-900 mb-4">
        PROMME объединяет работодателей, специалистов и образовательные учреждения
      </h1>
      <p className="text-xl text-gray-600 mb-8">
        Создавайте профессиональные видео-визитки за несколько минут
      </p>

      {!isAuthenticated ? (
        <div className="space-x-4">
          <Link to="/register" className="btn-primary text-lg px-8 py-3">
            Начать
          </Link>
          <Link to="/login" className="btn-secondary text-lg px-8 py-3">
            Войти
          </Link>
        </div>
      ) : (
        <Link to="/dashboard" className="btn-primary text-lg px-8 py-3">
          Перейти в личный кабинет
        </Link>
      )}

      <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-8">
        <Link
          to="/catalog/job_seeker"
          className="bg-white p-6 rounded-lg shadow hover:shadow-lg transition-shadow cursor-pointer"
        >
          <h3 className="text-xl font-semibold mb-2">Соискатели</h3>
          <p className="text-gray-600">
            Создайте видео-резюме и привлеките внимание работодателей
          </p>
        </Link>
        <Link
          to="/catalog/employer"
          className="bg-white p-6 rounded-lg shadow hover:shadow-lg transition-shadow cursor-pointer"
        >
          <h3 className="text-xl font-semibold mb-2">Работодатели</h3>
          <p className="text-gray-600">
            Представьте свою компанию в современном формате
          </p>
        </Link>
        <Link
          to="/catalog/university"
          className="bg-white p-6 rounded-lg shadow hover:shadow-lg transition-shadow cursor-pointer"
        >
          <h3 className="text-xl font-semibold mb-2">Учебные учреждения</h3>
          <p className="text-gray-600">
            Расскажите о вашем заведении и программах обучения
          </p>
        </Link>
      </div>
    </div>
  )
}

