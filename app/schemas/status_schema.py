from enum import Enum


class OrderStatus(str, Enum):
    created = "Добавлен"
    prepare = "Готовится"
    cancelled = "Отменён"
    removed = "Удалён"
    updated = "Обновлён"

class PaymentStatus(str, Enum):
    pending = "Не оплачен"
    paid = "Оплачено"
    failed = "Ошибка оплаты"
    money_back = "Возврат средств"
