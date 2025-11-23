import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { useProfileStore } from '../store/profileStore'
import { Profile, ProfileType } from '../types'

const profileTypeLabels: Record<ProfileType, string> = {
  job_seeker: 'Соискатель',
  employer: 'Работодатель',
  university: 'Учебное учреждение',
}

export default function DashboardPage() {
  const { user, deleteAccount } = useAuthStore()
  const { profiles, loadProfiles, deleteProfile, canCreateMore } = useProfileStore()
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    if (user?.login) {
      loadProfiles(user.login).catch((error) => {
        console.error('Ошибка при загрузке профилей:', error)
      })
    }
  }, [loadProfiles, user?.login])

  const handleDeleteProfile = async (id: string) => {
    if (window.confirm('Вы уверены, что хотите удалить этот профиль?')) {
      try {
        await deleteProfile(id)
      } catch (error) {
        console.error('Ошибка при удалении профиля:', error)
        alert('Ошибка при удалении профиля. Попробуйте еще раз.')
      }
    }
  }

  const handleDeleteAccount = () => {
    if (window.confirm('Вы уверены, что хотите удалить аккаунт? Все данные будут потеряны.')) {
      deleteAccount()
      navigate('/')
    }
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 gap-4">
        <h1 className="section-title text-left mb-0">Личный кабинет</h1>
        <div className="flex flex-col sm:flex-row gap-2 w-full sm:w-auto">
          {canCreateMore() ? (
            <Link to="/profile/create" className="btn-primary text-center">
              Создать профиль
            </Link>
          ) : (
            <span className="text-gray-600 text-sm py-3 text-center sm:text-left">
              Достигнут лимит профилей (10)
            </span>
          )}
          <Link
            to="/"
            className="btn-secondary text-center"
          >
            Вернуться в основное меню
          </Link>
        </div>
      </div>

      <div className="card mb-6">
        <p className="text-gray-700">
          Пользователь: <span className="font-semibold text-gray-900">{user?.login}</span>
        </p>
        <button
          onClick={() => setShowDeleteConfirm(!showDeleteConfirm)}
          className="mt-2 text-sm text-red-600 hover:text-red-700 transition-colors"
        >
          Удалить аккаунт
        </button>
        {showDeleteConfirm && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-sm text-red-800 mb-3">
              Это действие нельзя отменить. Все ваши профили будут удалены.
            </p>
            <button onClick={handleDeleteAccount} className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 transition-colors text-sm font-medium">
              Подтвердить удаление
            </button>
          </div>
        )}
      </div>

      <div className="space-y-4">
        {profiles.length === 0 ? (
          <div className="card text-center">
            <p className="text-gray-600 mb-4">У вас пока нет профилей</p>
            {canCreateMore() && (
              <Link to="/profile/create" className="btn-primary inline-block">
                Создать первый профиль
              </Link>
            )}
          </div>
        ) : (
          profiles.map((profile) => (
            <ProfileCard
              key={profile.id}
              profile={profile}
              onDelete={() => handleDeleteProfile(profile.id)}
            />
          ))
        )}
      </div>
    </div>
  )
}

function ProfileCard({ profile, onDelete }: { profile: Profile; onDelete: () => void }) {
  // Получаем аватар из video_generation
  const avatarPhoto = profile.video_generation?.avatar_photo
  
  // Получаем профессию для соискателя
  const profession = profile.type === 'job_seeker' 
    ? (profile.data as any).profession 
    : null

  return (
    <div className="card">
      <div className="flex flex-col md:flex-row justify-between items-start gap-4">
        <div className="flex-1 flex items-start space-x-4 w-full">
          {/* Аватар */}
          {avatarPhoto ? (
            <div className="flex-shrink-0">
              <img
                src={avatarPhoto}
                alt="Аватар"
                className="w-16 h-16 rounded-full object-cover border-2 border-gray-300"
              />
            </div>
          ) : (
            <div className="flex-shrink-0 w-16 h-16 rounded-full bg-gray-200 border-2 border-gray-300 flex items-center justify-center">
              <span className="text-gray-400 text-2xl">👤</span>
            </div>
          )}
          
          <div className="flex-1 min-w-0">
            <div className="flex flex-wrap items-center gap-2 mb-2">
              <h3 className="text-xl font-bold text-gray-900">{profile.data.name}</h3>
              <span className="px-2 py-1 bg-gray-100 border border-gray-300 text-gray-700 text-xs rounded">
                {profileTypeLabels[profile.type]}
              </span>
            </div>
            
            {/* Профессия для соискателя */}
            {profession && (
              <p className="text-gray-700 font-medium text-sm mb-1">
                {profession}
              </p>
            )}
            
            {/* Описание */}
            <p className="text-gray-600 text-sm mb-2 line-clamp-2">
              {profile.data.description}
            </p>
            
            {/* Статус видео */}
            {profile.video_url && (
              <span className="inline-block px-2 py-1 bg-green-100 border border-green-300 text-green-700 text-xs rounded">
                Видео готово
              </span>
            )}
          </div>
        </div>
        
        <div className="flex flex-wrap gap-2 w-full md:w-auto">
          <Link
            to={`/profile/${profile.id}/edit`}
            className="btn-outline text-sm flex-1 md:flex-none text-center"
          >
            Редактировать
          </Link>
          {!profile.video_url ? (
            <Link
              to={`/profile/${profile.id}/generate`}
              className="btn-primary text-sm flex-1 md:flex-none text-center"
            >
              Генерировать видео
            </Link>
          ) : (
            <>
              <Link
                to={`/profile/${profile.id}/generate`}
                className="btn-outline text-sm flex-1 md:flex-none text-center"
              >
                Редактировать видео
              </Link>
              <Link
                to={`/profile/${profile.public_url}`}
                className="btn-primary text-sm flex-1 md:flex-none text-center"
              >
                Просмотр
              </Link>
            </>
          )}
          <button
            onClick={onDelete}
            className="px-3 py-2 text-sm text-red-600 hover:text-red-700 hover:bg-red-50 rounded transition-colors"
          >
            Удалить
          </button>
        </div>
      </div>
    </div>
  )
}

