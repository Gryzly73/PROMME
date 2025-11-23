/**
 * Утилиты для работы с IndexedDB
 * IndexedDB позволяет хранить большие объемы данных (сотни МБ)
 */

const DB_NAME = 'promme-db'
const DB_VERSION = 1
const STORE_NAME = 'profiles'

interface DBProfile {
  id: string
  data: any
}

/**
 * Открывает базу данных IndexedDB
 */
function openDB(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DB_NAME, DB_VERSION)

    request.onerror = () => reject(request.error)
    request.onsuccess = () => resolve(request.result)

    request.onupgradeneeded = (event) => {
      const db = (event.target as IDBOpenDBRequest).result
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        db.createObjectStore(STORE_NAME, { keyPath: 'id' })
      }
    }
  })
}

/**
 * Сохраняет профиль в IndexedDB
 */
export async function saveProfileToDB(profile: any): Promise<void> {
  const db = await openDB()
  return new Promise((resolve, reject) => {
    const transaction = db.transaction([STORE_NAME], 'readwrite')
    const store = transaction.objectStore(STORE_NAME)
    const request = store.put({ id: profile.id, data: profile })
    
    request.onsuccess = () => resolve()
    request.onerror = () => reject(request.error)
  })
}

/**
 * Сохраняет все профили в IndexedDB
 */
export async function saveAllProfilesToDB(profiles: any[]): Promise<void> {
  const db = await openDB()
  return new Promise((resolve, reject) => {
    const transaction = db.transaction([STORE_NAME], 'readwrite')
    const store = transaction.objectStore(STORE_NAME)
    
    // Очищаем старые данные
    store.clear()
    
    // Сохраняем все профили
    let completed = 0
    if (profiles.length === 0) {
      resolve()
      return
    }
    
    profiles.forEach((profile) => {
      const request = store.put({ id: profile.id, data: profile })
      request.onsuccess = () => {
        completed++
        if (completed === profiles.length) {
          resolve()
        }
      }
      request.onerror = () => reject(request.error)
    })
  })
}

/**
 * Загружает все профили из IndexedDB
 */
export async function loadAllProfilesFromDB(): Promise<any[]> {
  const db = await openDB()
  return new Promise((resolve, reject) => {
    const transaction = db.transaction([STORE_NAME], 'readonly')
    const store = transaction.objectStore(STORE_NAME)
    const request = store.getAll()
    
    request.onsuccess = () => {
      const profiles = request.result.map((item: DBProfile) => item.data)
      resolve(profiles)
    }
    request.onerror = () => reject(request.error)
  })
}

/**
 * Удаляет профиль из IndexedDB
 */
export async function deleteProfileFromDB(profileId: string): Promise<void> {
  const db = await openDB()
  return new Promise((resolve, reject) => {
    const transaction = db.transaction([STORE_NAME], 'readwrite')
    const store = transaction.objectStore(STORE_NAME)
    const request = store.delete(profileId)
    
    request.onsuccess = () => resolve()
    request.onerror = () => reject(request.error)
  })
}

/**
 * Очищает все данные из IndexedDB
 */
export async function clearAllProfilesFromDB(): Promise<void> {
  const db = await openDB()
  return new Promise((resolve, reject) => {
    const transaction = db.transaction([STORE_NAME], 'readwrite')
    const store = transaction.objectStore(STORE_NAME)
    const request = store.clear()
    
    request.onsuccess = () => resolve()
    request.onerror = () => reject(request.error)
  })
}

/**
 * Мигрирует данные из localStorage в IndexedDB (однократно)
 */
export async function migrateFromLocalStorage(): Promise<boolean> {
  try {
    const storedData = localStorage.getItem('promme-data')
    if (!storedData) {
      return false // Нет данных для миграции
    }

    const appData = JSON.parse(storedData)
    const profiles = appData.profiles || []
    
    if (profiles.length === 0) {
      return false
    }

    // Проверяем, была ли уже миграция
    const migrationKey = 'promme-migrated-to-indexeddb'
    if (localStorage.getItem(migrationKey)) {
      return false // Уже мигрировано
    }

    // Сохраняем в IndexedDB
    await saveAllProfilesToDB(profiles)
    
    // Помечаем миграцию как выполненную
    localStorage.setItem(migrationKey, 'true')
    
    console.log(`Мигрировано ${profiles.length} профилей из localStorage в IndexedDB`)
    return true
  } catch (error) {
    console.error('Ошибка при миграции из localStorage:', error)
    return false
  }
}

