"""
Модель пользователя для системы бронирования столов в ресторане
"""

from datetime import datetime
from typing import Optional, Dict, Any
from database.database_driver import PostgreSQLDriver


class User:
    """
    Модель пользователя системы бронирования
    
    Атрибуты:
        id: Уникальный идентификатор пользователя
        name: Имя пользователя
        email: Email пользователя
        phone: Номер телефона (уникальный)
        created_at: Дата создания записи
    """
    
    def __init__(self, 
                 id: Optional[int] = None,
                 name: str = "",
                 email: str = "",
                 phone: str = "",
                 created_at: Optional[datetime] = None):
        self.id = id
        self.name = name
        self.email = email
        self.phone = phone
        self.created_at = created_at or datetime.now()
    
    def __repr__(self):
        return f"User(id={self.id}, name='{self.name}', email='{self.email}')"
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразует объект пользователя в словарь"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'User':
        """Создает объект пользователя из словаря"""
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            email=data.get('email', ''),
            phone=data.get('phone', ''),
            created_at=data.get('created_at')
        )
    
    def validate(self) -> tuple[bool, str]:
        """
        Валидирует данные пользователя
        
        Returns:
            tuple: (is_valid, error_message)
        """
        if not self.name or len(self.name.strip()) < 2:
            return False, "Имя должно содержать минимум 2 символа"
        
        if not self.email or '@' not in self.email:
            return False, "Некорректный email адрес"
        
        if not self.phone or len(self.phone.strip()) < 10:
            return False, "Номер телефона должен содержать минимум 10 символов"
        
        return True, ""
    
    # ==================== DATABASE OPERATIONS ====================
    
    @staticmethod
    def create(db: PostgreSQLDriver, user: 'User') -> Optional[int]:
        """
        Создает нового пользователя в базе данных
        
        Args:
            db: Экземпляр драйвера базы данных
            user: Объект пользователя
            
        Returns:
            int или None: ID созданного пользователя
        """
        # Валидация данных
        is_valid, error_msg = user.validate()
        if not is_valid:
            raise ValueError(f"Ошибка валидации: {error_msg}")
        
        # Проверка уникальности email
        existing_user = User.get_by_email(db, user.email)
        if existing_user:
            raise ValueError("Пользователь с таким email уже существует")
        
        data = {
            'name': user.name.strip(),
            'email': user.email.strip().lower(),
            'phone': user.phone.strip()
        }
        
        return db.insert('users', data)
    
    @staticmethod
    def get_by_id(db: PostgreSQLDriver, user_id: int) -> Optional['User']:
        """
        Получает пользователя по ID
        
        Args:
            db: Экземпляр драйвера базы данных
            user_id: ID пользователя
            
        Returns:
            User или None: Объект пользователя
        """
        result = db.select_one('users', where={'id': user_id})
        return User.from_dict(result) if result else None
    
    @staticmethod
    def get_by_email(db: PostgreSQLDriver, email: str) -> Optional['User']:
        """
        Получает пользователя по email
        
        Args:
            db: Экземпляр драйвера базы данных
            email: Email пользователя
            
        Returns:
            User или None: Объект пользователя
        """
        result = db.select_one('users', where={'email': email.strip().lower()})
        return User.from_dict(result) if result else None
    
    @staticmethod
    def get_all(db: PostgreSQLDriver, 
                limit: Optional[int] = None, 
                offset: Optional[int] = None) -> list['User']:
        """
        Получает всех пользователей
        
        Args:
            db: Экземпляр драйвера базы данных
            limit: Лимит записей
            offset: Смещение
            
        Returns:
            list[User]: Список пользователей
        """
        results = db.select('users', order_by='created_at DESC', limit=limit, offset=offset)
        return [User.from_dict(row) for row in results]
    
    @staticmethod
    def update(db: PostgreSQLDriver, user_id: int, user_data: Dict[str, Any]) -> bool:
        """
        Обновляет данные пользователя
        
        Args:
            db: Экземпляр драйвера базы данных
            user_id: ID пользователя
            user_data: Данные для обновления
            
        Returns:
            bool: True если обновление прошло успешно
        """
        # Создаем временный объект для валидации
        temp_user = User(
            name=user_data.get('name', ''),
            email=user_data.get('email', ''),
            phone=user_data.get('phone', '')
        )
        
        # Валидация данных
        is_valid, error_msg = temp_user.validate()
        if not is_valid:
            raise ValueError(f"Ошибка валидации: {error_msg}")
        
        # Проверка уникальности email (если email изменяется)
        if 'email' in user_data:
            existing_user = User.get_by_email(db, user_data['email'])
            if existing_user and existing_user.id != user_id:
                raise ValueError("Пользователь с таким email уже существует")
        
        # Подготавливаем данные для обновления
        update_data = {}
        if 'name' in user_data:
            update_data['name'] = user_data['name'].strip()
        if 'email' in user_data:
            update_data['email'] = user_data['email'].strip().lower()
        if 'phone' in user_data:
            update_data['phone'] = user_data['phone'].strip()
        
        updated_count = db.update('users', update_data, where={'id': user_id})
        return updated_count > 0
    
    @staticmethod
    def delete(db: PostgreSQLDriver, user_id: int) -> bool:
        """
        Удаляет пользователя
        
        Args:
            db: Экземпляр драйвера базы данных
            user_id: ID пользователя
            
        Returns:
            bool: True если удаление прошло успешно
        """
        deleted_count = db.delete('users', where={'id': user_id})
        return deleted_count > 0
    
    @staticmethod
    def count(db: PostgreSQLDriver) -> int:
        """
        Подсчитывает количество пользователей
        
        Args:
            db: Экземпляр драйвера базы данных
            
        Returns:
            int: Количество пользователей
        """
        return db.count('users')
    
    @staticmethod
    def search(db: PostgreSQLDriver, query: str) -> list['User']:
        """
        Поиск пользователей по имени или email
        
        Args:
            db: Экземпляр драйвера базы данных
            query: Поисковый запрос
            
        Returns:
            list[User]: Список найденных пользователей
        """
        search_query = f"""
            SELECT * FROM users 
            WHERE name ILIKE %s OR email ILIKE %s 
            ORDER BY name
        """
        
        search_pattern = f"%{query}%"
        results = db.execute_query(search_query, (search_pattern, search_pattern))
        return [User.from_dict(row) for row in results] if results else []
