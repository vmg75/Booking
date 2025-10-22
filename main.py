"""
Главный файл FastAPI приложения для системы бронирования столов в ресторане
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from config import get_settings

# Получаем настройки
settings = get_settings()

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, settings.logging.level.upper()),
    format=settings.logging.format
)
logger = logging.getLogger(__name__)

# Импортируем маршруты
from api.routes import users, tables, bookings
from database.database_driver import PostgreSQLDriver
from database.models import DatabaseModels


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Управление жизненным циклом приложения
    """
    # Startup
    logger.info("Запуск приложения...")
    
    try:
        # Инициализируем базу данных
        db = PostgreSQLDriver()
        if db.connect():
            logger.info("Соединение с базой данных установлено")
            
            # Инициализируем таблицы
            if DatabaseModels.initialize_database(db):
                logger.info("База данных инициализирована успешно")
            else:
                logger.error("Ошибка инициализации базы данных")
            
            db.close()
        else:
            logger.error("Не удалось подключиться к базе данных")
            
    except Exception as e:
        logger.error(f"Ошибка при запуске приложения: {e}")
    
    yield
    
    # Shutdown
    logger.info("Завершение работы приложения...")


# Создаем экземпляр FastAPI
app = FastAPI(
    title=settings.api.project_name,
    description=settings.api.description,
    version=settings.api.version,
    lifespan=lifespan
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=settings.cors.allow_credentials,
    allow_methods=settings.get_cors_methods(),
    allow_headers=settings.get_cors_headers(),
)


# Обработчик ошибок
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Глобальный обработчик ошибок
    """
    logger.error(f"Глобальная ошибка: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Внутренняя ошибка сервера",
            "data": None
        }
    )


# Корневой маршрут
@app.get("/", response_model=dict)
async def root():
    """
    Корневой маршрут с информацией о API
    """
    return {
        "success": True,
        "message": f"{settings.api.project_name} API",
        "data": {
            "title": settings.api.project_name,
            "version": settings.api.version,
            "description": settings.api.description,
            "environment": settings.application.environment,
            "endpoints": {
                "users": f"{settings.api.v1_str}/users",
                "tables": f"{settings.api.v1_str}/tables",
                "bookings": f"{settings.api.v1_str}/bookings",
                "docs": "/docs",
                "redoc": "/redoc"
            }
        }
    }


# Маршрут для проверки здоровья приложения
@app.get("/health", response_model=dict)
async def health_check():
    """
    Проверка здоровья приложения
    """
    try:
        # Проверяем соединение с базой данных
        db = PostgreSQLDriver()
        is_db_connected = db.connect()
        
        if is_db_connected:
            db.close()
            return {
                "success": True,
                "message": "Приложение работает нормально",
                "data": {
                    "status": "healthy",
                    "database": "connected"
                }
            }
        else:
            return {
                "success": False,
                "message": "Проблемы с подключением к базе данных",
                "data": {
                    "status": "unhealthy",
                    "database": "disconnected"
                }
            }
            
    except Exception as e:
        logger.error(f"Ошибка проверки здоровья: {e}")
        return {
            "success": False,
            "message": "Ошибка проверки здоровья",
            "data": {
                "status": "unhealthy",
                "error": str(e)
            }
        }


# Маршрут для получения информации о базе данных
@app.get("/database/info", response_model=dict)
async def database_info():
    """
    Получает информацию о базе данных
    """
    try:
        db = PostgreSQLDriver()
        if db.connect():
            tables_info = DatabaseModels.get_tables_info(db)
            tables_status = DatabaseModels.check_tables_exist(db)
            
            db.close()
            
            return {
                "success": True,
                "message": "Информация о базе данных получена",
                "data": {
                    "tables_status": tables_status,
                    "tables_info": tables_info
                }
            }
        else:
            return {
                "success": False,
                "message": "Не удалось подключиться к базе данных",
                "data": None
            }
            
    except Exception as e:
        logger.error(f"Ошибка получения информации о базе данных: {e}")
        return {
            "success": False,
            "message": "Внутренняя ошибка сервера",
            "data": None
        }


# Маршрут для пересоздания таблиц (только для разработки)
@app.post("/database/recreate", response_model=dict)
async def recreate_database():
    """
    Пересоздает все таблицы базы данных
    """
    try:
        db = PostgreSQLDriver()
        if db.connect():
            success = DatabaseModels.recreate_all_tables(db)
            db.close()
            
            if success:
                return {
                    "success": True,
                    "message": "Таблицы пересозданы успешно",
                    "data": None
                }
            else:
                return {
                    "success": False,
                    "message": "Ошибка пересоздания таблиц",
                    "data": None
                }
        else:
            return {
                "success": False,
                "message": "Не удалось подключиться к базе данных",
                "data": None
            }
            
    except Exception as e:
        logger.error(f"Ошибка пересоздания таблиц: {e}")
        return {
            "success": False,
            "message": "Внутренняя ошибка сервера",
            "data": None
        }


# Подключаем маршруты
app.include_router(users.router, prefix=settings.api.v1_str)
app.include_router(tables.router, prefix=settings.api.v1_str)
app.include_router(bookings.router, prefix=settings.api.v1_str)


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Запуск сервера на {settings.application.host}:{settings.application.port}")
    logger.info(f"Окружение: {settings.application.environment}")
    logger.info(f"Debug режим: {settings.application.debug}")
    
    uvicorn.run(
        "main:app",
        host=settings.application.host,
        port=settings.application.port,
        reload=settings.application.debug,
        log_level=settings.logging.level.lower()
    )