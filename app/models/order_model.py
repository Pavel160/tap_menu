from sqlalchemy import (
    Column,DateTime, Float,
    Integer, func, Enum
)
from app.schemas.status_schema import OrderStatus
from sqlalchemy.orm import relationship
from database.postgres import Base


class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    status = Column(Enum(OrderStatus, name="order_status"), nullable=False, default=OrderStatus.created)
    total_amount = Column(Float, default=0)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Связь "один-ко-многим" (One-to-Many).
    # Один заказ может содержать несколько позиций.
    # `items` — это список всех позиций, относящихся к данному заказу.
    # `cascade="all, delete-orphan"` обеспечивает удаление всех позиций, если заказ удаляется.
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    # Связь "один-к-одному" (One-to-One).
    # У одного заказа может быть только один платёж.
    # `payment` — это не список, а один объект Payment.
    payment = relationship("Payment", back_populates="order", uselist=False, cascade="all, delete-orphan")
