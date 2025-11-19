/**
 * Утилиты для работы с изображениями
 */

/**
 * Сжимает изображение перед сохранением
 * @param file - Файл изображения
 * @param maxWidth - Максимальная ширина (по умолчанию 1920)
 * @param maxHeight - Максимальная высота (по умолчанию 1920)
 * @param quality - Качество JPEG (0.0 - 1.0, по умолчанию 0.8)
 * @returns Promise с base64 строкой сжатого изображения
 */
export function compressImage(
  file: File,
  maxWidth: number = 1920,
  maxHeight: number = 1920,
  quality: number = 0.8
): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.readAsDataURL(file)
    reader.onload = (e) => {
      const img = new Image()
      img.onload = () => {
        const canvas = document.createElement('canvas')
        let width = img.width
        let height = img.height

        // Вычисляем новые размеры с сохранением пропорций
        if (width > maxWidth || height > maxHeight) {
          const ratio = Math.min(maxWidth / width, maxHeight / height)
          width = width * ratio
          height = height * ratio
        }

        canvas.width = width
        canvas.height = height

        const ctx = canvas.getContext('2d')
        if (!ctx) {
          reject(new Error('Не удалось получить контекст canvas'))
          return
        }

        // Рисуем изображение на canvas
        ctx.drawImage(img, 0, 0, width, height)

        // Конвертируем в base64 с сжатием
        // Используем JPEG для лучшего сжатия (кроме PNG, которые могут иметь прозрачность)
        const outputFormat = file.type === 'image/png' ? 'image/png' : 'image/jpeg'
        const dataUrl = canvas.toDataURL(outputFormat, outputFormat === 'image/jpeg' ? quality : undefined)
        resolve(dataUrl)
      }
      img.onerror = (error) => reject(error)
      img.src = e.target?.result as string
    }
    reader.onerror = (error) => reject(error)
  })
}

/**
 * Конвертирует File в base64 строку с автоматическим сжатием
 */
export function fileToBase64(file: File): Promise<string> {
  // Для больших файлов применяем сжатие
  if (file.size > 500 * 1024) { // Больше 500KB
    return compressImage(file, 1920, 1920, 0.8)
  }
  // Для маленьких файлов просто конвертируем
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.readAsDataURL(file)
    reader.onload = () => resolve(reader.result as string)
    reader.onerror = (error) => reject(error)
  })
}

/**
 * Создает превью изображения
 */
export function createImagePreview(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.readAsDataURL(file)
    reader.onload = () => resolve(reader.result as string)
    reader.onerror = (error) => reject(error)
  })
}

/**
 * Валидация размера изображения
 */
export function validateImageSize(file: File, maxSizeMB: number = 10): boolean {
  const maxSizeBytes = maxSizeMB * 1024 * 1024
  return file.size <= maxSizeBytes
}

/**
 * Валидация типа изображения
 */
export function validateImageType(file: File): boolean {
  const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
  return validTypes.includes(file.type)
}

