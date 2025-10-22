# PostgreSQL Database Driver

Модуль-драйвер для работы с базой данных PostgreSQL, предоставляющий удобный интерфейс для выполнения CRUD операций.

## Особенности

- ✅ Полный набор CRUD операций (Create, Read, Update, Delete)
- ✅ Поддержка контекстного менеджера (`with` statement)
- ✅ Автоматическое управление соединениями
- ✅ Обработка ошибок и логирование
- ✅ Поддержка массовых операций
- ✅ Гибкие условия WHERE
- ✅ Безопасные SQL запросы с параметрами
- ✅ Работа с переменными окружения

## Установка

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Создайте файл `.env` с параметрами подключения:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=your_database_name
DB_USER=your_username
DB_PASSWORD=your_password
```

## Быстрый старт

```python
from database_driver import PostgreSQLDriver

# Использование с контекстным менеджером (рекомендуется)
with PostgreSQLDriver() as db:
    # Создание таблицы
    db.create_table('users', {
        'id': 'SERIAL PRIMARY KEY',
        'name': 'VARCHAR(100) NOT NULL',
        'email': 'VARCHAR(100) UNIQUE'
    })
    
    # Вставка данных
    user_id = db.insert('users', {'name': 'John Doe', 'email': 'john@example.com'})
    
    # Чтение данных
    users = db.select('users')
    user = db.select_one('users', where={'email': 'john@example.com'})
    
    # Обновление данных
    db.update('users', {'name': 'Jane Doe'}, where={'id': user_id})
    
    # Удаление данных
    db.delete('users', where={'id': user_id})
```

## API Reference

### Инициализация

```python
# С параметрами по умолчанию (из .env)
db = PostgreSQLDriver()

# С кастомными параметрами
db = PostgreSQLDriver(
    host='localhost',
    port=5432,
    database='mydb',
    user='myuser',
    password='mypassword'
)
```

### CREATE операции

#### `create_table(table_name, columns, if_not_exists=True)`
Создает таблицу с указанными колонками.

```python
db.create_table('products', {
    'id': 'SERIAL PRIMARY KEY',
    'name': 'VARCHAR(200) NOT NULL',
    'price': 'DECIMAL(10,2)',
    'category_id': 'INTEGER REFERENCES categories(id)'
})
```

#### `insert(table_name, data)`
Вставляет одну запись в таблицу.

```python
product_id = db.insert('products', {
    'name': 'Laptop',
    'price': 999.99,
    'category_id': 1
})
```

#### `insert_many(table_name, data_list)`
Вставляет множество записей в таблицу.

```python
products = [
    {'name': 'Mouse', 'price': 29.99, 'category_id': 2},
    {'name': 'Keyboard', 'price': 79.99, 'category_id': 2}
]
count = db.insert_many('products', products)
```

### READ операции

#### `select(table_name, columns=None, where=None, order_by=None, limit=None, offset=None)`
Выбирает записи из таблицы.

```python
# Все записи
all_products = db.select('products')

# С условиями
cheap_products = db.select('products', 
                          where={'price': 50.00}, 
                          order_by='name ASC',
                          limit=10)

# Определенные колонки
names = db.select('products', columns=['name', 'price'])
```

#### `select_one(table_name, columns=None, where=None)`
Выбирает одну запись из таблицы.

```python
product = db.select_one('products', where={'id': 1})
```

#### `count(table_name, where=None)`
Подсчитывает количество записей.

```python
total_products = db.count('products')
expensive_products = db.count('products', where={'price': 100.00})
```

### UPDATE операции

#### `update(table_name, data, where=None)`
Обновляет записи в таблице.

```python
# Обновить одну запись
updated_count = db.update('products', 
                         {'price': 899.99}, 
                         where={'id': 1})

# Обновить все записи
updated_count = db.update('products', {'discount': 0.1})
```

### DELETE операции

#### `delete(table_name, where=None)`
Удаляет записи из таблицы.

```python
# Удалить одну запись
deleted_count = db.delete('products', where={'id': 1})

# Удалить все записи (осторожно!)
deleted_count = db.delete('products')
```

#### `truncate(table_name, cascade=False)`
Очищает таблицу (удаляет все записи).

```python
db.truncate('products')
```

### Утилиты

#### `table_exists(table_name)`
Проверяет существование таблицы.

```python
if db.table_exists('products'):
    print("Таблица существует")
