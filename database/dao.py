from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    @staticmethod
    def get_all_nodi(anno):
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """ select id_magazzino1 as id_magazzino
                    from rotta 
                    where anno <= %s
                    union 
                    select id_magazzino2 as id_magazzino
                    from rotta 
                    where anno <= %s
                    """
        cursor.execute(query, (anno, anno))
        for row in cursor:
            result.append(row['id_magazzino'])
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