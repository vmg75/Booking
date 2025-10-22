"""
API маршруты для работы с пользователями
"""

from fastapi import APIRouter, HTTPException, Query, Path
from typing import Optional, Dict, Any
from services.user_service import UserService
from database.database_driver import PostgreSQLDriver
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["users"])


def get_user_service() -> UserService:
    """Получает экземпляр сервиса пользователей"""
    db = PostgreSQLDriver()
    db.connect()
    return UserService(db)


@router.post("/", response_model=Dict[str, Any])
async def create_user(user_data: Dict[str, Any]):
    """
    Создает нового пользователя
    
    Body:
        - name: str - Имя пользователя
        - email: str - Email пользователя (опционально)
        - phone: str - Номер телефона
    """
    try:
        service = get_user_service()
        result = service.create_user(user_data)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=400, detail=result['message'])
            
    except Exception as e:
        logger.error(f"Ошибка создания пользователя: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/{user_id}", response_model=Dict[str, Any])
async def get_user(user_id: int = Path(..., description="ID пользователя")):
    """
    Получает пользователя по ID
    """
    try:
        service = get_user_service()
        result = service.get_user(user_id)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка получения пользователя {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/email/{email}", response_model=Dict[str, Any])
async def get_user_by_email(email: str = Path(..., description="Email пользователя")):
    """
    Получает пользователя по email
    """
    try:
        service = get_user_service()
        result = service.get_user_by_email(email)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка получения пользователя по email {email}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/phone/{phone}", response_model=Dict[str, Any])
async def get_user_by_phone(phone: str = Path(..., description="Номер телефона")):
    """
    Получает пользователя по номеру телефона
    """
    try:
        service = get_user_service()
        result = service.get_user_by_phone(phone)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка получения пользователя по телефону {phone}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/", response_model=Dict[str, Any])
async def get_all_users(
    limit: Optional[int] = Query(None, description="Лимит записей"),
    offset: Optional[int] = Query(None, description="Смещение")
):
    """
    Получает всех пользователей с пагинацией
    """
    try:
        service = get_user_service()
        result = service.get_all_users(limit=limit, offset=offset)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения всех пользователей: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.put("/{user_id}", response_model=Dict[str, Any])
async def update_user(
    user_id: int = Path(..., description="ID пользователя"),
    user_data: Dict[str, Any] = None
):
    """
    Обновляет данные пользователя
    
    Body:
        - name: str - Имя пользователя (опционально)
        - email: str - Email пользователя (опционально)
        - phone: str - Номер телефона (опционально)
    """
    try:
        service = get_user_service()
        result = service.update_user(user_id, user_data)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=400, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка обновления пользователя {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.delete("/{user_id}", response_model=Dict[str, Any])
async def delete_user(user_id: int = Path(..., description="ID пользователя")):
    """
    Удаляет пользователя
    """
    try:
        service = get_user_service()
        result = service.delete_user(user_id)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка удаления пользователя {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/search/{query}", response_model=Dict[str, Any])
async def search_users(query: str = Path(..., description="Поисковый запрос")):
    """
    Поиск пользователей по имени или email
    """
    try:
        service = get_user_service()
        result = service.search_users(query)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка поиска пользователей: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/stats/overview", response_model=Dict[str, Any])
async def get_user_statistics():
    """
    Получает статистику пользователей
    """
    try:
        service = get_user_service()
        result = service.get_user_statistics()
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения статистики пользователей: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")
