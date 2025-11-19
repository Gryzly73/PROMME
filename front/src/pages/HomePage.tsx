import { Link } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'

export default function HomePage() {
  const { isAuthenticated } = useAuthStore()

  return (
    <div className="text-center">
      <h1 className="section-title">
        PROMME объединяет работодателей, специалистов и образовательные учреждения
      </h1>
      <p className="section-subtitle">
        Создавайте профессиональные видео-визитки за несколько минут
      </p>

      {!isAuthenticated ? (
        <div className="flex flex-col sm:flex-row gap-4 justify-center items-center mb-16">
          <Link to="/register" className="btn-primary w-full sm:w-auto">
            Начать
          </Link>
          <Link to="/login" className="btn-secondary w-full sm:w-auto">
            Войти
          </Link>
        </div>
      ) : (
        <div className="mb-16">
          <Link to="/dashboard" className="btn-primary inline-block">
            Перейти в личный кабинет
          </Link>
        </div>
      )}

      <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-6 md:gap-8">
        <Link
          to="/catalog/job_seeker"
          className="card-violet cursor-pointer group"
        >
          <h3 className="text-xl md:text-2xl font-bold mb-3 text-white group-hover:text-gray-100 transition-colors">
            Соискатели
          </h3>
          <p className="text-white/90 group-hover:text-white transition-colors">
            Создайте видео-резюме и привлеките внимание работодателей
          </p>
        </Link>
        <Link
          to="/catalog/employer"
          className="card-orange cursor-pointer group"
        >
          <h3 className="text-xl md:text-2xl font-bold mb-3 text-white group-hover:text-gray-100 transition-colors">
            Работодатели
          </h3>
          <p className="text-white/90 group-hover:text-white transition-colors">
            Представьте свою компанию в современном формате
          </p>
        </Link>
        <Link
          to="/catalog/university"
          className="card-violet cursor-pointer group"
        >
          <h3 className="text-xl md:text-2xl font-bold mb-3 text-white group-hover:text-gray-100 transition-colors">
            Учебные учреждения
          </h3>
          <p className="text-white/90 group-hover:text-white transition-colors">
            Расскажите о вашем заведении и программах обучения
          </p>
        </Link>
      </div>
    </div>
  )
}

