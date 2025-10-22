"""
API маршруты для работы с бронированиями
"""

from fastapi import APIRouter, HTTPException, Query, Path
from typing import Optional, Dict, Any
from datetime import date, time
from services.booking_service import BookingService
from database.database_driver import PostgreSQLDriver
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/bookings", tags=["bookings"])


def get_booking_service() -> BookingService:
    """Получает экземпляр сервиса бронирований"""
    db = PostgreSQLDriver()
    db.connect()
    return BookingService(db)


@router.post("/", response_model=Dict[str, Any])
async def create_booking(booking_data: Dict[str, Any]):
    """
    Создает новое бронирование
    
    Body:
        - user_id: int - ID пользователя
        - table_id: int - ID стола
        - booking_date: date - Дата бронирования
        - start_time: time - Время начала
        - end_time: time - Время окончания
        - status: str - Статус бронирования (по умолчанию 'pending')
        - notes: str - Дополнительные заметки
    """
    try:
        service = get_booking_service()
        result = service.create_booking(booking_data)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=400, detail=result['message'])
            
    except Exception as e:
        logger.error(f"Ошибка создания бронирования: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/{booking_id}", response_model=Dict[str, Any])
async def get_booking(booking_id: int = Path(..., description="ID бронирования")):
    """
    Получает бронирование по ID
    """
    try:
        service = get_booking_service()
        result = service.get_booking(booking_id)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка получения бронирования {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/user/{user_id}", response_model=Dict[str, Any])
async def get_user_bookings(
    user_id: int = Path(..., description="ID пользователя"),
    status: Optional[str] = Query(None, description="Фильтр по статусу"),
    limit: Optional[int] = Query(None, description="Лимит записей"),
    offset: Optional[int] = Query(None, description="Смещение")
):
    """
    Получает бронирования пользователя
    """
    try:
        service = get_booking_service()
        result = service.get_user_bookings(user_id, status=status, limit=limit, offset=offset)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения бронирований пользователя {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/table/{table_id}", response_model=Dict[str, Any])
async def get_table_bookings(
    table_id: int = Path(..., description="ID стола"),
    booking_date: Optional[date] = Query(None, description="Фильтр по дате"),
    status: Optional[str] = Query(None, description="Фильтр по статусу")
):
    """
    Получает бронирования стола
    """
    try:
        service = get_booking_service()
        result = service.get_table_bookings(table_id, booking_date=booking_date, status=status)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения бронирований стола {table_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/date/{booking_date}", response_model=Dict[str, Any])
async def get_date_bookings(
    booking_date: date = Path(..., description="Дата бронирования"),
    status: Optional[str] = Query(None, description="Фильтр по статусу")
):
    """
    Получает все бронирования на определенную дату
    """
    try:
        service = get_booking_service()
        result = service.get_date_bookings(booking_date, status=status)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения бронирований на дату {booking_date}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/", response_model=Dict[str, Any])
async def get_all_bookings(
    status: Optional[str] = Query(None, description="Фильтр по статусу"),
    limit: Optional[int] = Query(None, description="Лимит записей"),
    offset: Optional[int] = Query(None, description="Смещение")
):
    """
    Получает все бронирования с фильтрацией и пагинацией
    """
    try:
        service = get_booking_service()
        result = service.get_all_bookings(status=status, limit=limit, offset=offset)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения всех бронирований: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/availability/check", response_model=Dict[str, Any])
async def check_availability(
    table_id: int = Query(..., description="ID стола"),
    booking_date: date = Query(..., description="Дата бронирования"),
    start_time: time = Query(..., description="Время начала"),
    end_time: time = Query(..., description="Время окончания")
):
    """
    Проверяет доступность стола на указанное время
    """
    try:
        service = get_booking_service()
        result = service.check_availability(table_id, booking_date, start_time, end_time)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка проверки доступности: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/availability/times/{table_id}", response_model=Dict[str, Any])
async def get_available_times(
    table_id: int = Path(..., description="ID стола"),
    booking_date: date = Query(..., description="Дата бронирования"),
    duration_minutes: int = Query(120, description="Продолжительность в минутах")
):
    """
    Получает доступные временные слоты для стола
    """
    try:
        service = get_booking_service()
        result = service.get_available_times(table_id, booking_date, duration_minutes)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения доступных слотов: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.put("/{booking_id}", response_model=Dict[str, Any])
async def update_booking(
    booking_id: int = Path(..., description="ID бронирования"),
    booking_data: Dict[str, Any] = None
):
    """
    Обновляет данные бронирования
    
    Body:
        - user_id: int - ID пользователя (опционально)
        - table_id: int - ID стола (опционально)
        - booking_date: date - Дата бронирования (опционально)
        - start_time: time - Время начала (опционально)
        - end_time: time - Время окончания (опционально)
        - status: str - Статус бронирования (опционально)
        - notes: str - Дополнительные заметки (опционально)
    """
    try:
        service = get_booking_service()
        result = service.update_booking(booking_id, booking_data)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=400, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка обновления бронирования {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.patch("/{booking_id}/cancel", response_model=Dict[str, Any])
async def cancel_booking(booking_id: int = Path(..., description="ID бронирования")):
    """
    Отменяет бронирование
    """
    try:
        service = get_booking_service()
        result = service.cancel_booking(booking_id)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка отмены бронирования {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.patch("/{booking_id}/confirm", response_model=Dict[str, Any])
async def confirm_booking(booking_id: int = Path(..., description="ID бронирования")):
    """
    Подтверждает бронирование
    """
    try:
        service = get_booking_service()
        result = service.confirm_booking(booking_id)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка подтверждения бронирования {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.delete("/{booking_id}", response_model=Dict[str, Any])
async def delete_booking(booking_id: int = Path(..., description="ID бронирования")):
    """
    Удаляет бронирование
    """
    try:
        service = get_booking_service()
        result = service.delete_booking(booking_id)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=404, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка удаления бронирования {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/stats/period", response_model=Dict[str, Any])
async def get_booking_statistics(
    start_date: date = Query(..., description="Начальная дата"),
    end_date: date = Query(..., description="Конечная дата")
):
    """
    Получает статистику бронирований за период
    """
    try:
        service = get_booking_service()
        result = service.get_booking_statistics(start_date, end_date)
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения статистики бронирований: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/statuses/available", response_model=Dict[str, Any])
async def get_booking_statuses():
    """
    Получает список всех возможных статусов бронирования
    """
    try:
        service = get_booking_service()
        result = service.get_booking_statuses()
        
        return result
            
    except Exception as e:
        logger.error(f"Ошибка получения списка статусов: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")
