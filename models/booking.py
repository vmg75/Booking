"""
Модель бронирования для системы бронирования столов в ресторане
"""

from datetime import datetime, date, time
from typing import Optional, Dict, Any, List
from enum import Enum
from database.database_driver import PostgreSQLDriver


class BookingStatus(Enum):
    """Статусы бронирования"""
    PENDING = "pending"      # Ожидает подтверждения
    CONFIRMED = "confirmed"  # Подтверждено
    CANCELLED = "cancelled"   # Отменено
    COMPLETED = "completed"  # Завершено
    NO_SHOW = "no_show"      # Не явился


class Booking:
    """
    Модель бронирования стола
    
    Атрибуты:
        id: Уникальный идентификатор бронирования
        user_id: ID пользователя
        table_id: ID стола
        booking_date: Дата бронирования
        start_time: Время начала
        end_time: Время окончания
        status: Статус бронирования
        notes: Дополнительные заметки
        created_at: Дата создания записи
        updated_at: Дата последнего обновления
    """
    
    def __init__(self, 
                 id: Optional[int] = None,
                 user_id: int = 0,
                 table_id: int = 0,
                 booking_date: Optional[date] = None,
                 start_time: Optional[time] = None,
                 end_time: Optional[time] = None,
                 status: str = BookingStatus.PENDING.value,
                 notes: str = "",
                 created_at: Optional[datetime] = None,
                 updated_at: Optional[datetime] = None):
        self.id = id
        self.user_id = user_id
        self.table_id = table_id
        self.booking_date = booking_date
        self.start_time = start_time
        self.end_time = end_time
        self.status = status
        self.notes = notes
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()
    
    def __repr__(self):
        return f"Booking(id={self.id}, user_id={self.user_id}, table_id={self.table_id}, date={self.booking_date}, status='{self.status}')"
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразует объект бронирования в словарь"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'table_id': self.table_id,
            'booking_date': self.booking_date,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Booking':
        """Создает объект бронирования из словаря"""
        return cls(
            id=data.get('id'),
            user_id=data.get('user_id', 0),
            table_id=data.get('table_id', 0),
            booking_date=data.get('booking_date'),
            start_time=data.get('start_time'),
            end_time=data.get('end_time'),
            status=data.get('status', BookingStatus.PENDING.value),
            notes=data.get('notes', ''),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )
    
    def validate(self) -> tuple[bool, str]:
        """
        Валидирует данные бронирования
        
        Returns:
            tuple: (is_valid, error_message)
        """
        if self.user_id <= 0:
            return False, "ID пользователя должен быть больше 0"
        
        if self.table_id <= 0:
            return False, "ID стола должен быть больше 0"
        
        if not self.booking_date:
            return False, "Дата бронирования обязательна"
        
        if not self.start_time:
            return False, "Время начала обязательно"
        
        if not self.end_time:
            return False, "Время окончания обязательно"
        
        # Преобразуем строки в соответствующие типы для сравнения
        booking_date_obj = self.booking_date
        if isinstance(self.booking_date, str):
            from datetime import datetime
            booking_date_obj = datetime.strptime(self.booking_date, '%Y-%m-%d').date()
        
        start_time_obj = self.start_time
        if isinstance(self.start_time, str):
            from datetime import datetime
            start_time_obj = datetime.strptime(self.start_time, '%H:%M:%S').time()
        
        end_time_obj = self.end_time
        if isinstance(self.end_time, str):
            from datetime import datetime
            end_time_obj = datetime.strptime(self.end_time, '%H:%M:%S').time()
        
        if start_time_obj >= end_time_obj:
            return False, "Время начала должно быть раньше времени окончания"
        
        # Проверка на прошедшую дату
        today = date.today()
        if booking_date_obj < today:
            return False, "Нельзя бронировать стол на прошедшую дату"
        
        # Проверка статуса
        valid_statuses = [status.value for status in BookingStatus]
        if self.status not in valid_statuses:
            return False, f"Некорректный статус бронирования. Допустимые: {', '.join(valid_statuses)}"
        
        return True, ""
    
    def get_duration_minutes(self) -> int:
        """Возвращает продолжительность бронирования в минутах"""
        if not self.start_time or not self.end_time:
            return 0
        
        start_minutes = self.start_time.hour * 60 + self.start_time.minute
        end_minutes = self.end_time.hour * 60 + self.end_time.minute
        return end_minutes - start_minutes
    
    def is_active(self) -> bool:
        """Проверяет, является ли бронирование активным"""
        return self.status in [BookingStatus.PENDING.value, BookingStatus.CONFIRMED.value]
    
    # ==================== DATABASE OPERATIONS ====================
    
    @staticmethod
    def create(db: PostgreSQLDriver, booking: 'Booking') -> Optional[int]:
        """
        Создает новое бронирование в базе данных
        
        Args:
            db: Экземпляр драйвера базы данных
            booking: Объект бронирования
            
        Returns:
            int или None: ID созданного бронирования
        """
        # Валидация данных
        is_valid, error_msg = booking.validate()
        if not is_valid:
            raise ValueError(f"Ошибка валидации: {error_msg}")
        
        # Преобразуем строки в соответствующие типы для сохранения в БД
        booking_date_obj = booking.booking_date
        if isinstance(booking.booking_date, str):
            from datetime import datetime
            booking_date_obj = datetime.strptime(booking.booking_date, '%Y-%m-%d').date()
        
        start_time_obj = booking.start_time
        if isinstance(booking.start_time, str):
            from datetime import datetime
            start_time_obj = datetime.strptime(booking.start_time, '%H:%M:%S').time()
        
        end_time_obj = booking.end_time
        if isinstance(booking.end_time, str):
            from datetime import datetime
            end_time_obj = datetime.strptime(booking.end_time, '%H:%M:%S').time()
        
        # Проверка конфликтов времени
        conflicts = Booking.check_time_conflicts(db, booking.table_id, booking_date_obj, 
                                               start_time_obj, end_time_obj)
        if conflicts:
            raise ValueError("Выбранное время уже забронировано")
        
        data = {
            'user_id': booking.user_id,
            'table_id': booking.table_id,
            'booking_date': booking_date_obj,
            'start_time': start_time_obj,
            'end_time': end_time_obj,
            'status': booking.status,
            'notes': booking.notes.strip()
        }
        
        return db.insert('bookings', data)
    
    @staticmethod
    def get_by_id(db: PostgreSQLDriver, booking_id: int) -> Optional['Booking']:
        """
        Получает бронирование по ID
        
        Args:
            db: Экземпляр драйвера базы данных
            booking_id: ID бронирования
            
        Returns:
            Booking или None: Объект бронирования
        """
        result = db.select_one('bookings', where={'id': booking_id})
        return Booking.from_dict(result) if result else None
    
    @staticmethod
    def get_by_user(db: PostgreSQLDriver, user_id: int, 
                   status: Optional[str] = None,
                   limit: Optional[int] = None, 
                   offset: Optional[int] = None) -> List['Booking']:
        """
        Получает бронирования пользователя
        
        Args:
            db: Экземпляр драйвера базы данных
            user_id: ID пользователя
            status: Фильтр по статусу
            limit: Лимит записей
            offset: Смещение
            
        Returns:
            List[Booking]: Список бронирований
        """
        where_conditions = {'user_id': user_id}
        if status:
            where_conditions['status'] = status
        
        results = db.select('bookings', 
                           where=where_conditions,
                           order_by='booking_date DESC, start_time DESC', 
                           limit=limit, 
                           offset=offset)
        return [Booking.from_dict(row) for row in results]
    
    @staticmethod
    def get_by_table(db: PostgreSQLDriver, table_id: int, 
                    booking_date: Optional[date] = None,
                    status: Optional[str] = None) -> List['Booking']:
        """
        Получает бронирования стола
        
        Args:
            db: Экземпляр драйвера базы данных
            table_id: ID стола
            booking_date: Фильтр по дате
            status: Фильтр по статусу
            
        Returns:
            List[Booking]: Список бронирований
        """
        where_conditions = {'table_id': table_id}
        if booking_date:
            where_conditions['booking_date'] = booking_date
        if status:
            where_conditions['status'] = status
        
        results = db.select('bookings', 
                           where=where_conditions,
                           order_by='start_time ASC')
        return [Booking.from_dict(row) for row in results]
    
    @staticmethod
    def get_by_date(db: PostgreSQLDriver, booking_date: date, 
                   status: Optional[str] = None) -> List['Booking']:
        """
        Получает все бронирования на определенную дату
        
        Args:
            db: Экземпляр драйвера базы данных
            booking_date: Дата бронирования
            status: Фильтр по статусу
            
        Returns:
            List[Booking]: Список бронирований
        """
        where_conditions = {'booking_date': booking_date}
        if status:
            where_conditions['status'] = status
        
        results = db.select('bookings', 
                           where=where_conditions,
                           order_by='start_time ASC')
        return [Booking.from_dict(row) for row in results]
    
    @staticmethod
    def get_all(db: PostgreSQLDriver, 
                status: Optional[str] = None,
                limit: Optional[int] = None, 
                offset: Optional[int] = None) -> List['Booking']:
        """
        Получает все бронирования
        
        Args:
            db: Экземпляр драйвера базы данных
            status: Фильтр по статусу
            limit: Лимит записей
            offset: Смещение
            
        Returns:
            List[Booking]: Список бронирований
        """
        where_conditions = {}
        if status:
            where_conditions['status'] = status
        
        results = db.select('bookings', 
                           where=where_conditions if where_conditions else None,
                           order_by='booking_date DESC, start_time DESC', 
                           limit=limit, 
                           offset=offset)
        return [Booking.from_dict(row) for row in results]
    
    @staticmethod
    def check_time_conflicts(db: PostgreSQLDriver, table_id: int, booking_date: date, 
                           start_time: time, end_time: time, exclude_id: Optional[int] = None) -> List['Booking']:
        """
        Проверяет конфликты времени для стола
        
        Args:
            db: Экземпляр драйвера базы данных
            table_id: ID стола
            booking_date: Дата бронирования
            start_time: Время начала
            end_time: Время окончания
            exclude_id: ID бронирования для исключения (при обновлении)
            
        Returns:
            List[Booking]: Список конфликтующих бронирований
        """
        # Преобразуем строки в соответствующие типы
        booking_date_obj = booking_date
        if isinstance(booking_date, str):
            from datetime import datetime
            booking_date_obj = datetime.strptime(booking_date, '%Y-%m-%d').date()
        
        start_time_obj = start_time
        if isinstance(start_time, str):
            from datetime import datetime
            start_time_obj = datetime.strptime(start_time, '%H:%M:%S').time()
        
        end_time_obj = end_time
        if isinstance(end_time, str):
            from datetime import datetime
            end_time_obj = datetime.strptime(end_time, '%H:%M:%S').time()
        
        query = """
            SELECT * FROM bookings 
            WHERE table_id = %s 
            AND booking_date = %s 
            AND status IN ('pending', 'confirmed')
            AND (
                (start_time <= %s AND end_time > %s) OR
                (start_time < %s AND end_time >= %s) OR
                (start_time >= %s AND end_time <= %s)
            )
        """
        
        params = [table_id, booking_date_obj, start_time_obj, start_time_obj, end_time_obj, end_time_obj, start_time_obj, end_time_obj]
        
        if exclude_id:
            query += " AND id != %s"
            params.append(exclude_id)
        
        query += " ORDER BY start_time"
        
        results = db.execute_query(query, tuple(params))
        return [Booking.from_dict(row) for row in results] if results else []
    
    @staticmethod
    def get_available_times(db: PostgreSQLDriver, table_id: int, booking_date: date, 
                          duration_minutes: int = 120) -> List[tuple[time, time]]:
        """
        Получает доступные временные слоты для стола
        
        Args:
            db: Экземпляр драйвера базы данных
            table_id: ID стола
            booking_date: Дата бронирования
            duration_minutes: Продолжительность в минутах
            
        Returns:
            List[tuple[time, time]]: Список доступных временных слотов
        """
        # Получаем все бронирования на эту дату
        bookings = Booking.get_by_table(db, table_id, booking_date, BookingStatus.CONFIRMED.value)
        
        # Рабочие часы ресторана (10:00 - 23:00)
        restaurant_open = time(10, 0)
        restaurant_close = time(23, 0)
        
        # Создаем список занятых интервалов
        busy_intervals = []
        for booking in bookings:
            busy_intervals.append((booking.start_time, booking.end_time))
        
        # Сортируем по времени начала
        busy_intervals.sort()
        
        # Находим свободные интервалы
        available_slots = []
        current_time = restaurant_open
        
        for start_busy, end_busy in busy_intervals:
            # Если есть свободное время до начала занятого интервала
            if current_time < start_busy:
                # Проверяем, помещается ли нужная продолжительность
                slot_end = time(current_time.hour, current_time.minute + duration_minutes)
                if slot_end <= start_busy and slot_end <= restaurant_close:
                    available_slots.append((current_time, slot_end))
            
            # Обновляем текущее время
            current_time = max(current_time, end_busy)
        
        # Проверяем свободное время после последнего бронирования
        if current_time < restaurant_close:
            slot_end = time(current_time.hour, current_time.minute + duration_minutes)
            if slot_end <= restaurant_close:
                available_slots.append((current_time, slot_end))
        
        return available_slots
    
    @staticmethod
    def update(db: PostgreSQLDriver, booking_id: int, booking_data: Dict[str, Any]) -> bool:
        """
        Обновляет данные бронирования
        
        Args:
            db: Экземпляр драйвера базы данных
            booking_id: ID бронирования
            booking_data: Данные для обновления
            
        Returns:
            bool: True если обновление прошло успешно
        """
        # Создаем временный объект для валидации
        temp_booking = Booking(
            user_id=booking_data.get('user_id', 0),
            table_id=booking_data.get('table_id', 0),
            booking_date=booking_data.get('booking_date'),
            start_time=booking_data.get('start_time'),
            end_time=booking_data.get('end_time'),
            status=booking_data.get('status', BookingStatus.PENDING.value),
            notes=booking_data.get('notes', '')
        )
        
        # Валидация данных
        is_valid, error_msg = temp_booking.validate()
        if not is_valid:
            raise ValueError(f"Ошибка валидации: {error_msg}")
        
        # Проверка конфликтов времени (если изменяется время)
        if any(key in booking_data for key in ['table_id', 'booking_date', 'start_time', 'end_time']):
            conflicts = Booking.check_time_conflicts(
                db, 
                booking_data.get('table_id', temp_booking.table_id),
                booking_data.get('booking_date', temp_booking.booking_date),
                booking_data.get('start_time', temp_booking.start_time),
                booking_data.get('end_time', temp_booking.end_time),
                exclude_id=booking_id
            )
            if conflicts:
                raise ValueError("Выбранное время уже забронировано")
        
        # Подготавливаем данные для обновления
        update_data = {}
        if 'user_id' in booking_data:
            update_data['user_id'] = booking_data['user_id']
        if 'table_id' in booking_data:
            update_data['table_id'] = booking_data['table_id']
        if 'booking_date' in booking_data:
            update_data['booking_date'] = booking_data['booking_date']
        if 'start_time' in booking_data:
            update_data['start_time'] = booking_data['start_time']
        if 'end_time' in booking_data:
            update_data['end_time'] = booking_data['end_time']
        if 'status' in booking_data:
            update_data['status'] = booking_data['status']
        if 'notes' in booking_data:
            update_data['notes'] = booking_data['notes'].strip()
        
        update_data['updated_at'] = datetime.now()
        
        updated_count = db.update('bookings', update_data, where={'id': booking_id})
        return updated_count > 0
    
    @staticmethod
    def delete(db: PostgreSQLDriver, booking_id: int) -> bool:
        """
        Удаляет бронирование
        
        Args:
            db: Экземпляр драйвера базы данных
            booking_id: ID бронирования
            
        Returns:
            bool: True если удаление прошло успешно
        """
        deleted_count = db.delete('bookings', where={'id': booking_id})
        return deleted_count > 0
    
    @staticmethod
    def cancel(db: PostgreSQLDriver, booking_id: int) -> bool:
        """
        Отменяет бронирование
        
        Args:
            db: Экземпляр драйвера базы данных
            booking_id: ID бронирования
            
        Returns:
            bool: True если отмена прошла успешно
        """
        return Booking.update(db, booking_id, {'status': BookingStatus.CANCELLED.value})
    
    @staticmethod
    def confirm(db: PostgreSQLDriver, booking_id: int) -> bool:
        """
        Подтверждает бронирование
        
        Args:
            db: Экземпляр драйвера базы данных
            booking_id: ID бронирования
            
        Returns:
            bool: True если подтверждение прошло успешно
        """
        return Booking.update(db, booking_id, {'status': BookingStatus.CONFIRMED.value})
    
    @staticmethod
    def count(db: PostgreSQLDriver, status: Optional[str] = None) -> int:
        """
        Подсчитывает количество бронирований
        
        Args:
            db: Экземпляр драйвера базы данных
            status: Фильтр по статусу
            
        Returns:
            int: Количество бронирований
        """
        where_conditions = {}
        if status:
            where_conditions['status'] = status
        
        return db.count('bookings', where=where_conditions if where_conditions else None)
    
    @staticmethod
    def get_statistics(db: PostgreSQLDriver, start_date: date, end_date: date) -> Dict[str, Any]:
        """
        Получает статистику бронирований за период
        
        Args:
            db: Экземпляр драйвера базы данных
            start_date: Начальная дата
            end_date: Конечная дата
            
        Returns:
            Dict[str, Any]: Статистика бронирований
        """
        query = """
            SELECT 
                status,
                COUNT(*) as count,
                AVG(EXTRACT(EPOCH FROM (end_time - start_time))/60) as avg_duration_minutes
            FROM bookings 
            WHERE booking_date BETWEEN %s AND %s
            GROUP BY status
        """
        
        results = db.execute_query(query, (start_date, end_date))
        
        stats = {
            'total_bookings': 0,
            'by_status': {},
            'avg_duration_minutes': 0
        }
        
        if results:
            for row in results:
                status = row['status']
                count = row['count']
                avg_duration = row['avg_duration_minutes'] or 0
                
                stats['by_status'][status] = count
                stats['total_bookings'] += count
                stats['avg_duration_minutes'] = avg_duration
        
        return stats
