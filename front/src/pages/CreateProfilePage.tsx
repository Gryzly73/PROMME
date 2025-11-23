import { useState, useEffect } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useProfileStore } from '../store/profileStore'
import { useAuthStore } from '../store/authStore'
import { ProfileType, ProfileData } from '../types'
import { validateProfileData } from '../utils/validation'

const profileTypeOptions: { value: ProfileType; label: string }[] = [
  { value: 'job_seeker', label: 'Соискатель' },
  { value: 'employer', label: 'Работодатель' },
  { value: 'university', label: 'Учебное учреждение' },
]

export default function CreateProfilePage() {
  const [type, setType] = useState<ProfileType>('job_seeker')
  const [formData, setFormData] = useState<Partial<ProfileData>>({})
  const [errors, setErrors] = useState<string[]>([])
  const { createProfile, canCreateMore } = useProfileStore()
  const { user } = useAuthStore()
  const navigate = useNavigate()

  useEffect(() => {
    if (!canCreateMore()) {
      navigate('/dashboard')
    }
  }, [canCreateMore, navigate])

  const requiredFields: Record<ProfileType, string[]> = {
    job_seeker: ['name', 'description', 'profession', 'dateOfBirth'],
    employer: ['name', 'description'],
    university: ['name', 'description'],
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setErrors([])

    const validation = validateProfileData(formData, requiredFields[type])
    if (!validation.isValid) {
      setErrors(validation.errors)
      return
    }

    if (!user?.login) {
      setErrors(['Необходимо войти в систему'])
      return
    }

    const profileId = createProfile(type, formData as ProfileData, user.login)
    navigate(`/profile/${profileId}/edit`)
  }

  const handleChange = (field: string, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }))
  }

  return (
    <div className="max-w-2xl mx-auto card">
      <div className="mb-4 flex flex-col sm:flex-row justify-end gap-2">
        <Link
          to="/dashboard"
          className="btn-secondary text-sm text-center"
        >
          Назад
        </Link>
        <Link
          to="/"
          className="btn-secondary text-sm text-center"
        >
          Вернуться в основное меню
        </Link>
      </div>
      <h2 className="text-2xl md:text-3xl font-bold mb-6 text-gray-900">Создать профиль</h2>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Тип профиля
          </label>
          <select
            value={type}
            onChange={(e) => setType(e.target.value as ProfileType)}
            className="input-field"
          >
            {profileTypeOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        {type === 'job_seeker' && (
          <>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Имя *
              </label>
              <input
                type="text"
                value={formData.name || ''}
                onChange={(e) => handleChange('name', e.target.value)}
                className="input-field"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Профессия/Должность *
              </label>
              <input
                type="text"
                value={(formData as any).profession || ''}
                onChange={(e) => handleChange('profession', e.target.value)}
                className="input-field"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Дата рождения *
              </label>
              <input
                type="date"
                value={(formData as any).dateOfBirth || ''}
                onChange={(e) => handleChange('dateOfBirth', e.target.value)}
                className="input-field"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Опыт работы
              </label>
              <input
                type="text"
                value={(formData as any).experience || ''}
                onChange={(e) => handleChange('experience', e.target.value)}
                className="input-field"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Навыки
              </label>
              <textarea
                value={(formData as any).skills || ''}
                onChange={(e) => handleChange('skills', e.target.value)}
                className="input-field"
                rows={3}
              />
            </div>
          </>
        )}

        {type === 'employer' && (
          <>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Название компании *
              </label>
              <input
                type="text"
                value={formData.name || ''}
                onChange={(e) => handleChange('name', e.target.value)}
                className="input-field"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Отрасль
              </label>
              <input
                type="text"
                value={(formData as any).industry || ''}
                onChange={(e) => handleChange('industry', e.target.value)}
                className="input-field"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Количество сотрудников
              </label>
              <input
                type="text"
                value={(formData as any).employeesCount || ''}
                onChange={(e) => handleChange('employeesCount', e.target.value)}
                className="input-field"
              />
            </div>
          </>
        )}

        {type === 'university' && (
          <>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Название учреждения *
              </label>
              <input
                type="text"
                value={formData.name || ''}
                onChange={(e) => handleChange('name', e.target.value)}
                className="input-field"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Тип (ВУЗ, колледж, школа)
              </label>
              <input
                type="text"
                value={(formData as any).institutionType || ''}
                onChange={(e) => handleChange('institutionType', e.target.value)}
                className="input-field"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Специальности/Направления
              </label>
              <textarea
                value={(formData as any).specialties || ''}
                onChange={(e) => handleChange('specialties', e.target.value)}
                className="input-field"
                rows={3}
              />
            </div>
          </>
        )}

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Описание *
          </label>
          <textarea
            value={formData.description || ''}
            onChange={(e) => handleChange('description', e.target.value)}
            className="input-field"
            rows={5}
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Email
          </label>
          <input
            type="email"
            value={formData.email || ''}
            onChange={(e) => handleChange('email', e.target.value)}
            className="input-field"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Телефон
          </label>
          <input
            type="tel"
            value={formData.phone || ''}
            onChange={(e) => handleChange('phone', e.target.value)}
            className="input-field"
          />
        </div>

        {errors.length > 0 && (
          <div className="bg-red-50 border border-red-200 rounded p-3">
            {errors.map((error, index) => (
              <p key={index} className="text-red-600 text-sm">{error}</p>
            ))}
          </div>
        )}

        <div className="flex space-x-4">
          <button type="submit" className="btn-primary flex-1">
            Создать профиль
          </button>
          <button
            type="button"
            onClick={() => navigate('/dashboard')}
            className="btn-secondary"
          >
            Отмена
          </button>
        </div>
      </form>
    </div>
  )
}

