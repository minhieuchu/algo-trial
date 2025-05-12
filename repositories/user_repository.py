import logging
from sqlalchemy.orm import Session

from orm_models.user import ORMUserModel
from repositories.base_repository import RepositoryBase

logging.basicConfig(level=logging.ERROR)
_logger = logging.getLogger(__name__)


class UserRepository(RepositoryBase[ORMUserModel]):
    def get_user_by_email(self, db: Session, email: str) -> tuple[bool, ORMUserModel]:
        status = True
        user = None
        try:
            user = db.query(self.model).filter(self.model.email == email).first()
        except Exception as e:
            _logger.error("Database Exception: %s", e.__repr__())
            status = False

        return status, user


user_repository = UserRepository(ORMUserModel)
