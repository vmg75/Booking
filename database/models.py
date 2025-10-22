"""
Создание таблиц базы данных для системы бронирования столов в ресторане
"""

from database.database_driver import PostgreSQLDriver
from models.user import User
from models.table import Table
from models.booking import Booking
import logging

logger = logging.getLogger(__name__)


class DatabaseModels:
    """
    Класс для создания и управления таблицами базы данных
    """
    
    @staticmethod
    def create_users_table(db: PostgreSQLDriver) -> bool:
        """
        Создает таблицу users
        
        Args:
            db: Экземпляр драйвера базы данных
            
        Returns:
            bool: True если таблица создана успешно
        """
        try:
            columns = {
                'id': 'SERIAL PRIMARY KEY',
                'name': 'VARCHAR(100) NOT NULL',
                'email': 'VARCHAR(255) UNIQUE',
                'phone': 'VARCHAR(20) UNIQUE NOT NULL',
                'created_at': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP'
            }
            
            success = db.create_table('users', columns)
            if success:
                logger.info("Таблица 'users' создана успешно")
            else:
                logger.error("Ошибка создания таблицы 'users'")
            
            return success
            
        except Exception as e:
            logger.error(f"Ошибка создания таблицы 'users': {e}")
            return False
    
    @staticmethod
    def create_tables_table(db: PostgreSQLDriver) -> bool:
        """
        Создает таблицу tables
        
        Args:
            db: Экземпляр драйвера базы данных
            
        Returns:
            bool: True если таблица создана успешно
        """
        try:
            columns = {
                'id': 'SERIAL PRIMARY KEY',
                'number': 'VARCHAR(50) UNIQUE NOT NULL',
                'capacity': 'INTEGER NOT NULL CHECK (capacity > 0 AND capacity <= 20)',
                'is_active': 'BOOLEAN DEFAULT true',
                'created_at': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP'
            }
            
            success = db.create_table('tables', columns)
            if success:
                logger.info("Таблица 'tables' создана успешно")
            else:
                logger.error("Ошибка создания таблицы 'tables'")
            
            return success
            
        except Exception as e:
            logger.error(f"Ошибка создания таблицы 'tables': {e}")
            return False
    
    @staticmethod
    def create_bookings_table(db: PostgreSQLDriver) -> bool:
        """
        Создает таблицу bookings
        
        Args:
            db: Экземпляр драйвера базы данных
            
        Returns:
            bool: True если таблица создана успешно
        """
        try:
            columns = {
                'id': 'SERIAL PRIMARY KEY',
                'user_id': 'INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE',
                'table_id': 'INTEGER NOT NULL REFERENCES tables(id) ON DELETE CASCADE',
                'booking_date': 'DATE NOT NULL',
                'start_time': 'TIME NOT NULL',
                'end_time': 'TIME NOT NULL',
                'status': 'VARCHAR(20) DEFAULT \'pending\' CHECK (status IN (\'pending\', \'confirmed\', \'cancelled\', \'completed\', \'no_show\'))',
                'notes': 'TEXT',
                'created_at': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP',
                'updated_at': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP'
            }
            
            success = db.create_table('bookings', columns)
            if success:
                logger.info("Таблица 'bookings' создана успешно")
                
                # Создаем индексы для оптимизации запросов
                DatabaseModels._create_bookings_indexes(db)
            else:
                logger.error("Ошибка создания таблицы 'bookings'")
            
            return success
            
        except Exception as e:
            logger.error(f"Ошибка создания таблицы 'bookings': {e}")
            return False
    
    @staticmethod
    def _create_bookings_indexes(db: PostgreSQLDriver) -> None:
        """
        Создает индексы для таблицы bookings
        
        Args:
            db: Экземпляр драйвера базы данных
        """
        try:
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_bookings_user_id ON bookings(user_id)",
                "CREATE INDEX IF NOT EXISTS idx_bookings_table_id ON bookings(table_id)",
                "CREATE INDEX IF NOT EXISTS idx_bookings_date ON bookings(booking_date)",
                "CREATE INDEX IF NOT EXISTS idx_bookings_status ON bookings(status)",
                "CREATE INDEX IF NOT EXISTS idx_bookings_date_time ON bookings(booking_date, start_time, end_time)",
                "CREATE INDEX IF NOT EXISTS idx_bookings_table_date ON bookings(table_id, booking_date)"
            ]
            
            for index_query in indexes:
                db.execute_query(index_query, fetch=False)
            
            logger.info("Индексы для таблицы 'bookings' созданы успешно")
            
        except Exception as e:
            logger.error(f"Ошибка создания индексов для таблицы 'bookings': {e}")
    
    @staticmethod
    def create_all_tables(db: PostgreSQLDriver) -> bool:
        """
        Создает все таблицы базы данных
        
        Args:
            db: Экземпляр драйвера базы данных
            
        Returns:
            bool: True если все таблицы созданы успешно
        """
        try:
            logger.info("Начинаем создание всех таблиц базы данных...")
            
            # Создаем таблицы в правильном порядке (с учетом внешних ключей)
            tables_created = []
            
            # 1. Создаем таблицу users (независимая)
            if DatabaseModels.create_users_table(db):
                tables_created.append('users')
            else:
                logger.error("Не удалось создать таблицу 'users'")
                return False
            
            # 2. Создаем таблицу tables (независимая)
            if DatabaseModels.create_tables_table(db):
                tables_created.append('tables')
            else:
                logger.error("Не удалось создать таблицу 'tables'")
                return False
            
            # 3. Создаем таблицу bookings (зависит от users и tables)
            if DatabaseModels.create_bookings_table(db):
                tables_created.append('bookings')
            else:
                logger.error("Не удалось создать таблицу 'bookings'")
                return False
            
            logger.info(f"Все таблицы созданы успешно: {', '.join(tables_created)}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка создания таблиц: {e}")
            return False
    
    @staticmethod
    def drop_all_tables(db: PostgreSQLDriver) -> bool:
        """
        Удаляет все таблицы базы данных
        
        Args:
            db: Экземпляр драйвера базы данных
            
        Returns:
            bool: True если все таблицы удалены успешно
        """
        try:
            logger.info("Начинаем удаление всех таблиц базы данных...")
            
            # Удаляем таблицы в обратном порядке (с учетом внешних ключей)
            tables_to_drop = ['bookings', 'tables', 'users']
            dropped_tables = []
            
            for table_name in tables_to_drop:
                if db.table_exists(table_name):
                    query = f"DROP TABLE IF EXISTS {table_name} CASCADE"
                    db.execute_query(query, fetch=False)
                    dropped_tables.append(table_name)
                    logger.info(f"Таблица '{table_name}' удалена")
            
            logger.info(f"Удалены таблицы: {', '.join(dropped_tables)}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка удаления таблиц: {e}")
            return False
    
    @staticmethod
    def recreate_all_tables(db: PostgreSQLDriver) -> bool:
        """
        Пересоздает все таблицы базы данных (удаляет и создает заново)
        
        Args:
            db: Экземпляр драйвера базы данных
            
        Returns:
            bool: True если все таблицы пересозданы успешно
        """
        try:
            logger.info("Начинаем пересоздание всех таблиц базы данных...")
            
            # Удаляем все таблицы
            if not DatabaseModels.drop_all_tables(db):
                logger.error("Не удалось удалить существующие таблицы")
                return False
            
            # Создаем все таблицы заново
            if not DatabaseModels.create_all_tables(db):
                logger.error("Не удалось создать таблицы заново")
                return False
            
            logger.info("Все таблицы пересозданы успешно")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка пересоздания таблиц: {e}")
            return False
    
    @staticmethod
    def check_tables_exist(db: PostgreSQLDriver) -> dict:
        """
        Проверяет существование всех таблиц
        
        Args:
            db: Экземпляр драйвера базы данных
            
        Returns:
            dict: Словарь с информацией о существовании таблиц
        """
        try:
            tables = ['users', 'tables', 'bookings']
            result = {}
            
            for table_name in tables:
                exists = db.table_exists(table_name)
                result[table_name] = exists
                logger.info(f"Таблица '{table_name}': {'существует' if exists else 'не существует'}")
            
            return result
            
        except Exception as e:
            logger.error(f"Ошибка проверки существования таблиц: {e}")
            return {}
    
    @staticmethod
    def get_tables_info(db: PostgreSQLDriver) -> dict:
        """
        Получает информацию о структуре всех таблиц
        
        Args:
            db: Экземпляр драйвера базы данных
            
        Returns:
            dict: Словарь с информацией о структуре таблиц
        """
        try:
            tables = ['users', 'tables', 'bookings']
            result = {}
            
            for table_name in tables:
                if db.table_exists(table_name):
                    info = db.get_table_info(table_name)
                    result[table_name] = info
                    logger.info(f"Получена информация о таблице '{table_name}': {len(info)} колонок")
                else:
                    result[table_name] = []
                    logger.warning(f"Таблица '{table_name}' не существует")
            
            return result
            
        except Exception as e:
            logger.error(f"Ошибка получения информации о таблицах: {e}")
            return {}
    
    @staticmethod
    def initialize_database(db: PostgreSQLDriver, force_recreate: bool = False) -> bool:
        """
        Инициализирует базу данных (создает таблицы если их нет)
        
        Args:
            db: Экземпляр драйвера базы данных
            force_recreate: Принудительно пересоздать все таблицы
            
        Returns:
            bool: True если инициализация прошла успешно
        """
        try:
            logger.info("Начинаем инициализацию базы данных...")
            
            # Проверяем существование таблиц
            tables_status = DatabaseModels.check_tables_exist(db)
            
            if force_recreate:
                logger.info("Принудительное пересоздание всех таблиц")
                return DatabaseModels.recreate_all_tables(db)
            
            # Проверяем, какие таблицы нужно создать
            missing_tables = [table for table, exists in tables_status.items() if not exists]
            
            if not missing_tables:
                logger.info("Все таблицы уже существуют")
                return True
            
            logger.info(f"Нужно создать таблицы: {', '.join(missing_tables)}")
            
            # Создаем недостающие таблицы
            if DatabaseModels.create_all_tables(db):
                logger.info("База данных инициализирована успешно")
                return True
            else:
                logger.error("Ошибка инициализации базы данных")
                return False
            
        except Exception as e:
            logger.error(f"Ошибка инициализации базы данных: {e}")
            return False
