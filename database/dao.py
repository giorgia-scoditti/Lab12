from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    @staticmethod
    def get_all_magazzini():
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """ select *
                    from magazzino
                    """
        cursor.execute(query)
        for row in cursor:
            magazzino = Magazzino(**row)
            result.append(magazzino)
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_all_rotte(anno):
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """ select *
                    from rotta 
                    where anno <= %s
                """
        cursor.execute(query, (anno, ))
        for row in cursor:
            rotta = Rotta(**row)
            result.append(rotta)
        cursor.close()
        conn.close()
        return result