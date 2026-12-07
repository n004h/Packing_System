import tkinter
import tkinter.simpledialog
import pymssql
import logging
from typing import Any

logger = logging.getLogger(__name__)

#def getDBConnectionDialog(_database: str, _host: str, _user: str) -> pymssql._pymssql.Connection | None:
#    while 1:
#        userPassword = tkinter.simpledialog.askstring("Password", f"{_host}/{_database}/{_user}\nEnter password:", show='*')
#        try: 
#            dbConnection = pymssql._pymssql.connect(
#                host=_host,
#                user=_user,
#                password=userPassword,
#                database=_database
#            )
#            logger.debug(f'Database: connected: {_host}/{_database}/{_user}')
#            return dbConnection
#        except pymssql._pymssql.OperationalError:
#            logger.debug(f'Database: Connection failed {_host}/{_database}/{_user}')
#            return None

def getDBConnection(_database: str, _host: str, _user: str, password: str) -> pymssql._pymssql.Connection | None:
    try: 
        dbConnection = pymssql._pymssql.connect(
            host=_host,
            user=_user,
            password=password,
            database=_database
        )
        logger.debug(f'Database: connected: {_host}/{_database}/{_user}')
        return dbConnection
    except pymssql._pymssql.OperationalError:
        logger.debug(f'Database: Connection failed {_host}/{_database}/{_user}')
    return None

def executeSetQuerry(conn: pymssql._pymssql.Connection, querry: str, *values)  -> None:
    print(f'Database: executing querry: {querry} with values: {values}')
    with conn.cursor() as cursor: 
        cursor.execute(querry, *values)
        conn.commit()

def executeGetQuerry(conn: pymssql._pymssql.Connection, querry: str, *values) -> list:
    print(f'Database: executing querry: {querry} with values: {values}')
    with conn.cursor() as cursor: 
        cursor.execute(querry, *values)
        data = cursor.fetchall()
        if len(data) == 0: return list()
        if len(data[0]) == 1: return [e[0] for e in data] #TODO what if none??
        return data

if __name__ == '__main__':
    QUERRY_UPDATE_DATE = """
    UPDATE beutelkopf
    SET bst_Gedruckt = CONVERT(date, GETDATE())
    WHERE  bst_AuftKopfLfdNr =
    (
    SELECT atk_LfdNr FROM auftkopf WHERE  atk_AuftragNr = %d
    )
    """
    conn = getDBConnection('wdorfdb', 'Troja', 'Holthaus', '22nh20wewe')
    executeSetQuerry(conn, QUERRY_UPDATE_DATE, 243273)