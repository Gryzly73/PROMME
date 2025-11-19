// Типы профилей
export type ProfileType = 'job_seeker' | 'employer' | 'university'

// Базовые данные профиля
export interface BaseProfileData {
  name: string
  description: string
  email?: string
  phone?: string
}

// Данные соискателя
export interface JobSeekerData extends BaseProfileData {
  profession: string // Обязательное поле
  dateOfBirth?: string // Дата рождения
  experience?: string
  skills?: string
}

// Данные работодателя
export interface EmployerData extends BaseProfileData {
  industry?: string
  employeesCount?: string
}

// Данные учебного учреждения
export interface UniversityData extends BaseProfileData {
  institutionType?: string // ВУЗ, колледж, школа
  specialties?: string
}

// Объединенный тип данных профиля
export type ProfileData = JobSeekerData | EmployerData | UniversityData

// Видео вариант
export interface VideoVariant {
  id: string
  url: string // для демо - заглушка
  selected: boolean
  generated_at?: string // Дата генерации
}

// История генерации видео
export interface VideoGenerationHistory {
  id: string
  generated_at: string
  avatar_photo?: string
  additional_photos?: string[]
  description_text: string
  generated_videos: VideoVariant[]
  selected_video_id?: string
}

// Данные генерации видео
export interface VideoGenerationData {
  avatar_photo?: string // base64 или URL
  additional_photos?: string[] // массив base64, максимум 8
  description_text: string
  generated_videos?: VideoVariant[] // Текущие варианты
  selected_video_id?: string
  history?: VideoGenerationHistory[] // История всех генераций
}

// Профиль пользователя
export interface Profile {
  id: string
  type: ProfileType
  data: ProfileData
  video_generation?: VideoGenerationData
  video_url?: string
  video_approved: boolean
  public_url: string // уникальный URL
  owner_login: string // логин владельца профиля
  created_at: string
  updated_at: string
}

// Пользователь
export interface User {
  login: string
  password: string // в реальности - хэш
}

// Данные в LocalStorage
export interface AppData {
  user: User | null
  profiles: Profile[]
}

