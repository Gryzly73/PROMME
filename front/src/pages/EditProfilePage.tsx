import { useState, useEffect } from 'react'
import { useNavigate, useParams, Link } from 'react-router-dom'
import { useProfileStore } from '../store/profileStore'
import { useAuthStore } from '../store/authStore'
import { ProfileData, ProfileType } from '../types'
import { validateProfileData } from '../utils/validation'

export default function EditProfilePage() {
  const { id } = useParams<{ id: string }>()
  const { getProfile, updateProfile, loadProfiles } = useProfileStore()
  const { user } = useAuthStore()
  const navigate = useNavigate()
  const [formData, setFormData] = useState<Partial<ProfileData>>({})
  const [errors, setErrors] = useState<string[]>([])

  useEffect(() => {
    if (user?.login) {
      loadProfiles(user.login).catch((error) => {
        console.error('Ошибка при загрузке профилей:', error)
      })
    }
  }, [loadProfiles, user?.login])

  useEffect(() => {
    if (id) {
      const profile = getProfile(id)
      if (profile) {
        setFormData(profile.data)
      } else {
        navigate('/dashboard')
      }
    }
  }, [id, getProfile, navigate])

  const profile = id ? getProfile(id) : null
  if (!profile) return null

  const requiredFields: Record<ProfileType, string[]> = {
    job_seeker: ['name', 'description', 'profession', 'dateOfBirth'],
    employer: ['name', 'description'],
    university: ['name', 'description'],
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setErrors([])

    const validation = validateProfileData(formData, requiredFields[profile.type])
    if (!validation.isValid) {
      setErrors(validation.errors)
      return
    }

    if (id) {
      try {
        await updateProfile(id, { data: formData as ProfileData })
        navigate('/dashboard')
      } catch (error) {
        console.error('Ошибка при обновлении профиля:', error)
        setErrors(['Ошибка при сохранении профиля. Попробуйте еще раз.'])
      }
    }
  }

  const handleChange = (field: string, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }))
  }

  return (
    <div className="max-w-2xl mx-auto bg-white p-8 rounded-lg shadow-md">
      <div className="mb-4 flex justify-end space-x-2">
        <Link
          to="/dashboard"
          className="btn-secondary text-sm"
        >
          Назад
        </Link>
        <Link
          to="/"
          className="btn-secondary text-sm"
        >
          Вернуться в основное меню
        </Link>
      </div>
      <h2 className="text-2xl font-bold mb-6">Редактировать профиль</h2>

      <form onSubmit={handleSubmit} className="space-y-4">
        {profile.type === 'job_seeker' && (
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

        {profile.type === 'employer' && (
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

        {profile.type === 'university' && (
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
            Сохранить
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

