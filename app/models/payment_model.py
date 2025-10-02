from sqlalchemy import (
    Column, DateTime, Integer,
    func, Enum, ForeignKey, Float
)
from app.schemas.status_schema import PaymentStatus
from sqlalchemy.orm import relationship
from database.postgres import Base


class Payment(Base):
    __tablename__ = "payments"
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), unique=True, nullable=False)
    total_amount = Column(Float, nullable=False)
    status = Column(Enum(PaymentStatus, name="payment_status"), nullable=False, default=PaymentStatus.pending)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Связь "один-к-одному" (One-to-One).
    # Каждый платёж связан только с одним заказом.
    # `order` позволяет получить объект родительского заказа.
    order = relationship("Order", back_populates="payment")
