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
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">Личный кабинет</h1>
        <div className="flex space-x-2">
          {canCreateMore() ? (
            <Link to="/profile/create" className="btn-primary">
              Создать профиль
            </Link>
          ) : (
            <span className="text-gray-500 text-sm">
              Достигнут лимит профилей (10)
            </span>
          )}
          <Link
            to="/"
            className="btn-secondary"
          >
            Вернуться в основное меню
          </Link>
        </div>
      </div>

      <div className="bg-white p-4 rounded-lg shadow mb-6">
        <p className="text-gray-600">
          Пользователь: <span className="font-semibold">{user?.login}</span>
        </p>
        <button
          onClick={() => setShowDeleteConfirm(!showDeleteConfirm)}
          className="mt-2 text-sm text-red-600 hover:underline"
        >
          Удалить аккаунт
        </button>
        {showDeleteConfirm && (
          <div className="mt-2 p-3 bg-red-50 rounded">
            <p className="text-sm text-red-800 mb-2">
              Это действие нельзя отменить. Все ваши профили будут удалены.
            </p>
            <button onClick={handleDeleteAccount} className="btn-secondary bg-red-600 text-white hover:bg-red-700">
              Подтвердить удаление
            </button>
          </div>
        )}
      </div>

      <div className="space-y-4">
        {profiles.length === 0 ? (
          <div className="bg-white p-8 rounded-lg shadow text-center">
            <p className="text-gray-600 mb-4">У вас пока нет профилей</p>
            {canCreateMore() && (
              <Link to="/profile/create" className="btn-primary">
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
    <div className="bg-white p-6 rounded-lg shadow">
      <div className="flex justify-between items-start">
        <div className="flex-1 flex items-start space-x-4">
          {/* Аватар */}
          {avatarPhoto ? (
            <div className="flex-shrink-0">
              <img
                src={avatarPhoto}
                alt="Аватар"
                className="w-16 h-16 rounded-full object-cover border-2 border-gray-200"
              />
            </div>
          ) : (
            <div className="flex-shrink-0 w-16 h-16 rounded-full bg-gray-200 flex items-center justify-center">
              <span className="text-gray-400 text-2xl">👤</span>
            </div>
          )}
          
          <div className="flex-1">
            <div className="flex items-center space-x-3 mb-2">
              <h3 className="text-xl font-semibold">{profile.data.name}</h3>
              <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded">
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
              <span className="inline-block px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
                Видео готово
              </span>
            )}
          </div>
        </div>
        
        <div className="flex space-x-2 ml-4">
          <Link
            to={`/profile/${profile.id}/edit`}
            className="btn-secondary text-sm"
          >
            Редактировать
          </Link>
          {!profile.video_url ? (
            <Link
              to={`/profile/${profile.id}/generate`}
              className="btn-primary text-sm"
            >
              Генерировать видео
            </Link>
          ) : (
            <>
              <Link
                to={`/profile/${profile.id}/generate`}
                className="btn-secondary text-sm"
              >
                Редактировать видео
              </Link>
              <Link
                to={`/profile/${profile.public_url}`}
                className="btn-primary text-sm"
              >
                Просмотр
              </Link>
            </>
          )}
          <button
            onClick={onDelete}
            className="px-3 py-1 text-sm text-red-600 hover:bg-red-50 rounded"
          >
            Удалить
          </button>
        </div>
      </div>
    </div>
  )
}

