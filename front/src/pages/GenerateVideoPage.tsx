import { useState, useEffect } from 'react'
import { useNavigate, useParams, Link, useLocation } from 'react-router-dom'
import { useProfileStore } from '../store/profileStore'
import { useAuthStore } from '../store/authStore'
import { VideoVariant, VideoGenerationHistory, VideoGenerationData } from '../types'
import { v4 as uuidv4 } from 'uuid'
import { fileToBase64, createImagePreview, validateImageSize, validateImageType } from '../utils/imageUtils'
import { createVideoBlob } from '../utils/videoGenerator'

const MAX_ADDITIONAL_PHOTOS = 8

export default function GenerateVideoPage() {
  const { id } = useParams<{ id: string }>()
  const { getProfile, updateProfile, loadProfiles, loadAllProfiles } = useProfileStore()
  const { user } = useAuthStore()
  const navigate = useNavigate()
  const location = useLocation()
  
  // Состояние для фото
  const [avatarPhoto, setAvatarPhoto] = useState<File | null>(null)
  const [avatarPreview, setAvatarPreview] = useState<string | null>(null)
  const [additionalPhotos, setAdditionalPhotos] = useState<File[]>([])
  const [additionalPreviews, setAdditionalPreviews] = useState<string[]>([])
  
  // Состояние для текста
  const [descriptionText, setDescriptionText] = useState('')
  
  // Состояние для генерации
  const [isGenerating, setIsGenerating] = useState(false)
  const [progress, setProgress] = useState(0)
  const [generatedVideos, setGeneratedVideos] = useState<VideoVariant[]>([])
  const [selectedVideoId, setSelectedVideoId] = useState<string | null>(null)
  
  // Состояние для режима редактирования
  const [isEditMode, setIsEditMode] = useState(false)
  const [currentVideoUrl, setCurrentVideoUrl] = useState<string | null>(null)
  const [showHistory, setShowHistory] = useState(false)
  const [historyVideos, setHistoryVideos] = useState<VideoVariant[]>([])
  const [isEditingDescription, setIsEditingDescription] = useState(false)
  const [hasNewGeneratedVideos, setHasNewGeneratedVideos] = useState(false) // Флаг новых сгенерированных видео

  const profile = id ? getProfile(id) : null

  const getVideoGenerationBase = (
    overrides: Partial<VideoGenerationData> = {}
  ): VideoGenerationData => {
    const baseDescription =
      profile?.video_generation?.description_text ||
      profile?.data.description ||
      ''

    const base: VideoGenerationData = {
      avatar_photo: profile?.video_generation?.avatar_photo,
      additional_photos: profile?.video_generation?.additional_photos,
      description_text: baseDescription,
      generated_videos: profile?.video_generation?.generated_videos,
      selected_video_id: profile?.video_generation?.selected_video_id,
      history: profile?.video_generation?.history,
    }

    return {
      ...base,
      ...overrides,
      description_text: overrides.description_text ?? base.description_text,
    }
  }

  // Загружаем профили текущего пользователя
  useEffect(() => {
    if (user?.login) {
      loadProfiles(user.login).catch((error) => {
        console.error('Ошибка при загрузке профилей:', error)
      })
    }
  }, [loadProfiles, user?.login])

  // Проверяем, нужно ли показать историю из state
  useEffect(() => {
    if (location.state && (location.state as any).showHistory) {
      setShowHistory(true)
    }
  }, [location.state])

  useEffect(() => {
    if (profile) {
      // Восстанавливаем описание
      const description = profile.video_generation?.description_text || profile.data.description || ''
      setDescriptionText(description)
      
      // Проверяем, есть ли уже созданное видео
      if (profile.video_url && profile.video_generation) {
        setIsEditMode(true)
        setCurrentVideoUrl(profile.video_url)
        
        // ВОССТАНАВЛИВАЕМ ФОТО - всегда из video_generation, если они есть
        if (profile.video_generation.avatar_photo) {
          setAvatarPreview(profile.video_generation.avatar_photo)
        } else {
          // Если фото нет в video_generation, сбрасываем
          setAvatarPreview(null)
        }
        
        if (profile.video_generation.additional_photos && profile.video_generation.additional_photos.length > 0) {
          setAdditionalPreviews(profile.video_generation.additional_photos)
        } else {
          // Если фото нет в video_generation, сбрасываем
          setAdditionalPreviews([])
        }
        
        // Восстанавливаем текущие варианты видео (старые сохраненные, не новые)
        if (profile.video_generation.generated_videos) {
          setGeneratedVideos(profile.video_generation.generated_videos)
          setSelectedVideoId(profile.video_generation.selected_video_id || null)
          setHasNewGeneratedVideos(false) // Это старые сохраненные видео
        }
        
        // Собираем все варианты из истории для выбора
        if (profile.video_generation.history) {
          const allHistoryVideos: VideoVariant[] = []
          profile.video_generation.history.forEach((historyItem) => {
            allHistoryVideos.push(...historyItem.generated_videos)
          })
          setHistoryVideos(allHistoryVideos)
        }
      } else if (profile.video_generation) {
        // Есть данные генерации, но видео не выбрано
        if (profile.video_generation.avatar_photo) {
          setAvatarPreview(profile.video_generation.avatar_photo)
        } else {
          setAvatarPreview(null)
        }
        
        if (profile.video_generation.additional_photos && profile.video_generation.additional_photos.length > 0) {
          setAdditionalPreviews(profile.video_generation.additional_photos)
        } else {
          setAdditionalPreviews([])
        }
        
        if (profile.video_generation.generated_videos) {
          setGeneratedVideos(profile.video_generation.generated_videos)
          setSelectedVideoId(profile.video_generation.selected_video_id || null)
          setHasNewGeneratedVideos(false) // Это старые сохраненные видео
        }
      } else {
        // Нет video_generation - сбрасываем все
        setAvatarPreview(null)
        setAdditionalPreviews([])
        setDescriptionText(profile.data.description || '')
      }
    } else {
      navigate('/dashboard')
    }
  }, [profile?.id, profile?.video_generation?.avatar_photo, profile?.video_generation?.additional_photos, profile?.video_url, navigate])

  if (!profile) return null

  // Замена аватара
  const handleAvatarChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    if (!validateImageType(file)) {
      alert('Поддерживаются только изображения: JPEG, PNG, WebP')
      return
    }

    if (!validateImageSize(file, 10)) {
      alert('Размер изображения не должен превышать 10 МБ')
      return
    }

    setAvatarPhoto(file)
    const preview = await createImagePreview(file)
    setAvatarPreview(preview)
  }

  // Добавление дополнительных фото
  const handleAdditionalPhotosChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || [])
    if (files.length === 0) return

    // Проверяем лимит
    const currentCount = additionalPreviews.length
    if (currentCount + files.length > MAX_ADDITIONAL_PHOTOS) {
      alert(`Максимум ${MAX_ADDITIONAL_PHOTOS} дополнительных фото. У вас уже ${currentCount}.`)
      return
    }

    const validFiles: File[] = []
    const previews: string[] = []

    for (const file of files) {
      if (!validateImageType(file)) {
        alert(`Файл ${file.name} не является изображением`)
        continue
      }
      if (!validateImageSize(file, 10)) {
        alert(`Файл ${file.name} слишком большой (макс. 10 МБ)`)
        continue
      }
      validFiles.push(file)
      const preview = await createImagePreview(file)
      previews.push(preview)
    }

    setAdditionalPhotos((prev) => [...prev, ...validFiles])
    setAdditionalPreviews((prev) => [...prev, ...previews])
  }

  // Удаление дополнительного фото с подтверждением
  const removeAdditionalPhoto = (index: number) => {
    if (!window.confirm('Вы уверены, что хотите удалить это фото?')) {
      return
    }

    // Определяем, это новое фото или сохраненное
    const savedCount = profile.video_generation?.additional_photos?.length || 0
    
    if (index < savedCount) {
      // Удаляем сохраненное фото
      const newSavedPhotos = (profile.video_generation?.additional_photos || []).filter((_, i) => i !== index)
      setAdditionalPreviews((prev) => {
        const newPreviews = [...prev]
        newPreviews.splice(index, 1)
        return newPreviews
      })
      // Обновляем в профиле
      if (id && profile.video_generation) {
        updateProfile(id, {
          video_generation: {
            ...profile.video_generation,
            additional_photos: newSavedPhotos,
          },
        }).catch((error) => {
          console.error('Ошибка при сохранении фото:', error)
        })
      }
    } else {
      // Удаляем новое фото
      const newPhotoIndex = index - savedCount
      setAdditionalPhotos((prev) => prev.filter((_, i) => i !== newPhotoIndex))
      setAdditionalPreviews((prev) => {
        const newPreviews = [...prev]
        newPreviews.splice(index, 1)
        return newPreviews
      })
    }
  }

  // Удаление аватара с подтверждением
  const removeAvatar = () => {
    if (!window.confirm('Вы уверены, что хотите удалить фото аватара?')) {
      return
    }
    setAvatarPhoto(null)
    setAvatarPreview(null)
  }

  // Генерация видео
  const handleGenerate = async () => {
    setIsGenerating(true)
    setProgress(0)

    // ВАЖНО: Сохраняем текущие фото в профиль ПЕРЕД генерацией
    // Запускаем сохранение в фоне, не блокируя генерацию
    if (id && profile) {
      // Сохраняем фото асинхронно, не ожидая завершения
      (async () => {
        try {
          // Конвертируем новые файлы в base64, если есть
          let avatarToSave = profile.video_generation?.avatar_photo
          if (avatarPhoto) {
            avatarToSave = await fileToBase64(avatarPhoto)
            setAvatarPreview(avatarToSave)
          } else if (avatarPreview) {
            avatarToSave = avatarPreview
          }
          
          // Берем фото из состояния additionalPreviews (там уже все фото - и старые, и новые)
          // Конвертируем только НОВЫЕ файлы (которые еще не в base64) в base64
          const newAdditionalPhotosBase64 = additionalPhotos.length > 0
            ? await Promise.all(additionalPhotos.map((file) => fileToBase64(file)))
            : []
          
          // Объединяем: сначала все фото из previews (уже в base64), потом новые конвертированные
          // additionalPreviews уже содержит все фото (и старые из профиля, и новые загруженные)
          const allAdditionalPhotos = [...additionalPreviews, ...newAdditionalPhotosBase64].slice(0, MAX_ADDITIONAL_PHOTOS)
          
          // Обновляем состояние previews
          setAdditionalPreviews(allAdditionalPhotos)
          
          // Сохраняем фото в профиль
          await updateProfile(id, {
            video_generation: {
              ...(profile.video_generation || {}),
              avatar_photo: avatarToSave,
              additional_photos: allAdditionalPhotos,
              description_text: descriptionText,
            },
          })
        } catch (error: any) {
          console.error('Ошибка при сохранении фото:', error)
          if (error.name === 'QuotaExceededError' || error.message?.includes('хранилище')) {
            alert('Недостаточно места в хранилище браузера. Пожалуйста, удалите старые профили или очистите историю генераций.')
          }
        }
      })()
    }

    // Имитация генерации (5 секунд)
    const interval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval)
          return 100
        }
        return prev + 20
      })
    }, 1000)

    setTimeout(async () => {
      clearInterval(interval)
      
      try {
        // Генерируем 3 фиктивных видео
        const videoPromises = [1, 2, 3].map(async (variant) => {
          const videoUrl = await createVideoBlob(240, 427, variant)
          return {
            id: uuidv4(),
            url: videoUrl,
            selected: false,
            generated_at: new Date().toISOString(),
          }
        })

        const videos = await Promise.all(videoPromises)
        setGeneratedVideos(videos)
        setSelectedVideoId(null) // Сбрасываем выбор
        setHasNewGeneratedVideos(true) // Это новые сгенерированные видео
        setIsGenerating(false)
        setProgress(100)
      } catch (error) {
        console.error('Ошибка при генерации видео:', error)
        setIsGenerating(false)
        setProgress(0)
        alert('Произошла ошибка при генерации видео. Попробуйте еще раз.')
      }
    }, 5000)
  }

  // Выбор видео
  const handleSelectVideo = (videoId: string) => {
    setSelectedVideoId(videoId)
    setGeneratedVideos((prev) =>
      prev.map((v) => ({ ...v, selected: v.id === videoId }))
    )
  }

  // Выбор видео из истории
  const handleSelectHistoryVideo = async (videoId: string) => {
    const historyVideo = historyVideos.find((v) => v.id === videoId)
    if (historyVideo && id && profile) {
      try {
        await updateProfile(id, {
          video_url: historyVideo.url,
          video_approved: true,
          video_generation: getVideoGenerationBase({
            selected_video_id: videoId,
          }),
        })
        navigate(`/profile/${profile.public_url}`)
      } catch (error) {
        console.error('Ошибка при выборе видео из истории:', error)
        alert('Ошибка при сохранении. Попробуйте еще раз.')
      }
    }
  }

  // Подтверждение выбора видео (для режима редактирования)
  const handleConfirmVideoSelection = async () => {
    if (!selectedVideoId) {
      alert('Выберите видео')
      return
    }

    if (!window.confirm('Вы уверены, что хотите заменить текущее видео на выбранное? Текущее видео будет сохранено в истории.')) {
      return
    }

    const selectedVideo = generatedVideos.find((v) => v.id === selectedVideoId)
    if (selectedVideo && id && profile) {
      // Конвертируем новые изображения в base64, если есть новые файлы
      const newAvatarBase64 = avatarPhoto 
        ? await fileToBase64(avatarPhoto) 
        : (avatarPreview || profile.video_generation?.avatar_photo)
      
      // ВАЖНО: Берем фото из состояния additionalPreviews (там уже все фото - и старые, и новые)
      // Конвертируем только НОВЫЕ файлы (которые еще не в base64) в base64
      const newAdditionalPhotosBase64 = additionalPhotos.length > 0
        ? await Promise.all(additionalPhotos.map((file) => fileToBase64(file)))
        : []
      
      // Объединяем: сначала все фото из previews (уже в base64), потом новые конвертированные
      // additionalPreviews уже содержит все фото (и старые из профиля, и новые загруженные)
      const allAdditionalPhotos = [...additionalPreviews, ...newAdditionalPhotosBase64].slice(0, MAX_ADDITIONAL_PHOTOS)

      // Сохраняем текущее видео в историю, если оно есть
      const currentHistory = profile.video_generation?.history || []
      let updatedHistory = [...currentHistory]

      // Если есть текущее видео, добавляем его в историю
      if (profile.video_url && profile.video_generation?.selected_video_id) {
        const currentVideoHistoryItem: VideoGenerationHistory = {
          id: uuidv4(),
          generated_at: new Date().toISOString(),
          avatar_photo: profile.video_generation.avatar_photo,
          additional_photos: profile.video_generation.additional_photos,
          description_text: profile.video_generation.description_text || profile.data.description || '',
          generated_videos: [{
            id: profile.video_generation.selected_video_id,
            url: profile.video_url,
            selected: true,
            generated_at: profile.updated_at || profile.created_at,
          }],
          selected_video_id: profile.video_generation.selected_video_id,
        }
        updatedHistory = [...updatedHistory, currentVideoHistoryItem]
      }

      // Сохраняем новое выбранное видео как актуальное
      const profileUpdate = {
        video_url: selectedVideo.url,
        video_approved: true,
        video_generation: {
          avatar_photo: newAvatarBase64,
          additional_photos: allAdditionalPhotos,
          description_text: descriptionText,
          generated_videos: [selectedVideo],
          selected_video_id: selectedVideoId,
          history: updatedHistory,
        },
      }
      
      console.log('Сохранение видео (перегенерация):', { id, video_url: selectedVideo.url, profileUpdate })
      try {
        await updateProfile(id, profileUpdate)
        setHasNewGeneratedVideos(false) // После сохранения это уже не новые видео
        
        // Небольшая задержка перед навигацией, чтобы данные успели сохраниться
        setTimeout(() => {
          navigate(`/profile/${profile.public_url}`)
        }, 100)
      } catch (error: any) {
        console.error('Ошибка при сохранении видео (перегенерация):', error)
        if (error.name === 'QuotaExceededError' || error.message?.includes('хранилище')) {
          alert('Недостаточно места в хранилище браузера. Пожалуйста, удалите старые профили или очистите историю генераций.')
        } else {
          alert('Ошибка при сохранении видео. Попробуйте еще раз.')
        }
      }
    }
  }

  // Сохранение - сохраняем только выбранное видео (для первой генерации)
  const handleSave = async () => {
    if (!selectedVideoId) {
      alert('Выберите видео')
      return
    }

    // Запрашиваем подтверждение выбора
    if (!window.confirm('Вы уверены, что хотите сохранить выбранное видео?')) {
      return
    }

    const selectedVideo = generatedVideos.find((v) => v.id === selectedVideoId)
    if (selectedVideo && id && profile) {
      // Конвертируем новые изображения в base64, если есть новые файлы
      const newAvatarBase64 = avatarPhoto 
        ? await fileToBase64(avatarPhoto) 
        : (avatarPreview || profile.video_generation?.avatar_photo)
      
      // ВАЖНО: Берем фото из состояния additionalPreviews (там уже все фото - и старые, и новые)
      // Конвертируем только НОВЫЕ файлы (которые еще не в base64) в base64
      const newAdditionalPhotosBase64 = additionalPhotos.length > 0
        ? await Promise.all(additionalPhotos.map((file) => fileToBase64(file)))
        : []
      
      // Объединяем: сначала все фото из previews (уже в base64), потом новые конвертированные
      // additionalPreviews уже содержит все фото (и старые из профиля, и новые загруженные)
      const allAdditionalPhotos = [...additionalPreviews, ...newAdditionalPhotosBase64].slice(0, MAX_ADDITIONAL_PHOTOS)

      // Сохраняем только выбранное видео в историю
      const currentHistory = profile.video_generation?.history || []
      const newHistoryItem: VideoGenerationHistory = {
        id: uuidv4(),
        generated_at: new Date().toISOString(),
        avatar_photo: newAvatarBase64,
        additional_photos: allAdditionalPhotos,
        description_text: descriptionText,
        generated_videos: [selectedVideo], // Сохраняем только выбранное
        selected_video_id: selectedVideoId,
      }

      // Сохраняем новое выбранное видео как актуальное
      const profileUpdate = {
        video_url: selectedVideo.url,
        video_approved: true,
        video_generation: {
          avatar_photo: newAvatarBase64,
          additional_photos: allAdditionalPhotos,
          description_text: descriptionText,
          generated_videos: [selectedVideo], // Сохраняем только выбранное
          selected_video_id: selectedVideoId,
          history: [...currentHistory, newHistoryItem],
        },
      }
      
      console.log('Сохранение видео (первая генерация):', { id, video_url: selectedVideo.url, profileUpdate })
      try {
        await updateProfile(id, profileUpdate)
        setHasNewGeneratedVideos(false) // После сохранения это уже не новые видео
        
        // Перезагружаем профили перед навигацией, чтобы убедиться, что данные актуальны
        if (user?.login) {
          await loadProfiles(user.login)
        }
        await loadAllProfiles()
        
        // Небольшая задержка перед навигацией, чтобы данные успели сохраниться
        setTimeout(() => {
          navigate(`/profile/${profile.public_url}`)
        }, 200)
      } catch (error: any) {
        console.error('Ошибка при сохранении видео:', error)
        if (error.name === 'QuotaExceededError' || error.message?.includes('хранилище')) {
          alert('Недостаточно места в хранилище браузера. Пожалуйста, удалите старые профили или очистите историю генераций.')
        } else {
          alert('Ошибка при сохранении видео. Попробуйте еще раз.')
        }
      }
    }
  }

  // Удаление текущего видео
  const handleDeleteCurrentVideo = async () => {
    if (window.confirm('Вы уверены, что хотите удалить текущее видео? Это действие нельзя отменить.')) {
      if (id) {
        try {
          await updateProfile(id, {
            video_url: undefined,
            video_approved: false,
            video_generation: getVideoGenerationBase({
              generated_videos: undefined,
              selected_video_id: undefined,
            }),
          })
          setCurrentVideoUrl(null)
          setIsEditMode(false)
          setGeneratedVideos([])
          setSelectedVideoId(null)
        } catch (error) {
          console.error('Ошибка при удалении видео:', error)
          alert('Ошибка при удалении видео. Попробуйте еще раз.')
        }
      }
    }
  }

  // Удаление видео из истории
  const handleDeleteHistoryVideo = async (historyId: string) => {
    if (window.confirm('Вы уверены, что хотите удалить это видео из истории?')) {
      if (id && profile.video_generation?.history) {
        const updatedHistory = profile.video_generation.history.filter((h) => h.id !== historyId)
        const updatedHistoryVideos = historyVideos.filter((v) => {
          // Находим историю, к которой относится это видео
          const historyItem = profile.video_generation?.history?.find((h) => 
            h.generated_videos.some((gv) => gv.id === v.id)
          )
          return historyItem?.id !== historyId
        })
        
        try {
          await updateProfile(id, {
            video_generation: getVideoGenerationBase({
              history: updatedHistory,
            }),
          })
          setHistoryVideos(updatedHistoryVideos)
        } catch (error) {
          console.error('Ошибка при удалении видео из истории:', error)
          alert('Ошибка при удалении. Попробуйте еще раз.')
        }
      }
    }
  }

  // Очистка истории
  const handleClearHistory = async () => {
    if (window.confirm('Вы уверены, что хотите очистить всю историю генераций?')) {
      if (id && profile.video_generation) {
        try {
          await updateProfile(id, {
            video_generation: getVideoGenerationBase({
              history: [],
            }),
          })
          setHistoryVideos([])
          setShowHistory(false)
        } catch (error) {
          console.error('Ошибка при очистке истории:', error)
          alert('Ошибка при очистке истории. Попробуйте еще раз.')
        }
      }
    }
  }

  // Сохранение изменений описания
  const handleSaveDescription = async () => {
    if (id && profile) {
      // Конвертируем новые изображения в base64, если есть новые файлы
      let newAvatarBase64 = profile.video_generation?.avatar_photo
      if (avatarPhoto) {
        newAvatarBase64 = await fileToBase64(avatarPhoto)
      } else if (avatarPreview) {
        newAvatarBase64 = avatarPreview
      }
      
      // ВАЖНО: Берем фото из состояния additionalPreviews (там уже все фото - и старые, и новые)
      // Конвертируем только НОВЫЕ файлы (которые еще не в base64) в base64
      const newAdditionalPhotosBase64 = additionalPhotos.length > 0
        ? await Promise.all(additionalPhotos.map((file) => fileToBase64(file)))
        : []
      
      // Объединяем: сначала все фото из previews (уже в base64), потом новые конвертированные
      // additionalPreviews уже содержит все фото (и старые из профиля, и новые загруженные)
      const allAdditionalPhotos = [...additionalPreviews, ...newAdditionalPhotosBase64].slice(0, MAX_ADDITIONAL_PHOTOS)

      // Сохраняем описание и фото
      const updatedVideoGeneration = {
        ...(profile.video_generation || {}),
        avatar_photo: newAvatarBase64,
        additional_photos: allAdditionalPhotos,
        description_text: descriptionText,
      }

      await updateProfile(id, {
        video_generation: updatedVideoGeneration,
      })
      
      setIsEditingDescription(false)
      
      // Запрашиваем перегенерацию видео
      if (window.confirm('Описание сохранено. Хотите перегенерировать видео с новым описанием?')) {
        handleGenerate()
      }
    }
  }

  // Режим редактирования - показываем текущее видео рядом с фото
  if (isEditMode && !isGenerating && generatedVideos.length === 0 && !showHistory) {
    return (
      <div className="max-w-4xl mx-auto card">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 gap-4">
          <h2 className="text-2xl md:text-3xl font-bold text-gray-900">Редактирование видео-визитки</h2>
          <div className="flex flex-wrap gap-2 w-full sm:w-auto">
            <Link
              to={profile ? `/profile/${profile.public_url}` : '/dashboard'}
              className="btn-secondary text-sm text-center flex-1 sm:flex-none"
            >
              Назад
            </Link>
            <Link
              to="/"
              className="btn-secondary text-sm text-center flex-1 sm:flex-none"
            >
              Вернуться в основное меню
            </Link>
          </div>
        </div>

        {/* Текущее видео и фото рядом */}
        {currentVideoUrl && (
          <div className="mb-6 p-4 bg-gray-100 border border-gray-300 rounded-lg">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-4 gap-2">
              <h3 className="text-lg font-semibold text-gray-900">Актуальное видео и фото:</h3>
              <button
                onClick={handleDeleteCurrentVideo}
                className="px-3 py-1 text-sm bg-red-600 text-gray-900 rounded hover:bg-red-700 transition-colors"
              >
                Удалить видео
              </button>
            </div>
            
            <div className="flex flex-col md:flex-row gap-4 items-start">
              {/* Видео */}
              <div className="flex-shrink-0">
                <div className="w-[240px] h-[427px] bg-black rounded-lg overflow-hidden">
                  <img
                    src={currentVideoUrl}
                    alt="Текущее видео"
                    className="w-full h-full object-cover"
                  />
                </div>
              </div>
              
              {/* Фото */}
              <div className="flex-1 w-full">
                <div className="space-y-4">
                  {/* Аватар */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Фото для аватара {avatarPreview && '(текущее)'}
                    </label>
                    <input
                      type="file"
                      accept="image/*"
                      onChange={handleAvatarChange}
                      className="input-field mb-2"
                    />
                    {avatarPreview && (
                      <div className="mt-2 relative inline-block">
                        <img
                          src={avatarPreview}
                          alt="Аватар"
                          className="max-w-xs max-h-48 rounded-lg border border-gray-300"
                        />
                        <button
                          type="button"
                          onClick={removeAvatar}
                          className="absolute top-2 right-2 bg-red-500 text-gray-900 rounded-full w-6 h-6 flex items-center justify-center text-sm hover:bg-red-600"
                        >
                          ×
                        </button>
                      </div>
                    )}
                  </div>
                  
                  {/* Дополнительные фото */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Дополнительные фото ({additionalPreviews.length}/{MAX_ADDITIONAL_PHOTOS})
                    </label>
                    {additionalPreviews.length < MAX_ADDITIONAL_PHOTOS && (
                      <input
                        type="file"
                        accept="image/*"
                        multiple
                        onChange={handleAdditionalPhotosChange}
                        className="input-field mb-2"
                      />
                    )}
                    {additionalPreviews.length > 0 && (
                      <div className="mt-2 grid grid-cols-2 md:grid-cols-3 gap-3">
                        {additionalPreviews.map((preview, index) => (
                          <div key={index} className="relative">
                            <img
                              src={preview}
                              alt={`Дополнительное фото ${index + 1}`}
                              className="w-full h-24 object-cover rounded-lg border border-gray-300"
                            />
                            <button
                              type="button"
                              onClick={() => removeAdditionalPhoto(index)}
                              className="absolute top-2 right-2 bg-red-500 text-gray-900 rounded-full w-6 h-6 flex items-center justify-center text-sm hover:bg-red-600"
                            >
                              ×
                            </button>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Описание */}
                  {isEditingDescription ? (
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Описание для видео
                      </label>
                      <textarea
                        value={descriptionText}
                        onChange={(e) => setDescriptionText(e.target.value)}
                        className="input-field"
                        rows={6}
                        placeholder="Введите текст для видео-визитки..."
                      />
                      <div className="mt-2 flex space-x-2">
                        <button
                          type="button"
                          onClick={handleSaveDescription}
                          className="btn-primary"
                        >
                          Подтвердить изменения
                        </button>
                        <button
                          type="button"
                          onClick={() => {
                            setIsEditingDescription(false)
                            // Восстанавливаем исходное описание
                            if (profile.video_generation?.description_text) {
                              setDescriptionText(profile.video_generation.description_text)
                            }
                          }}
                          className="btn-secondary"
                        >
                          Отмена
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div>
                      <div className="flex justify-between items-center mb-2">
                        <label className="block text-sm font-medium text-gray-700">
                          Описание для видео
                        </label>
                        <button
                          type="button"
                          onClick={() => setIsEditingDescription(true)}
                          className="text-sm text-gray-900 hover:text-gray-700 transition-colors underline"
                        >
                          Редактировать описание
                        </button>
                      </div>
                      <div className="bg-gray-100 p-3 rounded border border-gray-300 min-h-[100px]">
                        <p className="text-gray-700 whitespace-pre-line">
                          {descriptionText || 'Описание не указано'}
                        </p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Кнопки действий под видео */}
            <div className="mt-4 flex flex-wrap gap-2">
              <button
                type="button"
                onClick={handleGenerate}
                className="btn-primary"
              >
                Перегенерировать видео
              </button>
              {profile.video_generation?.history && profile.video_generation.history.length > 0 && (
                <button
                  type="button"
                  onClick={() => setShowHistory(true)}
                  className="btn-secondary"
                >
                  История генераций
                </button>
              )}
            </div>
          </div>
        )}
      </div>
    )
  }

  // Показ истории генераций
  if (showHistory) {
    return (
      <div className="max-w-4xl mx-auto card">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 gap-4">
          <h2 className="text-2xl md:text-3xl font-bold text-gray-900">История генераций</h2>
          <div className="flex space-x-2">
            {profile.video_generation?.history && profile.video_generation.history.length > 0 && (
              <button
                onClick={handleClearHistory}
                className="btn-secondary text-sm"
              >
                Очистить всю историю
              </button>
            )}
            <button
              onClick={() => setShowHistory(false)}
              className="btn-secondary text-sm"
            >
              Назад
            </button>
            <Link
              to={profile ? `/profile/${profile.public_url}` : '/dashboard'}
              className="btn-secondary text-sm"
            >
              Назад в профиль
            </Link>
            <Link
              to="/"
              className="btn-secondary text-sm"
            >
              Вернуться в основное меню
            </Link>
          </div>
        </div>

        {!profile.video_generation?.history || profile.video_generation.history.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-gray-600">История генераций пуста</p>
          </div>
        ) : (
          <div className="space-y-6">
            {[...profile.video_generation.history].reverse().map((historyItem) => (
              <div key={historyItem.id} className="border border-gray-300 rounded-lg p-4 bg-gray-100">
                <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-3 gap-2">
                  <div className="text-sm text-gray-600">
                    {new Date(historyItem.generated_at).toLocaleString('ru-RU')}
                  </div>
                  <button
                    onClick={() => handleDeleteHistoryVideo(historyItem.id)}
                    className="px-3 py-1 text-sm bg-red-600 text-gray-900 rounded hover:bg-red-700 transition-colors"
                    title="Удалить эту генерацию из истории"
                  >
                    Удалить
                  </button>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {historyItem.generated_videos.map((video, index) => (
                    <div
                      key={video.id}
                      className="border-2 border-gray-300 rounded-lg p-4 transition-all hover:border-gray-600"
                    >
                      <div className="w-[240px] h-[427px] mx-auto bg-black rounded mb-2 overflow-hidden">
                        <img
                          src={video.url}
                          alt={`История ${index + 1}`}
                          className="w-full h-full object-cover"
                        />
                      </div>
                      <button
                        onClick={() => handleSelectHistoryVideo(video.id)}
                        className="w-full py-2 btn-outline"
                      >
                        Выбрать это видео
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    )
  }

  // Обычный режим генерации
  return (
    <div className="max-w-4xl mx-auto card">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 gap-4">
        <h2 className="text-2xl md:text-3xl font-bold text-gray-900">
          {isEditMode ? 'Перегенерация видео-визитки' : 'Генерация видео-визитки'}
        </h2>
        <div className="flex flex-wrap gap-2 w-full sm:w-auto">
          <Link
            to={profile ? `/profile/${profile.public_url}` : '/dashboard'}
            className="btn-secondary text-sm text-center flex-1 sm:flex-none"
          >
            Назад
          </Link>
          <Link
            to="/"
            className="btn-secondary text-sm text-center flex-1 sm:flex-none"
          >
            Вернуться в основное меню
          </Link>
        </div>
      </div>

      {!isGenerating && generatedVideos.length === 0 && (
        <form className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Фото для аватара
            </label>
            <input
              type="file"
              accept="image/*"
              onChange={handleAvatarChange}
              className="input-field"
            />
            {avatarPreview && (
              <div className="mt-3 relative inline-block">
                <img
                  src={avatarPreview}
                  alt="Аватар"
                  className="max-w-xs max-h-48 rounded-lg border border-gray-300"
                />
                <button
                  type="button"
                  onClick={removeAvatar}
                  className="absolute top-2 right-2 bg-red-500 text-gray-900 rounded-full w-6 h-6 flex items-center justify-center text-sm hover:bg-red-600"
                >
                  ×
                </button>
              </div>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Дополнительные фото ({additionalPreviews.length}/{MAX_ADDITIONAL_PHOTOS})
            </label>
            {additionalPreviews.length < MAX_ADDITIONAL_PHOTOS && (
              <input
                type="file"
                accept="image/*"
                multiple
                onChange={handleAdditionalPhotosChange}
                className="input-field"
              />
            )}
            {additionalPreviews.length > 0 && (
              <div className="mt-3 grid grid-cols-2 md:grid-cols-4 gap-4">
                {additionalPreviews.map((preview, index) => (
                  <div key={index} className="relative">
                    <img
                      src={preview}
                      alt={`Дополнительное фото ${index + 1}`}
                      className="w-full h-32 object-cover rounded-lg border border-gray-300"
                    />
                    <button
                      type="button"
                      onClick={() => removeAdditionalPhoto(index)}
                      className="absolute top-2 right-2 bg-red-500 text-gray-900 rounded-full w-6 h-6 flex items-center justify-center text-sm hover:bg-red-600"
                    >
                      ×
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Описание для видео
            </label>
            <textarea
              value={descriptionText}
              onChange={(e) => setDescriptionText(e.target.value)}
              className="input-field"
              rows={8}
              placeholder="Введите текст для видео-визитки..."
            />
          </div>

          <button
            type="button"
            onClick={handleGenerate}
            className="btn-primary w-full"
          >
            Сгенерировать видео
          </button>
        </form>
      )}

      {isGenerating && (
        <div className="text-center py-12">
          <div className="mb-4">
            <div className="w-full bg-gray-100 rounded-full h-4 border border-gray-300">
              <div
                className="bg-white h-4 rounded-full transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>
            <p className="mt-2 text-gray-600">Генерация видео... {progress}%</p>
          </div>
        </div>
      )}

      {!isGenerating && generatedVideos.length > 0 && (
        <div>
          {hasNewGeneratedVideos && (
            <h3 className="text-xl md:text-2xl font-semibold mb-4 text-gray-900">
              {isEditMode ? 'Новые варианты видео:' : 'Выберите одно из 3 вариантов видео:'}
            </h3>
          )}

          {/* Видео и кнопки вверху */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            {generatedVideos.map((video, index) => (
              <div
                key={video.id}
                className={`border-2 rounded-lg p-4 cursor-pointer transition-all ${
                  video.selected
                    ? 'border-white bg-gray-100'
                    : 'border-gray-300 hover:border-gray-600'
                }`}
                onClick={() => handleSelectVideo(video.id)}
              >
                <div className="w-[240px] h-[427px] mx-auto bg-black rounded mb-2 flex items-center justify-center overflow-hidden">
                  {video.url && video.url !== '#' ? (
                    <img
                      src={video.url}
                      alt={`Видео ${index + 1}`}
                      className="w-full h-full object-cover"
                    />
                  ) : (
                    <span className="text-gray-900 text-sm">
                      Видео {index + 1}
                    </span>
                  )}
                </div>
                <button
                  onClick={(e) => {
                    e.stopPropagation()
                    handleSelectVideo(video.id)
                  }}
                  className={`w-full py-2 rounded transition-colors ${
                    video.selected
                      ? 'bg-white text-black'
                      : 'btn-outline'
                  }`}
                >
                  {video.selected ? 'Выбрано' : 'Выбрать'}
                </button>
              </div>
            ))}
          </div>

          {/* Кнопки действий */}
          <div className="flex space-x-4 mb-6">
            <button
              onClick={handleGenerate}
              className="btn-primary"
            >
              {isEditMode ? 'Перегенерировать видео' : 'Сгенерировать еще'}
            </button>
            {isEditMode && profile.video_generation?.history && profile.video_generation.history.length > 0 && (
              <button
                type="button"
                onClick={() => setShowHistory(true)}
                className="btn-secondary"
              >
                История видео
              </button>
            )}
            {selectedVideoId && generatedVideos.length > 0 && hasNewGeneratedVideos && (
              <button onClick={isEditMode ? handleConfirmVideoSelection : handleSave} className="btn-primary flex-1">
                Подтвердить выбор
              </button>
            )}
          </div>

          {/* В режиме редактирования показываем фото и описание внизу */}
          {isEditMode && (
            <div className="mt-6 p-4 bg-gray-100 border border-gray-300 rounded-lg">
              <h3 className="text-lg font-semibold mb-4 text-gray-900">Фото и описание для видео:</h3>
              
              <div className="space-y-4">
                {/* Аватар */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Фото для аватара {avatarPreview && '(текущее)'}
                  </label>
                  <input
                    type="file"
                    accept="image/*"
                    onChange={handleAvatarChange}
                    className="input-field mb-2"
                  />
                  {avatarPreview && (
                    <div className="mt-2 relative inline-block">
                      <img
                        src={avatarPreview}
                        alt="Аватар"
                        className="max-w-xs max-h-48 rounded-lg border border-gray-300"
                      />
                      <button
                        type="button"
                        onClick={removeAvatar}
                        className="absolute top-2 right-2 bg-red-500 text-gray-900 rounded-full w-6 h-6 flex items-center justify-center text-sm hover:bg-red-600"
                      >
                        ×
                      </button>
                    </div>
                  )}
                </div>
                
                {/* Дополнительные фото */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Дополнительные фото ({additionalPreviews.length}/{MAX_ADDITIONAL_PHOTOS})
                  </label>
                  {additionalPreviews.length < MAX_ADDITIONAL_PHOTOS && (
                    <input
                      type="file"
                      accept="image/*"
                      multiple
                      onChange={handleAdditionalPhotosChange}
                      className="input-field mb-2"
                    />
                  )}
                  {additionalPreviews.length > 0 && (
                    <div className="mt-2 grid grid-cols-2 md:grid-cols-3 gap-3">
                      {additionalPreviews.map((preview, index) => (
                        <div key={index} className="relative">
                          <img
                            src={preview}
                            alt={`Дополнительное фото ${index + 1}`}
                            className="w-full h-24 object-cover rounded-lg border border-gray-300"
                          />
                          <button
                            type="button"
                            onClick={() => removeAdditionalPhoto(index)}
                            className="absolute top-2 right-2 bg-red-500 text-gray-900 rounded-full w-6 h-6 flex items-center justify-center text-sm hover:bg-red-600"
                          >
                            ×
                          </button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {/* Описание */}
                {isEditingDescription ? (
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Описание для видео
                    </label>
                    <textarea
                      value={descriptionText}
                      onChange={(e) => setDescriptionText(e.target.value)}
                      className="input-field"
                      rows={6}
                      placeholder="Введите текст для видео-визитки..."
                    />
                    <div className="mt-2 flex space-x-2">
                      <button
                        type="button"
                        onClick={handleSaveDescription}
                        className="btn-primary"
                      >
                        Сохранить изменения
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setIsEditingDescription(false)
                          // Восстанавливаем исходное описание
                          if (profile.video_generation?.description_text) {
                            setDescriptionText(profile.video_generation.description_text)
                          }
                        }}
                        className="btn-secondary"
                      >
                        Отмена
                      </button>
                    </div>
                  </div>
                ) : (
                  <div>
                    <div className="flex justify-between items-center mb-2">
                      <label className="block text-sm font-medium text-gray-700">
                        Описание для видео
                      </label>
                      <button
                        type="button"
                        onClick={() => setIsEditingDescription(true)}
                        className="text-sm text-gray-900 hover:text-gray-700 transition-colors underline"
                      >
                        Редактировать описание
                      </button>
                    </div>
                    <div className="bg-gray-100 p-3 rounded border border-gray-300 min-h-[100px]">
                      <p className="text-gray-700 whitespace-pre-line">
                        {descriptionText || 'Описание не указано'}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
