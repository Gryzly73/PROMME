import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useProfileStore } from '../store/profileStore'
import { Profile } from '../types'

const profileTypeLabels: Record<Profile['type'], string> = {
  job_seeker: 'Соискатель',
  employer: 'Работодатель',
  university: 'Учебное учреждение',
}

export default function PublicProfilePage() {
  const { id } = useParams<{ id: string }>()
  const { getProfileByPublicUrl, getProfile, loadAllProfiles, allProfiles } = useProfileStore()
  const [profile, setProfile] = useState<Profile | null>(null)

  useEffect(() => {
    // Загружаем все профили для публичного доступа
    loadAllProfiles().catch((error) => {
      console.error('Ошибка при загрузке профилей:', error)
    })
  }, [loadAllProfiles])

  useEffect(() => {
    if (id) {
      // Перезагружаем профили перед поиском, чтобы получить актуальные данные
      loadAllProfiles().then(() => {
        // Пробуем найти по public_url или по id
        const foundProfile = getProfileByPublicUrl(id) || getProfile(id)
        if (foundProfile) {
          setProfile(foundProfile)
        }
      }).catch((error) => {
        console.error('Ошибка при загрузке профилей:', error)
      })
    }
  }, [id, getProfileByPublicUrl, getProfile, loadAllProfiles])

  // Также обновляем профиль при изменении allProfiles
  useEffect(() => {
    if (id && allProfiles.length > 0) {
      const foundProfile = getProfileByPublicUrl(id) || getProfile(id)
      if (foundProfile) {
        setProfile(foundProfile)
      }
    }
  }, [allProfiles, id, getProfileByPublicUrl, getProfile])

  if (!profile) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600 mb-4">Профиль не найден</p>
        <Link to="/" className="btn-primary">
          На главную
        </Link>
      </div>
    )
  }

  const shareUrl = `${window.location.origin}/profile/${profile.public_url}`

  const handleShare = async () => {
    if (navigator.share) {
      try {
        await navigator.share({
          title: profile.data.name,
          text: profile.data.description,
          url: shareUrl,
        })
      } catch (err) {
        console.log('Ошибка при попытке поделиться')
      }
    } else {
      // Копируем в буфер обмена
      navigator.clipboard.writeText(shareUrl)
      alert('Ссылка скопирована в буфер обмена!')
    }
  }


  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-4 flex justify-end space-x-2 flex-wrap gap-2">
        <Link
          to="/"
          className="btn-secondary text-sm"
        >
          Вернуться в основное меню
        </Link>
      </div>

      <div className="card overflow-hidden">
        {/* Видео-визитка - уменьшено в 3 раза */}
        {profile.video_url ? (
          <div className="flex justify-center items-center bg-black py-4">
            <div className="w-[240px] h-[427px] bg-black rounded-lg overflow-hidden flex items-center justify-center">
              {profile.video_url && profile.video_url !== '#' ? (
                <img
                  src={profile.video_url}
                  alt="Видео-визитка"
                  className="w-full h-full object-cover"
                />
              ) : (
                <div className="text-white text-center">
                  <div className="text-4xl mb-4">▶</div>
                  <p>Видео-визитка</p>
                  <p className="text-sm text-gray-300 mt-2">
                    {profile.data.name}
                  </p>
                </div>
              )}
            </div>
          </div>
        ) : (
          <div className="flex justify-center items-center bg-gray-100 border border-gray-300 py-4">
            <div className="w-[240px] h-[427px] bg-gray-200 rounded-lg flex items-center justify-center">
              <p className="text-gray-500">Видео не сгенерировано</p>
            </div>
          </div>
        )}

        {/* Текстовое описание */}
        <div className="p-6 md:p-8">
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between mb-4 gap-4">
            <div>
              <h1 className="text-2xl md:text-3xl font-bold mb-2 text-gray-900">{profile.data.name}</h1>
              <span className="px-3 py-1 bg-gray-100 border border-gray-300 text-gray-700 text-sm rounded">
                {profileTypeLabels[profile.type]}
              </span>
            </div>
            <button onClick={handleShare} className="btn-secondary w-full sm:w-auto">
              Поделиться
            </button>
          </div>

          <div className="prose max-w-none mt-6">
            <p className="text-gray-700 whitespace-pre-line">
              {profile.data.description}
            </p>
          </div>

          {/* Дополнительные поля в зависимости от типа */}
          {profile.type === 'job_seeker' && (
            <div className="mt-6 space-y-2 text-gray-700">
              {(profile.data as any).profession && (
                <p>
                  <span className="font-semibold text-gray-900">Профессия:</span>{' '}
                  {(profile.data as any).profession}
                </p>
              )}
              {(profile.data as any).experience && (
                <p>
                  <span className="font-semibold text-gray-900">Опыт:</span>{' '}
                  {(profile.data as any).experience}
                </p>
              )}
              {(profile.data as any).skills && (
                <p>
                  <span className="font-semibold text-gray-900">Навыки:</span>{' '}
                  {(profile.data as any).skills}
                </p>
              )}
            </div>
          )}

          {profile.type === 'employer' && (
            <div className="mt-6 space-y-2 text-gray-700">
              {(profile.data as any).industry && (
                <p>
                  <span className="font-semibold text-gray-900">Отрасль:</span>{' '}
                  {(profile.data as any).industry}
                </p>
              )}
              {(profile.data as any).employeesCount && (
                <p>
                  <span className="font-semibold text-gray-900">Сотрудников:</span>{' '}
                  {(profile.data as any).employeesCount}
                </p>
              )}
            </div>
          )}

          {profile.type === 'university' && (
            <div className="mt-6 space-y-2 text-gray-700">
              {(profile.data as any).institutionType && (
                <p>
                  <span className="font-semibold text-gray-900">Тип:</span>{' '}
                  {(profile.data as any).institutionType}
                </p>
              )}
              {(profile.data as any).specialties && (
                <p>
                  <span className="font-semibold text-gray-900">Специальности:</span>{' '}
                  {(profile.data as any).specialties}
                </p>
              )}
            </div>
          )}

          {/* Контакты */}
          {(profile.data.email || profile.data.phone) && (
            <div className="mt-6 pt-6 border-t">
              <h3 className="font-semibold mb-2">Контакты:</h3>
              {profile.data.email && (
                <p>
                  <span className="font-semibold">Email:</span>{' '}
                  <a
                    href={`mailto:${profile.data.email}`}
                    className="text-blue-600 hover:underline"
                  >
                    {profile.data.email}
                  </a>
                </p>
              )}
              {profile.data.phone && (
                <p>
                  <span className="font-semibold">Телефон:</span>{' '}
                  <a
                    href={`tel:${profile.data.phone}`}
                    className="text-blue-600 hover:underline"
                  >
                    {profile.data.phone}
                  </a>
                </p>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

