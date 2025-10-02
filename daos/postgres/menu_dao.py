from app.models.menu_model import Menu
from .base import BaseDAO

class MenuDAO(BaseDAO[Menu]):
    model = Menu
