"""
Сервис для работы со столами
"""

from typing import List, Optional, Dict, Any
from models.table import Table
from database.database_driver import PostgreSQLDriver
import logging

logger = logging.getLogger(__name__)


class TableService:
    """Сервис для работы со столами"""
    
    def __init__(self, db: PostgreSQLDriver):
        self.db = db
    
    def create_table(self, table_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Создает новый стол
        
        Args:
            table_data: Данные стола
            
        Returns:
            Dict: Результат операции
        """
        try:
            table = Table(
                number=table_data.get('number', ''),
                capacity=table_data.get('capacity', 0),
                is_active=table_data.get('is_active', True)
            )
            
            table_id = Table.create(self.db, table)
            
            if table_id:
                created_table = Table.get_by_id(self.db, table_id)
                return {
                    'success': True,
                    'message': 'Стол создан успешно',
                    'data': created_table.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Ошибка создания стола',
                    'data': None
                }
                
        except ValueError as e:
            logger.warning(f"Ошибка валидации стола: {e}")
            return {
                'success': False,
                'message': str(e),
                'data': None
            }
        except Exception as e:
            logger.error(f"Ошибка создания стола: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_table(self, table_id: int) -> Dict[str, Any]:
        """
        Получает стол по ID
        
        Args:
            table_id: ID стола
            
        Returns:
            Dict: Результат операции
        """
        try:
            table = Table.get_by_id(self.db, table_id)
            
            if table:
                return {
                    'success': True,
                    'message': 'Стол найден',
                    'data': table.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Стол не найден',
                    'data': None
                }
                
        except Exception as e:
            logger.error(f"Ошибка получения стола {table_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_table_by_number(self, number: str) -> Dict[str, Any]:
        """
        Получает стол по номеру
        
        Args:
            number: Номер стола
            
        Returns:
            Dict: Результат операции
        """
        try:
            table = Table.get_by_number(self.db, number)
            
            if table:
                return {
                    'success': True,
                    'message': 'Стол найден',
                    'data': table.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Стол не найден',
                    'data': None
                }
                
        except Exception as e:
            logger.error(f"Ошибка получения стола по номеру {number}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_all_tables(self, active_only: bool = False, limit: Optional[int] = None, offset: Optional[int] = None) -> Dict[str, Any]:
        """
        Получает все столы
        
        Args:
            active_only: Только активные столы
            limit: Лимит записей
            offset: Смещение
            
        Returns:
            Dict: Результат операции
        """
        try:
            tables = Table.get_all(self.db, active_only=active_only, limit=limit, offset=offset)
            tables_data = [table.to_dict() for table in tables]
            
            return {
                'success': True,
                'message': f'Найдено {len(tables_data)} столов',
                'data': tables_data
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения всех столов: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
    
    def get_tables_by_capacity(self, min_capacity: int, max_capacity: Optional[int] = None) -> Dict[str, Any]:
        """
        Получает столы по вместимости
        
        Args:
            min_capacity: Минимальная вместимость
            max_capacity: Максимальная вместимость
            
        Returns:
            Dict: Результат операции
        """
        try:
            tables = Table.get_by_capacity(self.db, min_capacity, max_capacity)
            tables_data = [table.to_dict() for table in tables]
            
            return {
                'success': True,
                'message': f'Найдено {len(tables_data)} столов',
                'data': tables_data
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения столов по вместимости: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
    
    def update_table(self, table_id: int, table_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Обновляет данные стола
        
        Args:
            table_id: ID стола
            table_data: Данные для обновления
            
        Returns:
            Dict: Результат операции
        """
        try:
            success = Table.update(self.db, table_id, table_data)
            
            if success:
                updated_table = Table.get_by_id(self.db, table_id)
                return {
                    'success': True,
                    'message': 'Стол обновлен успешно',
                    'data': updated_table.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Стол не найден или не обновлен',
                    'data': None
                }
                
        except ValueError as e:
            logger.warning(f"Ошибка валидации при обновлении стола {table_id}: {e}")
            return {
                'success': False,
                'message': str(e),
                'data': None
            }
        except Exception as e:
            logger.error(f"Ошибка обновления стола {table_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def delete_table(self, table_id: int) -> Dict[str, Any]:
        """
        Удаляет стол
        
        Args:
            table_id: ID стола
            
        Returns:
            Dict: Результат операции
        """
        try:
            success = Table.delete(self.db, table_id)
            
            if success:
                return {
                    'success': True,
                    'message': 'Стол удален успешно',
                    'data': None
                }
            else:
                return {
                    'success': False,
                    'message': 'Стол не найден',
                    'data': None
                }
                
        except Exception as e:
            logger.error(f"Ошибка удаления стола {table_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def search_tables(self, query: str) -> Dict[str, Any]:
        """
        Поиск столов
        
        Args:
            query: Поисковый запрос
            
        Returns:
            Dict: Результат операции
        """
        try:
            tables = Table.search(self.db, query)
            tables_data = [table.to_dict() for table in tables]
            
            return {
                'success': True,
                'message': f'Найдено {len(tables_data)} столов',
                'data': tables_data
            }
                
        except Exception as e:
            logger.error(f"Ошибка поиска столов: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
    
    def get_available_capacities(self) -> Dict[str, Any]:
        """
        Получает список доступных вместимостей
        
        Returns:
            Dict: Результат операции
        """
        try:
            capacities = Table.get_available_capacities(self.db)
            
            return {
                'success': True,
                'message': 'Список вместимостей получен',
                'data': capacities
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения списка вместимостей: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
    
    def toggle_table_status(self, table_id: int) -> Dict[str, Any]:
        """
        Переключает статус активности стола
        
        Args:
            table_id: ID стола
            
        Returns:
            Dict: Результат операции
        """
        try:
            table = Table.get_by_id(self.db, table_id)
            
            if not table:
                return {
                    'success': False,
                    'message': 'Стол не найден',
                    'data': None
                }
            
            new_status = not table.is_active
            success = Table.update(self.db, table_id, {'is_active': new_status})
            
            if success:
                updated_table = Table.get_by_id(self.db, table_id)
                return {
                    'success': True,
                    'message': f'Статус стола изменен на {"активный" if new_status else "неактивный"}',
                    'data': updated_table.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Ошибка изменения статуса стола',
                    'data': None
                }
                
        except Exception as e:
            logger.error(f"Ошибка переключения статуса стола {table_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_table_statistics(self) -> Dict[str, Any]:
        """
        Получает статистику столов
        
        Returns:
            Dict: Статистика столов
        """
        try:
            total_tables = Table.count(self.db)
            active_tables = Table.count(self.db, active_only=True)
            inactive_tables = total_tables - active_tables
            
            capacities = Table.get_available_capacities(self.db)
            
            return {
                'success': True,
                'message': 'Статистика получена',
                'data': {
                    'total_tables': total_tables,
                    'active_tables': active_tables,
                    'inactive_tables': inactive_tables,
                    'available_capacities': capacities
                }
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения статистики столов: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
