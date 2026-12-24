const translations = {
  'Invalid email or password': 'Неверный email или пароль',
  'Email or username already taken': 'Email или имя пользователя уже заняты',
  'Not authenticated': 'Необходимо войти в аккаунт',
  'Invalid or expired token': 'Сессия истекла. Войдите снова',
  'User not found': 'Пользователь не найден',
  'Not your collection': 'Нет доступа к этой коллекции',
  'Collection not found': 'Коллекция не найдена',
  'Item not found': 'Элемент не найден',
  'Admin role required': 'Недостаточно прав',
  'Superadmin role required': 'Недостаточно прав',
}

const fieldNames = {
  email: 'Email',
  username: 'Имя пользователя',
  password: 'Пароль',
  title: 'Название',
  kind: 'Тип коллекции',
  status: 'Статус',
  rating: 'Оценка',
  year: 'Год выпуска',
  genre: 'Жанр',
}

export function getApiError(error, fallback = 'Не удалось выполнить запрос') {
  if (error?.status === 'FETCH_ERROR' || error?.status === 'TIMEOUT_ERROR') {
    return 'Сервер недоступен. Проверьте подключение и повторите попытку.'
  }

  const detail = error?.data?.detail
  if (typeof detail === 'string') return translations[detail] || detail

  if (Array.isArray(detail)) {
    return detail.map((entry) => {
      const field = entry.loc?.at(-1)
      const name = fieldNames[field] || field || 'Данные'
      return `${name}: некорректное значение`
    }).join('; ') || 'Проверьте введённые данные'
  }

  return fallback
}
