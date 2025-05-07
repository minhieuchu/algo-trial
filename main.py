from http_service import HttpService
from sql_db.init_db import initialize_database_tables

if __name__ == "__main__":
    initialize_database_tables()
    http_server = HttpService()
    http_server.start()
