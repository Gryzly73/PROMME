/**
 * Утилита для генерации фиктивных видеофайлов для демо
 * Создает видео через Canvas API
 */

export async function generateFakeVideo(
  width: number = 720,
  height: number = 1280,
  duration: number = 5,
  variant: number = 1
): Promise<string> {
  return new Promise((resolve) => {
    const canvas = document.createElement('canvas')
    canvas.width = width
    canvas.height = height
    const ctx = canvas.getContext('2d')

    if (!ctx) {
      resolve('#')
      return
    }

    // Создаем градиент в зависимости от варианта
    const gradients = [
      ['#1e40af', '#3b82f6', '#60a5fa'], // Синий градиент
      ['#7c3aed', '#a78bfa', '#c4b5fd'], // Фиолетовый градиент
      ['#059669', '#10b981', '#34d399'], // Зеленый градиент
    ]

    const colors = gradients[variant % 3]

    // Создаем анимацию
    let frame = 0
    const totalFrames = duration * 30 // 30 FPS

    const animate = () => {
      // Очищаем canvas
      ctx.clearRect(0, 0, width, height)

      // Создаем градиент
      const gradient = ctx.createLinearGradient(0, 0, width, height)
      const progress = frame / totalFrames
      const colorIndex = Math.floor(progress * (colors.length - 1))
      const nextColorIndex = Math.min(colorIndex + 1, colors.length - 1)

      gradient.addColorStop(0, colors[colorIndex])
      gradient.addColorStop(1, colors[nextColorIndex])

      ctx.fillStyle = gradient
      ctx.fillRect(0, 0, width, height)

      // Добавляем текст
      ctx.fillStyle = 'white'
      ctx.font = 'bold 48px Arial'
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.fillText(`Видео ${variant}`, width / 2, height / 2 - 50)

      ctx.font = '24px Arial'
      ctx.fillText('PromMe Demo', width / 2, height / 2 + 20)

      // Добавляем анимацию
      const pulse = Math.sin(progress * Math.PI * 2) * 0.1 + 1
      ctx.font = `bold ${48 * pulse}px Arial`
      ctx.fillText(`Видео ${variant}`, width / 2, height / 2 - 50)

      frame++
      if (frame < totalFrames) {
        requestAnimationFrame(animate)
      } else {
        // Конвертируем canvas в blob и создаем video URL
        canvas.toBlob(
          (blob) => {
            if (blob) {
              const videoUrl = URL.createObjectURL(blob)
              resolve(videoUrl)
            } else {
              resolve('#')
            }
          },
          'image/png'
        )
      }
    }

    animate()
  })
}

/**
 * Создает простой видео элемент с градиентом (более легковесно)
 */
export function createSimpleVideoPlaceholder(
  width: number = 720,
  height: number = 1280,
  variant: number = 1
): string {
  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = height
  const ctx = canvas.getContext('2d')

  if (!ctx) return '#'

  // Градиенты для разных вариантов
  const gradients = [
    ['#1e40af', '#3b82f6'],
    ['#7c3aed', '#a78bfa'],
    ['#059669', '#10b981'],
  ]

  const colors = gradients[variant % 3]
  const gradient = ctx.createLinearGradient(0, 0, width, height)
  gradient.addColorStop(0, colors[0])
  gradient.addColorStop(1, colors[1])

  ctx.fillStyle = gradient
  ctx.fillRect(0, 0, width, height)

  // Текст
  ctx.fillStyle = 'white'
  ctx.font = 'bold 48px Arial'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  ctx.fillText(`Видео ${variant}`, width / 2, height / 2 - 30)

  ctx.font = '24px Arial'
  ctx.fillText('PromMe Demo', width / 2, height / 2 + 30)

  // Конвертируем в data URL
  return canvas.toDataURL('image/png')
}

/**
 * Создает видео blob из canvas (для более реалистичного видео)
 * Для демо создает статичное изображение с градиентом и текстом
 */
export async function createVideoBlob(
  width: number = 240,
  height: number = 427,
  variant: number = 1
): Promise<string> {
  return new Promise((resolve) => {
    const canvas = document.createElement('canvas')
    canvas.width = width
    canvas.height = height
    const ctx = canvas.getContext('2d')

    if (!ctx) {
      resolve('#')
      return
    }

    // Градиенты для разных вариантов
    const gradients = [
      { start: '#1e40af', end: '#3b82f6', name: 'Синий' },
      { start: '#7c3aed', end: '#a78bfa', name: 'Фиолетовый' },
      { start: '#059669', end: '#10b981', name: 'Зеленый' },
    ]

    const gradientConfig = gradients[(variant - 1) % 3]
    const gradient = ctx.createLinearGradient(0, 0, width, height)
    gradient.addColorStop(0, gradientConfig.start)
    gradient.addColorStop(1, gradientConfig.end)

    // Фон
    ctx.fillStyle = gradient
    ctx.fillRect(0, 0, width, height)

    // Добавляем декоративные элементы
    ctx.fillStyle = 'rgba(255, 255, 255, 0.1)'
    for (let i = 0; i < 5; i++) {
      const x = (width / 5) * i
      const y = (height / 5) * i
      ctx.beginPath()
      ctx.arc(x, y, 20, 0, Math.PI * 2)
      ctx.fill()
    }

    // Текст
    ctx.fillStyle = 'white'
    ctx.font = `bold ${Math.floor(width / 6)}px Arial`
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    
    // Тень для текста
    ctx.shadowColor = 'rgba(0, 0, 0, 0.5)'
    ctx.shadowBlur = 10
    ctx.shadowOffsetX = 2
    ctx.shadowOffsetY = 2
    
    // Текст "Видео сгенерировано"
    ctx.fillText('Видео сгенерировано', width / 2, height / 2 - 40)
    
    // Дата и время генерации
    const now = new Date()
    const dateStr = now.toLocaleDateString('ru-RU', { 
      day: '2-digit', 
      month: '2-digit', 
      year: 'numeric' 
    })
    const timeStr = now.toLocaleTimeString('ru-RU', { 
      hour: '2-digit', 
      minute: '2-digit' 
    })
    
    ctx.font = `${Math.floor(width / 12)}px Arial`
    ctx.fillText(dateStr, width / 2, height / 2)
    ctx.fillText(timeStr, width / 2, height / 2 + 30)
    
    // Сбрасываем тень
    ctx.shadowColor = 'transparent'
    ctx.shadowBlur = 0
    ctx.shadowOffsetX = 0
    ctx.shadowOffsetY = 0

    // Конвертируем в data URL с JPEG сжатием для экономии места в LocalStorage
    // Используем JPEG вместо PNG, так как видео не требует прозрачности
    const dataUrl = canvas.toDataURL('image/jpeg', 0.85) // 85% качество для баланса размера и качества
    resolve(dataUrl)
  })
}

