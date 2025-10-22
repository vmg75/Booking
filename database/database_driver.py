"""
PostgreSQL Database Driver Module

Этот модуль предоставляет класс PostgreSQLDriver для работы с базой данных PostgreSQL.
Включает в себя все основные CRUD операции и управление соединениями.

Использование:
    from database_driver import PostgreSQLDriver
    
    db = PostgreSQLDriver()
    db.connect()
    
    # CRUD операции
    db.create_table('users', {'id': 'SERIAL PRIMARY KEY', 'name': 'VARCHAR(100)'})
    db.insert('users', {'name': 'John Doe'})
    result = db.select('users', where={'name': 'John Doe'})
    db.update('users', {'name': 'Jane Doe'}, where={'id': 1})
    db.delete('users', where={'id': 1})
    
    db.close()
"""

import psycopg2
import os
import logging
from typing import Dict, List, Any, Optional, Union
from contextlib import contextmanager
from psycopg2.extras import RealDictCursor, execute_values
from psycopg2 import sql
from config import get_settings

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PostgreSQLDriver:
    """
    Драйвер для работы с базой данных PostgreSQL
    
    Предоставляет методы для выполнения CRUD операций и управления соединениями.
    """
    
    def __init__(self, 
                 host: Optional[str] = None,
                 port: Optional[int] = None,
                 database: Optional[str] = None,
                 user: Optional[str] = None,
                 password: Optional[str] = None):
        """
        Инициализация драйвера
        
        Args:
            host: Хост базы данных (по умолчанию из конфигурации)
            port: Порт базы данных (по умолчанию из конфигурации)
            database: Имя базы данных (по умолчанию из конфигурации)
            user: Имя пользователя (по умолчанию из конфигурации)
            password: Пароль (по умолчанию из конфигурации)
        """
        settings = get_settings()
        
        self.host = host or settings.database.host
        self.port = port or settings.database.port
        self.database = database or settings.database.name
        self.user = user or settings.database.user
        self.password = password or settings.database.password
        
        self.connection = None
        self.connected = False
        
        logger.info(f"PostgreSQLDriver инициализирован для {self.host}:{self.port}/{self.database}")
    
    def connect(self) -> bool:
        """
        Устанавливает соединение с базой данных
        
        Returns:
            bool: True если соединение установлено успешно, False в противном случае
        """
        try:
            self.connection = psycopg2.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password
            )
            self.connected = True
            logger.info("Соединение с PostgreSQL установлено успешно")
            return True
            
        except psycopg2.Error as e:
            logger.error(f"Ошибка подключения к PostgreSQL: {e}")
            self.connected = False
            return False
    
    def close(self) -> None:
        """Закрывает соединение с базой данных"""
        if self.connection:
            self.connection.close()
            self.connected = False
            logger.info("Соединение с PostgreSQL закрыто")
    
    def __enter__(self):
        """Поддержка контекстного менеджера (with statement)"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Поддержка контекстного менеджера (with statement)"""
        self.close()
    
    @contextmanager
    def get_cursor(self, cursor_factory=None):
        """
        Контекстный менеджер для работы с курсором
        
        Args:
            cursor_factory: Фабрика курсора (например, RealDictCursor)
        
        Yields:
            psycopg2.cursor: Курсор для выполнения запросов
        """
        if not self.connected:
            raise RuntimeError("Соединение с базой данных не установлено")
        
        cursor = self.connection.cursor(cursor_factory=cursor_factory)
        try:
            yield cursor
        finally:
            cursor.close()
    
    def execute_query(self, query: str, params: Optional[tuple] = None, fetch: bool = True) -> Optional[List[Dict]]:
        """
        Выполняет SQL запрос
        
        Args:
            query: SQL запрос
            params: Параметры для запроса
            fetch: Нужно ли получать результат
        
        Returns:
            List[Dict] или None: Результат запроса
        """
        try:
            with self.get_cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                
                if fetch and cursor.description:
                    result = cursor.fetchall()
                    self.connection.commit()
                    return [dict(row) for row in result]
                else:
                    self.connection.commit()
                    return None
                    
        except psycopg2.Error as e:
            logger.error(f"Ошибка выполнения запроса: {e}")
            self.connection.rollback()
            raise
    
    # ==================== CREATE OPERATIONS ====================
    
    def create_table(self, table_name: str, columns: Dict[str, str], if_not_exists: bool = True) -> bool:
        """
        Создает таблицу
        
        Args:
            table_name: Имя таблицы
            columns: Словарь с колонками и их типами
            if_not_exists: Создавать только если не существует
        
        Returns:
            bool: True если таблица создана успешно
        """
        try:
            if_not_exists_clause = "IF NOT EXISTS" if if_not_exists else ""
            columns_def = ", ".join([f"{col} {type_def}" for col, type_def in columns.items()])
            
            query = f"CREATE TABLE {if_not_exists_clause} {table_name} ({columns_def})"
            
            self.execute_query(query, fetch=False)
            logger.info(f"Таблица '{table_name}' создана успешно")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка создания таблицы '{table_name}': {e}")
            return False
    
    def insert(self, table_name: str, data: Dict[str, Any]) -> Optional[int]:
        """
        Вставляет запись в таблицу
        
        Args:
            table_name: Имя таблицы
            data: Данные для вставки
        
        Returns:
            int или None: ID вставленной записи (если есть SERIAL PRIMARY KEY)
        """
        try:
            columns = list(data.keys())
            values = list(data.values())
            placeholders = ", ".join(["%s"] * len(values))
            
            query = f"""
                INSERT INTO {table_name} ({', '.join(columns)}) 
                VALUES ({placeholders}) 
                RETURNING id
            """
            
            result = self.execute_query(query, tuple(values))
            
            if result and len(result) > 0:
                inserted_id = result[0].get('id')
                logger.info(f"Запись вставлена в '{table_name}' с ID: {inserted_id}")
                return inserted_id
            else:
                logger.info(f"Запись вставлена в '{table_name}'")
                return None
                
        except Exception as e:
            logger.error(f"Ошибка вставки в таблицу '{table_name}': {e}")
            return None
    
    def insert_many(self, table_name: str, data_list: List[Dict[str, Any]]) -> int:
        """
        Вставляет множество записей в таблицу
        
        Args:
            table_name: Имя таблицы
            data_list: Список данных для вставки
        
        Returns:
            int: Количество вставленных записей
        """
        try:
            if not data_list:
                return 0
            
            columns = list(data_list[0].keys())
            values = [tuple(row[col] for col in columns) for row in data_list]
            
            query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES %s"
            
            with self.get_cursor() as cursor:
                execute_values(cursor, query, values)
                self.connection.commit()
                
            logger.info(f"Вставлено {len(data_list)} записей в '{table_name}'")
            return len(data_list)
            
        except Exception as e:
            logger.error(f"Ошибка массовой вставки в таблицу '{table_name}': {e}")
            return 0
    
    # ==================== READ OPERATIONS ====================
    
    def select(self, table_name: str, 
               columns: Optional[List[str]] = None,
               where: Optional[Dict[str, Any]] = None,
               order_by: Optional[str] = None,
               limit: Optional[int] = None,
               offset: Optional[int] = None) -> List[Dict]:
        """
        Выбирает записи из таблицы
        
        Args:
            table_name: Имя таблицы
            columns: Список колонок для выборки (по умолчанию все)
            where: Условия WHERE
            order_by: Сортировка
            limit: Лимит записей
            offset: Смещение
        
        Returns:
            List[Dict]: Список записей
        """
        try:
            # Формируем SELECT часть
            if columns:
                select_part = ", ".join(columns)
            else:
                select_part = "*"
            
            query = f"SELECT {select_part} FROM {table_name}"
            params = []
            
            # Добавляем WHERE условия
            if where:
                where_conditions = []
                for col, value in where.items():
                    where_conditions.append(f"{col} = %s")
                    params.append(value)
                query += f" WHERE {' AND '.join(where_conditions)}"
            
            # Добавляем ORDER BY
            if order_by:
                query += f" ORDER BY {order_by}"
            
            # Добавляем LIMIT и OFFSET
            if limit:
                query += f" LIMIT {limit}"
            if offset:
                query += f" OFFSET {offset}"
            
            result = self.execute_query(query, tuple(params) if params else None)
            logger.info(f"Выбрано {len(result)} записей из '{table_name}'")
            return result or []
            
        except Exception as e:
            logger.error(f"Ошибка выборки из таблицы '{table_name}': {e}")
            return []
    
    def select_one(self, table_name: str, 
                   columns: Optional[List[str]] = None,
                   where: Optional[Dict[str, Any]] = None) -> Optional[Dict]:
        """
        Выбирает одну запись из таблицы
        
        Args:
            table_name: Имя таблицы
            columns: Список колонок для выборки
            where: Условия WHERE
        
        Returns:
            Dict или None: Запись или None если не найдена
        """
        result = self.select(table_name, columns, where, limit=1)
        return result[0] if result else None
    
    def count(self, table_name: str, where: Optional[Dict[str, Any]] = None) -> int:
        """
        Подсчитывает количество записей в таблице
        
        Args:
            table_name: Имя таблицы
            where: Условия WHERE
        
        Returns:
            int: Количество записей
        """
        try:
            query = f"SELECT COUNT(*) as count FROM {table_name}"
            params = []
            
            if where:
                where_conditions = []
                for col, value in where.items():
                    where_conditions.append(f"{col} = %s")
                    params.append(value)
                query += f" WHERE {' AND '.join(where_conditions)}"
            
            result = self.execute_query(query, tuple(params) if params else None)
            return result[0]['count'] if result else 0
            
        except Exception as e:
            logger.error(f"Ошибка подсчета записей в таблице '{table_name}': {e}")
            return 0
    
    # ==================== UPDATE OPERATIONS ====================
    
    def update(self, table_name: str, 
               data: Dict[str, Any], 
               where: Optional[Dict[str, Any]] = None) -> int:
        """
        Обновляет записи в таблице
        
        Args:
            table_name: Имя таблицы
            data: Данные для обновления
            where: Условия WHERE
        
        Returns:
            int: Количество обновленных записей
        """
        try:
            set_clauses = []
            params = []
            
            for col, value in data.items():
                set_clauses.append(f"{col} = %s")
                params.append(value)
            
            query = f"UPDATE {table_name} SET {', '.join(set_clauses)}"
            
            if where:
                where_conditions = []
                for col, value in where.items():
                    where_conditions.append(f"{col} = %s")
                    params.append(value)
                query += f" WHERE {' AND '.join(where_conditions)}"
            
            query += " RETURNING id"
            
            result = self.execute_query(query, tuple(params))
            updated_count = len(result) if result else 0
            
            logger.info(f"Обновлено {updated_count} записей в '{table_name}'")
            return updated_count
            
        except Exception as e:
            logger.error(f"Ошибка обновления таблицы '{table_name}': {e}")
            return 0
    
    # ==================== DELETE OPERATIONS ====================
    
    def delete(self, table_name: str, where: Optional[Dict[str, Any]] = None) -> int:
        """
        Удаляет записи из таблицы
        
        Args:
            table_name: Имя таблицы
            where: Условия WHERE
        
        Returns:
            int: Количество удаленных записей
        """
        try:
            query = f"DELETE FROM {table_name}"
            params = []
            
            if where:
                where_conditions = []
                for col, value in where.items():
                    where_conditions.append(f"{col} = %s")
                    params.append(value)
                query += f" WHERE {' AND '.join(where_conditions)}"
            
            query += " RETURNING id"
            
            result = self.execute_query(query, tuple(params) if params else None)
            deleted_count = len(result) if result else 0
            
            logger.info(f"Удалено {deleted_count} записей из '{table_name}'")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Ошибка удаления из таблицы '{table_name}': {e}")
            return 0
    
    def truncate(self, table_name: str, cascade: bool = False) -> bool:
        """
        Очищает таблицу (удаляет все записи)
        
        Args:
            table_name: Имя таблицы
            cascade: Каскадное удаление
        
        Returns:
            bool: True если операция выполнена успешно
        """
        try:
            cascade_clause = " CASCADE" if cascade else ""
            query = f"TRUNCATE TABLE {table_name}{cascade_clause}"
            
            self.execute_query(query, fetch=False)
            logger.info(f"Таблица '{table_name}' очищена")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка очистки таблицы '{table_name}': {e}")
            return False
    
    # ==================== UTILITY METHODS ====================
    
    def table_exists(self, table_name: str) -> bool:
        """
        Проверяет существование таблицы
        
        Args:
            table_name: Имя таблицы
        
        Returns:
            bool: True если таблица существует
        """
        try:
            query = """
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = %s
                )
            """
            result = self.execute_query(query, (table_name,))
            return result[0]['exists'] if result else False
            
        except Exception as e:
            logger.error(f"Ошибка проверки существования таблицы '{table_name}': {e}")
            return False
    
    def get_table_info(self, table_name: str) -> List[Dict]:
        """
        Получает информацию о структуре таблицы
        
        Args:
            table_name: Имя таблицы
        
        Returns:
            List[Dict]: Информация о колонках таблицы
        """
        try:
            query = """
                SELECT column_name, data_type, is_nullable, column_default
                FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = %s
                ORDER BY ordinal_position
            """
            result = self.execute_query(query, (table_name,))
            return result or []
            
        except Exception as e:
            logger.error(f"Ошибка получения информации о таблице '{table_name}': {e}")
            return []
    
    def get_all_tables(self) -> List[str]:
        """
        Получает список всех таблиц в базе данных
        
        Returns:
            List[str]: Список имен таблиц
        """
        try:
            query = """
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
                ORDER BY table_name
            """
            result = self.execute_query(query)
            return [row['table_name'] for row in result] if result else []
            
        except Exception as e:
            logger.error(f"Ошибка получения списка таблиц: {e}")
            return []
    
    def execute_raw_sql(self, query: str, params: Optional[tuple] = None) -> Optional[List[Dict]]:
        """
        Выполняет произвольный SQL запрос
        
        Args:
            query: SQL запрос
            params: Параметры запроса
        
        Returns:
            List[Dict] или None: Результат запроса
        """
        try:
            result = self.execute_query(query, params)
            logger.info("Произвольный SQL запрос выполнен успешно")
            return result
            
        except Exception as e:
            logger.error(f"Ошибка выполнения произвольного SQL запроса: {e}")
            return None
