import { AppData, Profile } from '../types'

const STORAGE_KEY = 'promme-data'

export function getStoredData(): AppData | null {
  const data = localStorage.getItem(STORAGE_KEY)
  return data ? JSON.parse(data) : null
}

export function saveStoredData(data: AppData): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(data))
}

export function getProfiles(): Profile[] {
  const data = getStoredData()
  return data?.profiles || []
}

export function saveProfiles(profiles: Profile[]): void {
  const data = getStoredData() || { user: null, profiles: [] }
  data.profiles = profiles
  saveStoredData(data)
}

