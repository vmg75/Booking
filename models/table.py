"""
Модель стола для системы бронирования столов в ресторане
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from database.database_driver import PostgreSQLDriver


class Table:
    """
    Модель стола в ресторане
    
    Атрибуты:
        id: Уникальный идентификатор стола
        number: Номер стола
        capacity: Вместимость стола (количество мест)
        is_active: Активен ли стол для бронирования
        created_at: Дата создания записи
    """
    
    def __init__(self, 
                 id: Optional[int] = None,
                 number: str = "",
                 capacity: int = 0,
                 is_active: bool = True,
                 created_at: Optional[datetime] = None):
        self.id = id
        self.number = number
        self.capacity = capacity
        self.is_active = is_active
        self.created_at = created_at or datetime.now()
    
    def __repr__(self):
        return f"Table(id={self.id}, number='{self.number}', capacity={self.capacity})"
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразует объект стола в словарь"""
        return {
            'id': self.id,
            'number': self.number,
            'capacity': self.capacity,
            'is_active': self.is_active,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Table':
        """Создает объект стола из словаря"""
        return cls(
            id=data.get('id'),
            number=data.get('number', ''),
            capacity=data.get('capacity', 0),
            is_active=data.get('is_active', True),
            created_at=data.get('created_at')
        )
    
    def validate(self) -> tuple[bool, str]:
        """
        Валидирует данные стола
        
        Returns:
            tuple: (is_valid, error_message)
        """
        if not self.number or len(self.number.strip()) < 1:
            return False, "Номер стола не может быть пустым"
        
        if self.capacity <= 0:
            return False, "Вместимость стола должна быть больше 0"
        
        if self.capacity > 20:
            return False, "Вместимость стола не может быть больше 20"
        
        
        return True, ""
    
    # ==================== DATABASE OPERATIONS ====================
    
    @staticmethod
    def create(db: PostgreSQLDriver, table: 'Table') -> Optional[int]:
        """
        Создает новый стол в базе данных
        
        Args:
            db: Экземпляр драйвера базы данных
            table: Объект стола
            
        Returns:
            int или None: ID созданного стола
        """
        # Валидация данных
        is_valid, error_msg = table.validate()
        if not is_valid:
            raise ValueError(f"Ошибка валидации: {error_msg}")
        
        # Проверка уникальности номера стола
        existing_table = Table.get_by_number(db, table.number)
        if existing_table:
            raise ValueError("Стол с таким номером уже существует")
        
        data = {
            'number': table.number.strip(),
            'capacity': table.capacity,
            'is_active': table.is_active
        }
        
        return db.insert('tables', data)
    
    @staticmethod
    def get_by_id(db: PostgreSQLDriver, table_id: int) -> Optional['Table']:
        """
        Получает стол по ID
        
        Args:
            db: Экземпляр драйвера базы данных
            table_id: ID стола
            
        Returns:
            Table или None: Объект стола
        """
        result = db.select_one('tables', where={'id': table_id})
        return Table.from_dict(result) if result else None
    
    @staticmethod
    def get_by_number(db: PostgreSQLDriver, number: str) -> Optional['Table']:
        """
        Получает стол по номеру
        
        Args:
            db: Экземпляр драйвера базы данных
            number: Номер стола
            
        Returns:
            Table или None: Объект стола
        """
        result = db.select_one('tables', where={'number': number.strip()})
        return Table.from_dict(result) if result else None
    
    @staticmethod
    def get_all(db: PostgreSQLDriver, 
                active_only: bool = False,
                limit: Optional[int] = None, 
                offset: Optional[int] = None) -> List['Table']:
        """
        Получает все столы
        
        Args:
            db: Экземпляр драйвера базы данных
            active_only: Только активные столы
            limit: Лимит записей
            offset: Смещение
            
        Returns:
            List[Table]: Список столов
        """
        where_conditions = {}
        if active_only:
            where_conditions['is_active'] = True
        
        results = db.select('tables', 
                           where=where_conditions if where_conditions else None,
                           order_by='number ASC', 
                           limit=limit, 
                           offset=offset)
        return [Table.from_dict(row) for row in results]
    
    @staticmethod
    def get_by_capacity(db: PostgreSQLDriver, min_capacity: int, max_capacity: Optional[int] = None) -> List['Table']:
        """
        Получает столы по вместимости
        
        Args:
            db: Экземпляр драйвера базы данных
            min_capacity: Минимальная вместимость
            max_capacity: Максимальная вместимость (опционально)
            
        Returns:
            List[Table]: Список столов
        """
        query = "SELECT * FROM tables WHERE capacity >= %s AND is_active = true"
        params = [min_capacity]
        
        if max_capacity:
            query += " AND capacity <= %s"
            params.append(max_capacity)
        
        query += " ORDER BY capacity ASC"
        
        results = db.execute_query(query, tuple(params))
        return [Table.from_dict(row) for row in results] if results else []
    
    
    @staticmethod
    def update(db: PostgreSQLDriver, table_id: int, table_data: Dict[str, Any]) -> bool:
        """
        Обновляет данные стола
        
        Args:
            db: Экземпляр драйвера базы данных
            table_id: ID стола
            table_data: Данные для обновления
            
        Returns:
            bool: True если обновление прошло успешно
        """
        # Создаем временный объект для валидации
        temp_table = Table(
            number=table_data.get('number', ''),
            capacity=table_data.get('capacity', 0),
            is_active=table_data.get('is_active', True)
        )
        
        # Валидация данных
        is_valid, error_msg = temp_table.validate()
        if not is_valid:
            raise ValueError(f"Ошибка валидации: {error_msg}")
        
        # Проверка уникальности номера стола (если номер изменяется)
        if 'number' in table_data:
            existing_table = Table.get_by_number(db, table_data['number'])
            if existing_table and existing_table.id != table_id:
                raise ValueError("Стол с таким номером уже существует")
        
        # Подготавливаем данные для обновления
        update_data = {}
        if 'number' in table_data:
            update_data['number'] = table_data['number'].strip()
        if 'capacity' in table_data:
            update_data['capacity'] = table_data['capacity']
        if 'is_active' in table_data:
            update_data['is_active'] = table_data['is_active']
        
        updated_count = db.update('tables', update_data, where={'id': table_id})
        return updated_count > 0
    
    @staticmethod
    def delete(db: PostgreSQLDriver, table_id: int) -> bool:
        """
        Удаляет стол
        
        Args:
            db: Экземпляр драйвера базы данных
            table_id: ID стола
            
        Returns:
            bool: True если удаление прошло успешно
        """
        deleted_count = db.delete('tables', where={'id': table_id})
        return deleted_count > 0
    
    @staticmethod
    def count(db: PostgreSQLDriver, active_only: bool = False) -> int:
        """
        Подсчитывает количество столов
        
        Args:
            db: Экземпляр драйвера базы данных
            active_only: Только активные столы
            
        Returns:
            int: Количество столов
        """
        where_conditions = {}
        if active_only:
            where_conditions['is_active'] = True
        
        return db.count('tables', where=where_conditions if where_conditions else None)
    
    @staticmethod
    def search(db: PostgreSQLDriver, query: str) -> List['Table']:
        """
        Поиск столов по номеру
        
        Args:
            db: Экземпляр драйвера базы данных
            query: Поисковый запрос
            
        Returns:
            List[Table]: Список найденных столов
        """
        search_query = """
            SELECT * FROM tables 
            WHERE number ILIKE %s 
            ORDER BY number
        """
        
        search_pattern = f"%{query}%"
        results = db.execute_query(search_query, (search_pattern,))
        return [Table.from_dict(row) for row in results] if results else []
    
    @staticmethod
    def get_available_capacities(db: PostgreSQLDriver) -> List[int]:
        """
        Получает список всех доступных вместимостей столов
        
        Args:
            db: Экземпляр драйвера базы данных
            
        Returns:
            List[int]: Список уникальных вместимостей
        """
        query = """
            SELECT DISTINCT capacity 
            FROM tables 
            WHERE is_active = true 
            ORDER BY capacity
        """
        
        results = db.execute_query(query)
        return [row['capacity'] for row in results] if results else []
    
