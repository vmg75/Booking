"""
Сервис для работы с пользователями
"""

from typing import List, Optional, Dict, Any
from models.user import User
from database.database_driver import PostgreSQLDriver
import logging

logger = logging.getLogger(__name__)


class UserService:
    """Сервис для работы с пользователями"""
    
    def __init__(self, db: PostgreSQLDriver):
        self.db = db
    
    def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Создает нового пользователя
        
        Args:
            user_data: Данные пользователя
            
        Returns:
            Dict: Результат операции
        """
        try:
            user = User(
                name=user_data.get('name', ''),
                email=user_data.get('email', ''),
                phone=user_data.get('phone', '')
            )
            
            user_id = User.create(self.db, user)
            
            if user_id:
                created_user = User.get_by_id(self.db, user_id)
                return {
                    'success': True,
                    'message': 'Пользователь создан успешно',
                    'data': created_user.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Ошибка создания пользователя',
                    'data': None
                }
                
        except ValueError as e:
            logger.warning(f"Ошибка валидации пользователя: {e}")
            return {
                'success': False,
                'message': str(e),
                'data': None
            }
        except Exception as e:
            logger.error(f"Ошибка создания пользователя: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_user(self, user_id: int) -> Dict[str, Any]:
        """
        Получает пользователя по ID
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Dict: Результат операции
        """
        try:
            user = User.get_by_id(self.db, user_id)
            
            if user:
                return {
                    'success': True,
                    'message': 'Пользователь найден',
                    'data': user.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Пользователь не найден',
                    'data': None
                }
                
        except Exception as e:
            logger.error(f"Ошибка получения пользователя {user_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_user_by_email(self, email: str) -> Dict[str, Any]:
        """
        Получает пользователя по email
        
        Args:
            email: Email пользователя
            
        Returns:
            Dict: Результат операции
        """
        try:
            user = User.get_by_email(self.db, email)
            
            if user:
                return {
                    'success': True,
                    'message': 'Пользователь найден',
                    'data': user.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Пользователь не найден',
                    'data': None
                }
                
        except Exception as e:
            logger.error(f"Ошибка получения пользователя по email {email}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_user_by_phone(self, phone: str) -> Dict[str, Any]:
        """
        Получает пользователя по телефону
        
        Args:
            phone: Номер телефона
            
        Returns:
            Dict: Результат операции
        """
        try:
            # Поскольку в модели нет get_by_phone, используем поиск
            users = User.search(self.db, phone)
            
            # Ищем точное совпадение по телефону
            for user in users:
                if user.phone == phone:
                    return {
                        'success': True,
                        'message': 'Пользователь найден',
                        'data': user.to_dict()
                    }
            
            return {
                'success': False,
                'message': 'Пользователь не найден',
                'data': None
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения пользователя по телефону {phone}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def get_all_users(self, limit: Optional[int] = None, offset: Optional[int] = None) -> Dict[str, Any]:
        """
        Получает всех пользователей
        
        Args:
            limit: Лимит записей
            offset: Смещение
            
        Returns:
            Dict: Результат операции
        """
        try:
            users = User.get_all(self.db, limit=limit, offset=offset)
            users_data = [user.to_dict() for user in users]
            
            return {
                'success': True,
                'message': f'Найдено {len(users_data)} пользователей',
                'data': users_data
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения всех пользователей: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
    
    def update_user(self, user_id: int, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Обновляет данные пользователя
        
        Args:
            user_id: ID пользователя
            user_data: Данные для обновления
            
        Returns:
            Dict: Результат операции
        """
        try:
            success = User.update(self.db, user_id, user_data)
            
            if success:
                updated_user = User.get_by_id(self.db, user_id)
                return {
                    'success': True,
                    'message': 'Пользователь обновлен успешно',
                    'data': updated_user.to_dict()
                }
            else:
                return {
                    'success': False,
                    'message': 'Пользователь не найден или не обновлен',
                    'data': None
                }
                
        except ValueError as e:
            logger.warning(f"Ошибка валидации при обновлении пользователя {user_id}: {e}")
            return {
                'success': False,
                'message': str(e),
                'data': None
            }
        except Exception as e:
            logger.error(f"Ошибка обновления пользователя {user_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def delete_user(self, user_id: int) -> Dict[str, Any]:
        """
        Удаляет пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Dict: Результат операции
        """
        try:
            success = User.delete(self.db, user_id)
            
            if success:
                return {
                    'success': True,
                    'message': 'Пользователь удален успешно',
                    'data': None
                }
            else:
                return {
                    'success': False,
                    'message': 'Пользователь не найден',
                    'data': None
                }
                
        except Exception as e:
            logger.error(f"Ошибка удаления пользователя {user_id}: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
    
    def search_users(self, query: str) -> Dict[str, Any]:
        """
        Поиск пользователей
        
        Args:
            query: Поисковый запрос
            
        Returns:
            Dict: Результат операции
        """
        try:
            users = User.search(self.db, query)
            users_data = [user.to_dict() for user in users]
            
            return {
                'success': True,
                'message': f'Найдено {len(users_data)} пользователей',
                'data': users_data
            }
                
        except Exception as e:
            logger.error(f"Ошибка поиска пользователей: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': []
            }
    
    def get_user_statistics(self) -> Dict[str, Any]:
        """
        Получает статистику пользователей
        
        Returns:
            Dict: Статистика пользователей
        """
        try:
            total_users = User.count(self.db)
            
            return {
                'success': True,
                'message': 'Статистика получена',
                'data': {
                    'total_users': total_users
                }
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения статистики пользователей: {e}")
            return {
                'success': False,
                'message': 'Внутренняя ошибка сервера',
                'data': None
            }
