from sqlalchemy import create_engine
from sqlalchemy_utils import database_exists, create_database

from config import SQLALCHEMY_DATABASE_URL
from sql_db.base_class import Base

sql_alchemy_engine = create_engine(SQLALCHEMY_DATABASE_URL, pool_pre_ping=True)


def initialize_database_tables() -> bool:
    if not database_exists(sql_alchemy_engine.url):
        create_database(sql_alchemy_engine.url)

    Base.metadata.create_all(bind=sql_alchemy_engine)
    return True


def clear_database_tables() -> bool:
    Base.metadata.drop_all(bind=sql_alchemy_engine)
    return True
