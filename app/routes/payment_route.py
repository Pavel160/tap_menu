from app.dependencies.database import get_async_session
from app.schemas.payment_schema import PaymentCreate, PaymentRead
from fastapi import APIRouter, Depends, status
from services.payment_service import PaymentService
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List


router = APIRouter(prefix="/payments", tags=["Оплата"])


@router.post(
    "/",
    response_model=PaymentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Произвести оплату"
    )
async def create_payment(
    payment: PaymentCreate,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Создает новую транзакцию оплаты.
    """
    return await PaymentService.create_payment(session, payment)


@router.get(
    "/",
    response_model=List[PaymentRead],
    summary="Получить список всех платежей"
    )
async def get_payments(
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Возвращает список всех существующих платежей.
    """
    return await PaymentService.list_payments(session)


@router.get(
    "/{payment_id}",
    response_model=PaymentRead,
    summary="Получить платеж по ID"
    )
async def get_payment(
    payment_id: int,
    session: AsyncSession = Depends(get_async_session)
    ):
    """
    Возвращает детали платежа по его ID.
    """
    payment = await PaymentService.get_payment(session, payment_id)
    return payment
