import { create } from 'zustand'
import { Profile, ProfileType, ProfileData } from '../types'
import { v4 as uuidv4 } from 'uuid'
import {
  loadAllProfilesFromDB,
  saveAllProfilesToDB,
  deleteProfileFromDB,
  migrateFromLocalStorage,
} from '../utils/indexedDB'

interface ProfileState {
  profiles: Profile[] // Профили текущего пользователя
  allProfiles: Profile[] // Все профили (для публичного доступа)
  isInitialized: boolean // Флаг инициализации
  loadProfiles: (currentUserLogin?: string) => Promise<void>
  loadAllProfiles: () => Promise<void> // Загрузка всех профилей для публичного доступа
  saveProfiles: () => Promise<void>
  createProfile: (type: ProfileType, data: ProfileData, ownerLogin: string) => string
  updateProfile: (id: string, data: Partial<Profile>) => Promise<void>
  deleteProfile: (id: string) => Promise<void>
  getProfile: (id: string) => Profile | undefined
  getProfileByPublicUrl: (url: string) => Profile | undefined
  getProfilesByType: (type: ProfileType) => Profile[]
  canCreateMore: () => boolean
  initialize: () => Promise<void> // Инициализация и миграция
}

const MAX_PROFILES = 10

export const useProfileStore = create<ProfileState>((set, get) => ({
  profiles: [], // Профили текущего пользователя
  allProfiles: [], // Все профили для публичного доступа
  isInitialized: false, // Флаг инициализации

  // Инициализация и миграция данных
  initialize: async () => {
    if (get().isInitialized) return
    
    try {
      // Пытаемся мигрировать данные из localStorage
      await migrateFromLocalStorage()
      
      // Загружаем все профили из IndexedDB
      const allProfiles = await loadAllProfilesFromDB()
      set({ allProfiles, isInitialized: true })
    } catch (error) {
      console.error('Ошибка при инициализации IndexedDB:', error)
      set({ isInitialized: true }) // Помечаем как инициализированное, чтобы не зациклиться
    }
  },

  loadProfiles: async (currentUserLogin?: string) => {
    // Убеждаемся, что данные инициализированы
    if (!get().isInitialized) {
      await get().initialize()
    }

    const { allProfiles } = get()
    
    // Если указан логин пользователя, фильтруем ТОЛЬКО его профили
    // Профили без owner_login игнорируются (они не принадлежат никому)
    if (currentUserLogin) {
      const userProfiles = allProfiles.filter((p: Profile) => 
        p.owner_login === currentUserLogin
      )
      set({ profiles: userProfiles })
    } else {
      // Если логин не указан, загружаем все (для обратной совместимости)
      set({ profiles: allProfiles })
    }
  },

  loadAllProfiles: async () => {
    // Убеждаемся, что данные инициализированы
    if (!get().isInitialized) {
      await get().initialize()
    }
    
    try {
      const allProfiles = await loadAllProfilesFromDB()
      set({ allProfiles })
    } catch (error) {
      console.error('Ошибка при загрузке профилей из IndexedDB:', error)
    }
  },

  saveProfiles: async () => {
    const { profiles, allProfiles } = get()
    
    // Обновляем или добавляем только профили текущего пользователя
    // Сохраняем профили других пользователей без изменений
    const updatedAllProfiles: Profile[] = []
    
    // Сначала добавляем все существующие профили (кроме профилей текущего пользователя)
    allProfiles.forEach((existingProfile: Profile) => {
      const userProfile = profiles.find(p => p.id === existingProfile.id)
      if (userProfile) {
        // Это профиль текущего пользователя - обновляем его
        updatedAllProfiles.push(userProfile)
      } else {
        // Это профиль другого пользователя - оставляем без изменений
        updatedAllProfiles.push(existingProfile)
      }
    })
    
    // Добавляем новые профили текущего пользователя (которых еще нет в общем списке)
    profiles.forEach((profile) => {
      if (!updatedAllProfiles.find((p: Profile) => p.id === profile.id)) {
        updatedAllProfiles.push(profile)
      }
    })
    
    try {
      // Сохраняем в IndexedDB
      await saveAllProfilesToDB(updatedAllProfiles)
      set({ allProfiles: updatedAllProfiles })
      
      // Отладка: проверяем, что видео сохранилось
      const profileWithVideo = updatedAllProfiles.find(p => p.video_url)
      if (profileWithVideo) {
        console.log('Профиль с видео сохранен в IndexedDB:', {
          id: profileWithVideo.id,
          video_url: profileWithVideo.video_url,
          video_approved: profileWithVideo.video_approved,
          has_video_generation: !!profileWithVideo.video_generation
        })
      }
    } catch (error: any) {
      console.error('Ошибка при сохранении профилей в IndexedDB:', error)
      throw new Error('Ошибка при сохранении данных. Попробуйте еще раз.')
    }
  },

  createProfile: (type: ProfileType, data: ProfileData, ownerLogin: string) => {
    const id = uuidv4()
    const publicUrl = `profile-${id.slice(0, 8)}` // Короткий URL для демо

    const newProfile: Profile = {
      id,
      type,
      data,
      video_approved: false,
      public_url: publicUrl,
      owner_login: ownerLogin,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    }

    // Добавляем только в profiles (профили текущего пользователя)
    // allProfiles обновится через saveProfiles
    set((state) => ({
      profiles: [...state.profiles, newProfile],
    }))

    // Сохраняем асинхронно (не блокируем возврат)
    get().saveProfiles().catch((error) => {
      console.error('Ошибка при сохранении нового профиля:', error)
    })
    return id
  },

  updateProfile: async (id: string, updates: Partial<Profile>) => {
    // Обновляем только в profiles (профили текущего пользователя)
    // allProfiles обновится через saveProfiles
    set((state) => {
      const updatedProfiles = state.profiles.map((profile) => {
        if (profile.id === id) {
          // Правильно объединяем обновления, особенно для вложенных объектов
          return {
            ...profile,
            ...updates,
            // Если обновляется video_generation, правильно объединяем его
            video_generation: updates.video_generation !== undefined
              ? (profile.video_generation 
                  ? { ...profile.video_generation, ...updates.video_generation }
                  : updates.video_generation)
              : profile.video_generation,
            updated_at: new Date().toISOString(),
          }
        }
        return profile
      })
      return { profiles: updatedProfiles }
    })
    
    // Сохраняем в IndexedDB
    try {
      await get().saveProfiles()
      
      // Отладка: проверяем, что видео сохранилось
      const { allProfiles } = get()
      const profileWithVideo = allProfiles.find(p => p.id === id && p.video_url)
      if (profileWithVideo) {
        console.log('Профиль с видео сохранен в IndexedDB (updateProfile):', {
          id: profileWithVideo.id,
          video_url: profileWithVideo.video_url,
          video_approved: profileWithVideo.video_approved,
          has_video_generation: !!profileWithVideo.video_generation,
          generated_videos: profileWithVideo.video_generation?.generated_videos?.length || 0
        })
      } else {
        console.log('ВНИМАНИЕ: Профиль не найден или видео не сохранилось:', {
          profileId: id,
          foundProfile: allProfiles.find(p => p.id === id),
          allProfilesCount: allProfiles.length
        })
      }
    } catch (error: any) {
      console.error('Ошибка при сохранении профиля в IndexedDB:', error)
      throw error
    }
  },

  deleteProfile: async (id: string) => {
    // Удаляем из profiles (профили текущего пользователя)
    set((state) => ({
      profiles: state.profiles.filter((profile) => profile.id !== id),
    }))
    
    // Удаляем из IndexedDB
    try {
      await deleteProfileFromDB(id)
      
      // Обновляем allProfiles
      const { allProfiles } = get()
      const updatedAllProfiles = allProfiles.filter((p: Profile) => p.id !== id)
      set({ allProfiles: updatedAllProfiles })
    } catch (error) {
      console.error('Ошибка при удалении профиля из IndexedDB:', error)
      // Все равно обновляем состояние, чтобы UI обновился
      const { allProfiles } = get()
      const updatedAllProfiles = allProfiles.filter((p: Profile) => p.id !== id)
      set({ allProfiles: updatedAllProfiles })
    }
  },

  getProfile: (id: string) => {
    // Сначала ищем в profiles (профили текущего пользователя)
    const userProfile = get().profiles.find((p) => p.id === id)
    if (userProfile) return userProfile
    // Если не найдено, ищем в allProfiles (для публичного доступа)
    return get().allProfiles.find((p) => p.id === id)
  },

  getProfileByPublicUrl: (url: string) => {
    // Для публичного доступа ищем среди всех профилей
    return get().allProfiles.find((p) => p.public_url === url)
  },

  getProfilesByType: (type: ProfileType) => {
    // Для каталога используем все профили
    return get().allProfiles.filter((p) => p.type === type && p.video_url && p.video_approved)
  },

  canCreateMore: () => {
    return get().profiles.length < MAX_PROFILES
  },
}))

