import { useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useProfileStore } from '../store/profileStore'
import { Profile, ProfileType } from '../types'

const profileTypeLabels: Record<ProfileType, string> = {
  job_seeker: 'Соискатели',
  employer: 'Работодатели',
  university: 'Учебные учреждения',
}

export default function ProfilesCatalogPage() {
  const { type } = useParams<{ type: string }>()
  const { loadAllProfiles, allProfiles } = useProfileStore()

  // Загружаем все профили при монтировании и при изменении типа
  useEffect(() => {
    loadAllProfiles().catch((error) => {
      console.error('Ошибка при загрузке профилей:', error)
    })
  }, [loadAllProfiles, type])

  // Вычисляем профили напрямую из allProfiles и type (реактивно)
  // Фильтруем по типу, наличию видео и одобрению
  const profiles = type && (type === 'job_seeker' || type === 'employer' || type === 'university')
    ? allProfiles.filter((p) => {
        // Проверяем все условия строго
        const typeMatch = p.type === type
        const hasVideo = !!p.video_url
        const isApproved = p.video_approved === true
        
        return typeMatch && hasVideo && isApproved
      })
    : []

  if (!type || !(type === 'job_seeker' || type === 'employer' || type === 'university')) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600 mb-4">Неверный тип профиля</p>
        <Link to="/" className="btn-primary">
          На главную
        </Link>
      </div>
    )
  }

  const profileType = type as ProfileType

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-4 flex justify-end">
        <Link
          to="/"
          className="btn-secondary text-sm"
        >
          Вернуться в основное меню
        </Link>
      </div>
      <h1 className="section-title text-left mb-6">{profileTypeLabels[profileType]}</h1>

      {profiles.length === 0 ? (
        <div className="card text-center">
          <p className="text-gray-600 mb-4">Пока нет профилей с видео-визитками</p>
          <Link to="/" className="btn-primary inline-block">
            На главную
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {profiles.map((profile) => (
            <ProfileCard key={profile.id} profile={profile} />
          ))}
        </div>
      )}
    </div>
  )
}

function ProfileCard({ profile }: { profile: Profile }) {
  const avatarPhoto = profile.video_generation?.avatar_photo
  const profession = profile.type === 'job_seeker' 
    ? (profile.data as any).profession 
    : null

  return (
    <Link
      to={`/profile/${profile.public_url}`}
      className="card overflow-hidden hover:border-gray-600 transition-all group block"
    >
      {/* Видео */}
      {profile.video_url && (
        <div className="w-full bg-black flex justify-center items-center">
          <div className="w-[240px] h-[427px] bg-black overflow-hidden">
            <img
              src={profile.video_url}
              alt="Видео-визитка"
              className="w-full h-full object-cover"
            />
          </div>
        </div>
      )}

      {/* Информация */}
      <div className="p-4">
        <div className="flex items-start space-x-3 mb-2">
          {avatarPhoto && (
            <img
              src={avatarPhoto}
              alt="Аватар"
                className="w-12 h-12 rounded-full object-cover border-2 border-gray-300 flex-shrink-0"
            />
          )}
          <div className="flex-1 min-w-0">
            <h3 className="text-lg font-bold text-gray-900 truncate group-hover:text-primary transition-colors">{profile.data.name}</h3>
            {profession && (
              <p className="text-sm text-gray-600 truncate">{profession}</p>
            )}
          </div>
        </div>
        <p className="text-sm text-gray-600 line-clamp-2">{profile.data.description}</p>
      </div>
    </Link>
  )
}

