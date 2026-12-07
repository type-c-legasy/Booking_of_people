from app.dao.base import BaseDAO
from app.lateness.model import LatenessRecord

class LatenessDAO(BaseDAO):
    model = LatenessRecord
