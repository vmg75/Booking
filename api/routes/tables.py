"""
API маршруты для работы со столами
"""

from fastapi import APIRouter, HTTPException, Query, Path
from typing import Optional, Dict, Any
from services.table_service import TableService
from database.database_driver import PostgreSQLDriver
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/tables", tags=["tables"])


def get_table_service() -> TableService:
    """Получает экземпляр сервиса столов"""
    db = PostgreSQLDriver()
    db.connect()
    return TableService(db)


@router.post("/", response_model=Dict[str, Any])
async def create_table(table_data: Dict[str, Any]):
    """
    Создает новый стол
    
    Body:
        - number: str - Номер стола
        - capacity: int - Вместимость стола
        - is_active: bool - Активен ли стол (по умолчанию true)
    """
    try:
        service = get_table_service()
        result = service.create_table(table_data)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=400, detail=result['message'])
            
    except Exception as e:
        logger.error(f"Ошибка создания стола: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/{table_id}", response_model=Dict[str, Any])
async def get_table(table_id: int = Path(..., description="ID стола")):
    """
    Получает стол по ID
    """
    try:
        service = get_table_service()
        result = service.get_table(table_id)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка получения стола {table_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/number/{number}", response_model=Dict[str, Any])
async def get_table_by_number(number: str = Path(..., description="Номер стола")):
    """
    Получает стол по номеру
    """
    try:
        service = get_table_service()
        result = service.get_table_by_number(number)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка получения стола по номеру {number}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/", response_model=Dict[str, Any])
async def get_all_tables(
    active_only: bool = Query(False, description="Только активные столы"),
    limit: Optional[int] = Query(None, description="Лимит записей"),
    offset: Optional[int] = Query(None, description="Смещение")
):
    """
    Получает все столы с фильтрацией и пагинацией
    """
    try:
        service = get_table_service()
        result = service.get_all_tables(active_only=active_only, limit=limit, offset=offset)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения всех столов: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/capacity/{min_capacity}", response_model=Dict[str, Any])
async def get_tables_by_capacity(
    min_capacity: int = Path(..., description="Минимальная вместимость"),
    max_capacity: Optional[int] = Query(None, description="Максимальная вместимость")
):
    """
    Получает столы по вместимости
    """
    try:
        service = get_table_service()
        result = service.get_tables_by_capacity(min_capacity, max_capacity)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения столов по вместимости: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.put("/{table_id}", response_model=Dict[str, Any])
async def update_table(
    table_id: int = Path(..., description="ID стола"),
    table_data: Dict[str, Any] = None
):
    """
    Обновляет данные стола
    
    Body:
        - number: str - Номер стола (опционально)
        - capacity: int - Вместимость стола (опционально)
        - is_active: bool - Активен ли стол (опционально)
    """
    try:
        service = get_table_service()
        result = service.update_table(table_id, table_data)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=400, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка обновления стола {table_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.delete("/{table_id}", response_model=Dict[str, Any])
async def delete_table(table_id: int = Path(..., description="ID стола")):
    """
    Удаляет стол
    """
    try:
        service = get_table_service()
        result = service.delete_table(table_id)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка удаления стола {table_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/search/{query}", response_model=Dict[str, Any])
async def search_tables(query: str = Path(..., description="Поисковый запрос")):
    """
    Поиск столов по номеру
    """
    try:
        service = get_table_service()
        result = service.search_tables(query)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка поиска столов: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/capacities/available", response_model=Dict[str, Any])
async def get_available_capacities():
    """
    Получает список доступных вместимостей столов
    """
    try:
        service = get_table_service()
        result = service.get_available_capacities()
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения списка вместимостей: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.patch("/{table_id}/toggle-status", response_model=Dict[str, Any])
async def toggle_table_status(table_id: int = Path(..., description="ID стола")):
    """
    Переключает статус активности стола
    """
    try:
        service = get_table_service()
        result = service.toggle_table_status(table_id)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка переключения статуса стола {table_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/stats/overview", response_model=Dict[str, Any])
async def get_table_statistics():
    """
    Получает статистику столов
    """
    try:
        service = get_table_service()
        result = service.get_table_statistics()
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения статистики столов: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")
