from sqlalchemy import (
    Column,Integer,Float, ForeignKey,
    String
)
from sqlalchemy.orm import relationship
from database.postgres import Base


class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    menu_id = Column(Integer, ForeignKey("menu.id"), nullable=False)
    price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)

    # Связь "многие-к-одному" (Many-to-One).
    # Множество позиций (OrderItem) может принадлежать одному заказу (Order).
    # `order` позволяет получить объект родительского заказа, к которому относится данная позиция.
    order = relationship("Order", back_populates="items")
    # Связь "многие-к-одному" (Many-to-One).
    # Множество позиций (OrderItem) может быть связано с одним блюдом (Menu).
    # `menu` позволяет получить объект связанного блюда из меню.
    menu = relationship("Menu", back_populates="order_items")