```

#### `get_table_info(table_name)`
Получает информацию о структуре таблицы.

```python
columns = db.get_table_info('products')
for col in columns:
    print(f"{col['column_name']}: {col['data_type']}")
```

#### `get_all_tables()`
Получает список всех таблиц.

```python
tables = db.get_all_tables()
print(f"Таблицы: {tables}")
```

#### `execute_raw_sql(query, params=None)`
Выполняет произвольный SQL запрос.

```python
result = db.execute_raw_sql("""
    SELECT p.name, c.name as category 
    FROM products p 
    JOIN categories c ON p.category_id = c.id
""")
```

## Примеры использования

### Пример 1: Управление пользователями

```python
from database_driver import PostgreSQLDriver

with PostgreSQLDriver() as db:
    # Создаем таблицу пользователей
    db.create_table('users', {
        'id': 'SERIAL PRIMARY KEY',
        'username': 'VARCHAR(50) UNIQUE NOT NULL',
        'email': 'VARCHAR(100) UNIQUE NOT NULL',
        'created_at': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP'
    })
    
    # Добавляем пользователей
    users = [
        {'username': 'alice', 'email': 'alice@example.com'},
        {'username': 'bob', 'email': 'bob@example.com'},
        {'username': 'charlie', 'email': 'charlie@example.com'}
    ]
    db.insert_many('users', users)
    
    # Получаем всех пользователей
    all_users = db.select('users', order_by='username')
    print(f"Всего пользователей: {len(all_users)}")
    
    # Находим пользователя по email
    user = db.select_one('users', where={'email': 'alice@example.com'})
    if user:
        print(f"Найден: {user['username']}")
    
    # Обновляем пользователя
    db.update('users', {'email': 'alice.new@example.com'}, where={'id': user['id']})
    
    # Подсчитываем пользователей
    total = db.count('users')
    print(f"Общее количество: {total}")
```

### Пример 2: Работа с транзакциями

```python
from database_driver import PostgreSQLDriver

with PostgreSQLDriver() as db:
    # Создаем таблицы для демонстрации связей
    db.create_table('categories', {
        'id': 'SERIAL PRIMARY KEY',
        'name': 'VARCHAR(100) NOT NULL'
    })
    
    db.create_table('products', {
        'id': 'SERIAL PRIMARY KEY',
        'name': 'VARCHAR(200) NOT NULL',
        'price': 'DECIMAL(10,2) NOT NULL',
        'category_id': 'INTEGER REFERENCES categories(id)'
    })
    
    # Добавляем категории
    categories = [
        {'name': 'Электроника'},
        {'name': 'Одежда'},
        {'name': 'Книги'}
    ]
    db.insert_many('categories', categories)
    
    # Добавляем продукты
    products = [
        {'name': 'iPhone', 'price': 999.99, 'category_id': 1},
        {'name': 'Футболка', 'price': 29.99, 'category_id': 2},
        {'name': 'Python для начинающих', 'price': 49.99, 'category_id': 3}
    ]
    db.insert_many('products', products)
    
    # Сложный запрос с JOIN
    result = db.execute_raw_sql("""
        SELECT p.name, p.price, c.name as category
        FROM products p
        JOIN categories c ON p.category_id = c.id
        ORDER BY p.price DESC
    """)
    
    print("Продукты с категориями:")
    for row in result:
        print(f"  {row['name']} - {row['price']} руб. ({row['category']})")
```

## Обработка ошибок

```python
from database_driver import PostgreSQLDriver

try:
    with PostgreSQLDriver() as db:
        # Ваши операции с базой данных
        db.insert('users', {'name': 'Test User'})
        
except Exception as e:
    print(f"Ошибка: {e}")
    # Логи автоматически записываются
```

## Логирование

Модуль использует стандартный модуль `logging` Python. Для настройки логирования:

```python
import logging

# Настройка уровня логирования
logging.basicConfig(level=logging.DEBUG)

# Или только для драйвера
logging.getLogger('database_driver').setLevel(logging.INFO)
```

## Безопасность

- Все SQL запросы используют параметризованные запросы для предотвращения SQL инъекций
- Пароли и другие чувствительные данные должны храниться в переменных окружения
- Используйте контекстный менеджер для автоматического закрытия соединений

## Требования

- Python 3.7+
- psycopg2-binary
- python-dotenv

## Лицензия

MIT License
