# Restaurant Booking System

Система бронирования столов в ресторане с REST API на FastAPI и базой данных PostgreSQL.

## 🚀 Возможности

- **Управление пользователями** — регистрация, авторизация, профили
- **Управление столами** — добавление, редактирование, статусы столов
- **Бронирование столов** — создание, подтверждение, отмена бронирований
- **Проверка доступности** — автоматическая проверка конфликтов времени
- **Статистика** — отчеты по бронированиям и использованию столов
- **REST API** — полный набор эндпоинтов для всех операций

## 🛠 Технологии

- **Backend**: FastAPI, Python 3.13+
- **База данных**: PostgreSQL
- **ORM**: Собственный драйвер с psycopg2
- **Валидация**: Pydantic
- **Конфигурация**: pydantic-settings
- **Документация**: Swagger UI, ReDoc

## 📋 Требования

- Python 3.13+
- PostgreSQL 12+
- pip (менеджер пакетов Python)

## 🔧 Установка

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd Booking
```

### 2. Создание виртуального окружения
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка базы данных
```bash
# Создание базы данных PostgreSQL
createdb booking

# Или через psql
psql -U postgres
CREATE DATABASE booking;
```

### 5. Настройка переменных окружения
```bash
# Копирование файла конфигурации
cp env.example .env

# Редактирование настроек
nano .env
```

### 6. Генерация безопасных ключей
```bash
# Генерация SECRET_KEY (минимум 32 символа)
python -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(64))"

# Генерация JWT_SECRET_KEY (минимум 32 символа)
python -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_urlsafe(64))"
```

## ⚙️ Конфигурация

### Основные параметры в `.env`:

```env
# База данных
DB_HOST=localhost
DB_PORT=5432
DB_NAME=booking
DB_USER=postgres
DB_PASSWORD=your_password

# Безопасность (ОБЯЗАТЕЛЬНО изменить!)
SECRET_KEY=your-secret-key-minimum-32-chars
JWT_SECRET_KEY=your-jwt-secret-key-minimum-32-chars

# Приложение
DEBUG=True
HOST=0.0.0.0
PORT=8000
ENVIRONMENT=development

# Ресторан
RESTAURANT_OPEN_TIME=10:00
RESTAURANT_CLOSE_TIME=23:00
DEFAULT_BOOKING_DURATION_MINUTES=120
```

## 🚀 Запуск

### Разработка
```bash
python main.py
```

### Продакшн
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker (опционально)
```bash
docker build -t restaurant-booking .
docker run -p 8000:8000 restaurant-booking
```

## 📚 API Документация

После запуска приложения доступна интерактивная документация:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔗 Основные эндпоинты

### Пользователи (`/api/v1/users`)
- `POST /` — создать пользователя
- `GET /{user_id}` — получить пользователя по ID
- `GET /email/{email}` — получить по email
- `GET /phone/{phone}` — получить по телефону
- `GET /` — список пользователей
- `PUT /{user_id}` — обновить пользователя
- `DELETE /{user_id}` — удалить пользователя
- `GET /search/{query}` — поиск пользователей

### Столы (`/api/v1/tables`)
- `POST /` — создать стол
- `GET /{table_id}` — получить стол по ID
- `GET /number/{number}` — получить по номеру
- `GET /` — список столов
- `GET /capacity/{min_capacity}` — столы по вместимости
- `PUT /{table_id}` — обновить стол
- `DELETE /{table_id}` — удалить стол
- `PATCH /{table_id}/toggle-status` — переключить статус

### Бронирования (`/api/v1/bookings`)
- `POST /` — создать бронирование
- `GET /{booking_id}` — получить бронирование
- `GET /user/{user_id}` — бронирования пользователя
- `GET /table/{table_id}` — бронирования стола
- `GET /date/{booking_date}` — бронирования на дату
- `GET /availability/check` — проверить доступность
- `GET /availability/times/{table_id}` — доступные слоты
- `PUT /{booking_id}` — обновить бронирование
- `PATCH /{booking_id}/cancel` — отменить
- `PATCH /{booking_id}/confirm` — подтвердить

## 🗄️ Структура базы данных

### Таблица `users`
| Поле | Тип | Описание |
|------|-----|----------|
| id | SERIAL PRIMARY KEY | Уникальный ID |
| name | VARCHAR(100) NOT NULL | Имя пользователя |
| email | VARCHAR(255) UNIQUE | Email (опционально) |
| phone | VARCHAR(20) UNIQUE NOT NULL | Телефон |
| created_at | TIMESTAMP | Дата создания |

### Таблица `tables`
| Поле | Тип | Описание |
|------|-----|----------|
| id | SERIAL PRIMARY KEY | Уникальный ID |
| number | VARCHAR(50) UNIQUE NOT NULL | Номер стола |
| capacity | INTEGER NOT NULL | Вместимость (1-20) |
| is_active | BOOLEAN DEFAULT true | Активен ли стол |
| created_at | TIMESTAMP | Дата создания |

### Таблица `bookings`
| Поле | Тип | Описание |
|------|-----|----------|
| id | SERIAL PRIMARY KEY | Уникальный ID |
| user_id | INTEGER NOT NULL | ID пользователя |
| table_id | INTEGER NOT NULL | ID стола |
| booking_date | DATE NOT NULL | Дата бронирования |
| start_time | TIME NOT NULL | Время начала |
| end_time | TIME NOT NULL | Время окончания |
| status | VARCHAR(20) | Статус бронирования |
| notes | TEXT | Заметки |
| created_at | TIMESTAMP | Дата создания |
| updated_at | TIMESTAMP | Дата обновления |

## 🔒 Безопасность

### Требования к ключам:
- **SECRET_KEY**: минимум 32 символа, рекомендуется 64+
- **JWT_SECRET_KEY**: минимум 32 символа, рекомендуется 64+
- Используйте криптографически стойкие случайные строки
- Никогда не коммитьте ключи в репозиторий

### Статусы бронирования:
- `pending` — ожидает подтверждения
- `confirmed` — подтверждено
- `cancelled` — отменено
- `completed` — завершено
- `no_show` — не явился

## 🧪 Тестирование

### Проверка здоровья приложения
```bash
curl http://localhost:8000/health
```

### Создание пользователя
```bash
curl -X POST "http://localhost:8000/api/v1/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Иван Иванов",
    "email": "ivan@example.com",
    "phone": "+7-900-123-45-67"
  }'
