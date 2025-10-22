"""
Конфигурация приложения из переменных окружения
"""

import os
from typing import List, Optional
from dotenv import load_dotenv
from pydantic import Field, validator
from pydantic_settings import BaseSettings

# Загружаем переменные окружения
load_dotenv()


class DatabaseConfig(BaseSettings):
    """Конфигурация базы данных"""
    
    host: str = Field(default="localhost", alias="DB_HOST")
    port: int = Field(default=5432, alias="DB_PORT")
    name: str = Field(default="booking", alias="DB_NAME")
    user: str = Field(default="postgres", alias="DB_USER")
    password: str = Field(default="", alias="DB_PASSWORD")
    
    @property
    def url(self) -> str:
        """Формирует строку подключения к базе данных из параметров"""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }


class SecurityConfig(BaseSettings):
    """Конфигурация безопасности"""
    
    secret_key: str = Field(default="your-secret-key-here", alias="SECRET_KEY")
    jwt_secret_key: str = Field(default="your-jwt-secret-key", alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    @validator('secret_key')
    def validate_secret_key(cls, v):
        """Валидация SECRET_KEY"""
        if len(v) < 32:
            raise ValueError('SECRET_KEY должен содержать минимум 32 символа')
        if v in ['your-secret-key-here', 'default-secret-key', '']:
            raise ValueError('SECRET_KEY не может быть значением по умолчанию')
        return v
    
    @validator('jwt_secret_key')
    def validate_jwt_secret_key(cls, v):
        """Валидация JWT_SECRET_KEY"""
        if len(v) < 32:
            raise ValueError('JWT_SECRET_KEY должен содержать минимум 32 символа')
        if v in ['your-jwt-secret-key', 'default-jwt-secret-key', '']:
            raise ValueError('JWT_SECRET_KEY не может быть значением по умолчанию')
        return v
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }


class ApplicationConfig(BaseSettings):
    """Конфигурация приложения"""
    
    debug: bool = Field(default=False, alias="DEBUG")
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    environment: str = Field(default="production", alias="ENVIRONMENT")
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }


class APIConfig(BaseSettings):
    """Конфигурация API"""
    
    v1_str: str = Field(default="/api/v1", alias="API_V1_STR")
    project_name: str = Field(default="Restaurant Booking System", alias="PROJECT_NAME")
    description: str = Field(default="API для системы бронирования столов в ресторане", alias="API_DESCRIPTION")
    version: str = Field(default="1.0.0", alias="API_VERSION")
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }


class CORSConfig(BaseSettings):
    """Конфигурация CORS"""
    
    origins: List[str] = Field(default=["http://localhost:3000"], alias="CORS_ORIGINS")
    allow_credentials: bool = Field(default=True, alias="CORS_ALLOW_CREDENTIALS")
    allow_methods: List[str] = Field(default=["*"], alias="CORS_ALLOW_METHODS")
    allow_headers: List[str] = Field(default=["*"], alias="CORS_ALLOW_HEADERS")
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }


class LoggingConfig(BaseSettings):
    """Конфигурация логирования"""
    
    level: str = Field(default="INFO", alias="LOG_LEVEL")
    format: str = Field(default="%(asctime)s - %(name)s - %(levelname)s - %(message)s", alias="LOG_FORMAT")
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }


class RestaurantConfig(BaseSettings):
    """Конфигурация ресторана"""
    
    open_time: str = Field(default="10:00", alias="RESTAURANT_OPEN_TIME")
    close_time: str = Field(default="23:00", alias="RESTAURANT_CLOSE_TIME")
    default_booking_duration_minutes: int = Field(default=120, alias="DEFAULT_BOOKING_DURATION_MINUTES")
    max_booking_duration_minutes: int = Field(default=480, alias="MAX_BOOKING_DURATION_MINUTES")
    min_booking_advance_hours: int = Field(default=1, alias="MIN_BOOKING_ADVANCE_HOURS")
    max_booking_advance_days: int = Field(default=30, alias="MAX_BOOKING_ADVANCE_DAYS")
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }


class Settings:
    """Главный класс конфигурации"""
    
    def __init__(self):
        self.database = DatabaseConfig()
        self.security = SecurityConfig()
        self.application = ApplicationConfig()
        self.api = APIConfig()
        self.cors = CORSConfig()
        self.logging = LoggingConfig()
        self.restaurant = RestaurantConfig()
        
        # Формируем DATABASE_URL если не задан
        if not self.database.url:
            self.database.url = f"postgresql://{self.database.user}:{self.database.password}@{self.database.host}:{self.database.port}/{self.database.name}"
    
    def get_database_url(self) -> str:
        """Получает URL базы данных"""
        return self.database.url
    
    def get_database_params(self) -> dict:
        """Получает параметры подключения к базе данных"""
        return {
            'host': self.database.host,
            'port': self.database.port,
            'database': self.database.name,
            'user': self.database.user,
            'password': self.database.password
        }
    
    def is_development(self) -> bool:
        """Проверяет, является ли окружение разработческим"""
        return self.application.environment.lower() in ['development', 'dev', 'debug']
    
    def is_production(self) -> bool:
        """Проверяет, является ли окружение продакшн"""
        return self.application.environment.lower() in ['production', 'prod']
    
    def get_cors_origins(self) -> List[str]:
        """Получает список разрешенных origins для CORS"""
        if isinstance(self.cors.origins, str):
            # Если это строка, пытаемся распарсить как JSON
            import json
            try:
                return json.loads(self.cors.origins)
            except:
                return [self.cors.origins]
        return self.cors.origins
    
    def get_cors_methods(self) -> List[str]:
        """Получает список разрешенных методов для CORS"""
        if isinstance(self.cors.allow_methods, str):
            return [self.cors.allow_methods]
        return self.cors.allow_methods
    
    def get_cors_headers(self) -> List[str]:
        """Получает список разрешенных заголовков для CORS"""
        if isinstance(self.cors.allow_headers, str):
            return [self.cors.allow_headers]
        return self.cors.allow_headers


# Создаем глобальный экземпляр настроек
settings = Settings()


def get_settings() -> Settings:
    """Получает экземпляр настроек"""
    return settings
