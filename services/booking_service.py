"""
Сервис для работы с бронированиями
"""

from typing import List, Optional, Dict, Any
from datetime import date, time
from models.booking import Booking, BookingStatus
from database.database_driver import PostgreSQLDriver
import logging

logger = logging.getLogger(__name__)


class BookingService:
    """Сервис для работы с бронированиями"""
    
    def __init__(self, db: PostgreSQLDriver):
        self.db = db
    
    def create_booking(self, booking_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Создает новое бронирование
        
        Args:
            booking_data: Данные бронирования
            
        Returns:
            Dict: Результат операции
        """
        try:
            booking = Booking(
                user_id=booking_data.get('user_id', 0),
                table_id=booking_data.get('table_id', 0),
                booking_date=booking_data.get('booking_date'),
                start_time=booking_data.get('start_time'),
                end_time=booking_data.get('end_time'),
                status=booking_data.get('status', BookingStatus.PENDING.value),
                notes=booking_data.get('notes', '')
            )
            
            booking_id = Booking.create(self.db, booking)
            
            if booking_id:
                created_booking = Booking.get_by_id(self.db, booking_id)
                return {
                    'success': True,
                    'message': 'Бронирование создано успешно',
                    'data': created_booking.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Ошибка создания бронирования',
                    'data': None
                }
                
        except ValueError as e:
            logger.warning(f"Ошибка валидации бронирования: {e}")
            return {
                'success': False,
                'message': str(e),
                'data': None
            }
        except Exception as e:
            logger.error(f"Ошибка создания бронирования: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_booking(self, booking_id: int) -> Dict[str, Any]:
        """
        Получает бронирование по ID
        
        Args:
            booking_id: ID бронирования
            
        Returns:
            Dict: Результат операции
        """
        try:
            booking = Booking.get_by_id(self.db, booking_id)
            
            if booking:
                return {
                    'success': True,
                    'message': 'Бронирование найдено',
                    'data': booking.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Бронирование не найдено',
                    'data': None
                }
                
        except Exception as e:
            logger.error(f"Ошибка получения бронирования {booking_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_user_bookings(self, user_id: int, status: Optional[str] = None, 
                         limit: Optional[int] = None, offset: Optional[int] = None) -> Dict[str, Any]:
        """
        Получает бронирования пользователя
        
        Args:
            user_id: ID пользователя
            status: Фильтр по статусу
            limit: Лимит записей
            offset: Смещение
            
        Returns:
            Dict: Результат операции
        """
        try:
            bookings = Booking.get_by_user(self.db, user_id, status=status, limit=limit, offset=offset)
            bookings_data = [booking.to_dict() for booking in bookings]
            
            return {
                'success': True,
                'message': f'Найдено {len(bookings_data)} бронирований',
                'data': bookings_data
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения бронирований пользователя {user_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
    
    def get_table_bookings(self, table_id: int, booking_date: Optional[date] = None, 
                          status: Optional[str] = None) -> Dict[str, Any]:
        """
        Получает бронирования стола
        
        Args:
            table_id: ID стола
            booking_date: Фильтр по дате
            status: Фильтр по статусу
            
        Returns:
            Dict: Результат операции
        """
        try:
            bookings = Booking.get_by_table(self.db, table_id, booking_date=booking_date, status=status)
            bookings_data = [booking.to_dict() for booking in bookings]
            
            return {
                'success': True,
                'message': f'Найдено {len(bookings_data)} бронирований',
                'data': bookings_data
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения бронирований стола {table_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
    
    def get_date_bookings(self, booking_date: date, status: Optional[str] = None) -> Dict[str, Any]:
        """
        Получает все бронирования на определенную дату
        
        Args:
            booking_date: Дата бронирования
            status: Фильтр по статусу
            
        Returns:
            Dict: Результат операции
        """
        try:
            bookings = Booking.get_by_date(self.db, booking_date, status=status)
            bookings_data = [booking.to_dict() for booking in bookings]
            
            return {
                'success': True,
                'message': f'Найдено {len(bookings_data)} бронирований на {booking_date}',
                'data': bookings_data
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения бронирований на дату {booking_date}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
    
    def get_all_bookings(self, status: Optional[str] = None, limit: Optional[int] = None, 
                        offset: Optional[int] = None) -> Dict[str, Any]:
        """
        Получает все бронирования
        
        Args:
            status: Фильтр по статусу
            limit: Лимит записей
            offset: Смещение
            
        Returns:
            Dict: Результат операции
        """
        try:
            bookings = Booking.get_all(self.db, status=status, limit=limit, offset=offset)
            bookings_data = [booking.to_dict() for booking in bookings]
            
            return {
                'success': True,
                'message': f'Найдено {len(bookings_data)} бронирований',
                'data': bookings_data
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения всех бронирований: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
    
    def check_availability(self, table_id: int, booking_date: date, 
                          start_time: time, end_time: time) -> Dict[str, Any]:
        """
        Проверяет доступность стола на указанное время
        
        Args:
            table_id: ID стола
            booking_date: Дата бронирования
            start_time: Время начала
            end_time: Время окончания
            
        Returns:
            Dict: Результат проверки
        """
        try:
            conflicts = Booking.check_time_conflicts(self.db, table_id, booking_date, start_time, end_time)
            
            is_available = len(conflicts) == 0
            
            return {
                'success': True,
                'message': 'Проверка доступности выполнена',
                'data': {
                    'is_available': is_available,
                    'conflicts': [conflict.to_dict() for conflict in conflicts] if conflicts else []
                }
            }
                
        except Exception as e:
            logger.error(f"Ошибка проверки доступности стола {table_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_available_times(self, table_id: int, booking_date: date, 
                           duration_minutes: int = 120) -> Dict[str, Any]:
        """
        Получает доступные временные слоты для стола
        
        Args:
            table_id: ID стола
            booking_date: Дата бронирования
            duration_minutes: Продолжительность в минутах
            
        Returns:
            Dict: Результат операции
        """
        try:
            available_slots = Booking.get_available_times(self.db, table_id, booking_date, duration_minutes)
            
            # Преобразуем слоты в строки для JSON
            slots_data = []
            for start_time, end_time in available_slots:
                slots_data.append({
                    'start_time': start_time.strftime('%H:%M'),
                    'end_time': end_time.strftime('%H:%M')
                })
            
            return {
                'success': True,
                'message': f'Найдено {len(slots_data)} доступных слотов',
                'data': slots_data
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения доступных слотов для стола {table_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
    
    def update_booking(self, booking_id: int, booking_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Обновляет данные бронирования
        
        Args:
            booking_id: ID бронирования
            booking_data: Данные для обновления
            
        Returns:
            Dict: Результат операции
        """
        try:
            success = Booking.update(self.db, booking_id, booking_data)
            
            if success:
                updated_booking = Booking.get_by_id(self.db, booking_id)
                return {
                    'success': True,
                    'message': 'Бронирование обновлено успешно',
                    'data': updated_booking.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Бронирование не найдено или не обновлено',
                    'data': None
                }
                
        except ValueError as e:
            logger.warning(f"Ошибка валидации при обновлении бронирования {booking_id}: {e}")
            return {
                'success': False,
                'message': str(e),
                'data': None
            }
        except Exception as e:
            logger.error(f"Ошибка обновления бронирования {booking_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def cancel_booking(self, booking_id: int) -> Dict[str, Any]:
        """
        Отменяет бронирование
        
        Args:
            booking_id: ID бронирования
            
        Returns:
            Dict: Результат операции
        """
        try:
            success = Booking.cancel(self.db, booking_id)
            
            if success:
                cancelled_booking = Booking.get_by_id(self.db, booking_id)
                return {
                    'success': True,
                    'message': 'Бронирование отменено успешно',
                    'data': cancelled_booking.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Бронирование не найдено',
                    'data': None
                }
                
        except Exception as e:
            logger.error(f"Ошибка отмены бронирования {booking_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def confirm_booking(self, booking_id: int) -> Dict[str, Any]:
        """
        Подтверждает бронирование
        
        Args:
            booking_id: ID бронирования
            
        Returns:
            Dict: Результат операции
        """
        try:
            success = Booking.confirm(self.db, booking_id)
            
            if success:
                confirmed_booking = Booking.get_by_id(self.db, booking_id)
                return {
                    'success': True,
                    'message': 'Бронирование подтверждено успешно',
                    'data': confirmed_booking.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Бронирование не найдено',
                    'data': None
                }
                
        except Exception as e:
            logger.error(f"Ошибка подтверждения бронирования {booking_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def delete_booking(self, booking_id: int) -> Dict[str, Any]:
        """
        Удаляет бронирование
        
        Args:
            booking_id: ID бронирования
            
        Returns:
            Dict: Результат операции
        """
        try:
            success = Booking.delete(self.db, booking_id)
            
            if success:
                return {
                    'success': True,
                    'message': 'Бронирование удалено успешно',
                    'data': None
                }
            else:
                return {
                    'success': False,
                    'message': 'Бронирование не найдено',
                    'data': None
                }
                
        except Exception as e:
            logger.error(f"Ошибка удаления бронирования {booking_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_booking_statistics(self, start_date: date, end_date: date) -> Dict[str, Any]:
        """
        Получает статистику бронирований за период
        
        Args:
            start_date: Начальная дата
            end_date: Конечная дата
            
        Returns:
            Dict: Статистика бронирований
        """
        try:
            stats = Booking.get_statistics(self.db, start_date, end_date)
            
            return {
                'success': True,
                'message': 'Статистика получена',
                'data': stats
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения статистики бронирований: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_booking_statuses(self) -> Dict[str, Any]:
        """
        Получает список всех возможных статусов бронирования
        
        Returns:
            Dict: Список статусов
        """
        try:
            statuses = [status.value for status in BookingStatus]
            
            return {
                'success': True,
                'message': 'Список статусов получен',
                'data': statuses
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения списка статусов: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