```

### Создание стола
```bash
curl -X POST "http://localhost:8000/api/v1/tables/" \
  -H "Content-Type: application/json" \
  -d '{
    "number": "A1",
    "capacity": 4,
    "is_active": true
  }'
```

### Создание бронирования
```bash
curl -X POST "http://localhost:8000/api/v1/bookings/" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "table_id": 1,
    "booking_date": "2024-01-15",
    "start_time": "19:00",
    "end_time": "21:00",
    "notes": "День рождения"
  }'
```

## 📁 Структура проекта

```
Booking/
├── api/
│   └── routes/           # API маршруты
│       ├── users.py
│       ├── tables.py
│       └── bookings.py
├── database/
│   ├── database_driver.py # Драйвер PostgreSQL
│   └── models.py         # Создание таблиц
├── models/               # Модели данных
│   ├── user.py
│   ├── table.py
│   └── booking.py
├── services/             # Бизнес-логика
│   ├── user_service.py
│   ├── table_service.py
│   └── booking_service.py
├── config.py            # Конфигурация
├── main.py              # Главный файл приложения
├── requirements.txt     # Зависимости
├── env.example          # Пример переменных окружения
└── README.md           # Документация
```

## 🐛 Отладка

### Логи
```bash
# Просмотр логов
tail -f logs/app.log

# Уровень логирования в .env
LOG_LEVEL=DEBUG
```

### Проверка базы данных
```bash
# Подключение к БД
psql -U postgres -d booking

# Проверка таблиц
\dt

# Проверка данных
SELECT * FROM users;
SELECT * FROM tables;
SELECT * FROM bookings;
```

### Пересоздание таблиц
```bash
curl -X POST "http://localhost:8000/database/recreate"
```

## 🤝 Вклад в проект

1. Форкните репозиторий
2. Создайте ветку для новой функции (`git checkout -b feature/amazing-feature`)
3. Зафиксируйте изменения (`git commit -m 'Add amazing feature'`)
4. Отправьте в ветку (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

## 📄 Лицензия

Этот проект распространяется под лицензией MIT. См. файл `LICENSE` для подробностей.

## 📞 Поддержка

Если у вас есть вопросы или проблемы:

1. Проверьте [Issues](../../issues) на GitHub
2. Создайте новый Issue с подробным описанием
3. Приложите логи и конфигурацию (без секретных ключей!)

## 🔄 Обновления

### Версия 1.0.0
- Базовая функциональность бронирования
- REST API на FastAPI
- Поддержка PostgreSQL
- Система валидации и безопасности

---

**Примечание**: Это система для одного ресторана. Для масштабирования на несколько ресторанов потребуется дополнительная разработка архитектуры.
