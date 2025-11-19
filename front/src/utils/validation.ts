// Простая валидация email
export function validateEmail(email: string): boolean {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailRegex.test(email)
}

// Валидация обязательных полей профиля
export function validateProfileData(
  data: Record<string, any>,
  requiredFields: string[]
): { isValid: boolean; errors: string[] } {
  const errors: string[] = []

  requiredFields.forEach((field) => {
    if (!data[field] || (typeof data[field] === 'string' && !data[field].trim())) {
      const fieldLabels: Record<string, string> = {
        name: 'Имя/Название',
        description: 'Описание',
        profession: 'Профессия/Должность',
        dateOfBirth: 'Дата рождения',
      }
      const label = fieldLabels[field] || field
      errors.push(`Поле "${label}" обязательно для заполнения`)
    }
  })

  // Валидация email, если указан
  if (data.email && !validateEmail(data.email)) {
    errors.push('Некорректный формат email')
  }

  return {
    isValid: errors.length === 0,
    errors,
  }
}

