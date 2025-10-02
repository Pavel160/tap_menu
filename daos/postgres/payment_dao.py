from app.models.payment_model import Payment
from .base import BaseDAO

class PaymentDAO(BaseDAO[Payment]):
    model = Payment
