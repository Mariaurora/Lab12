from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """

    @staticmethod
    def get_magazzini(anno):
        """
        Restituisce tutte le escursioni
        :return: un dizionario di tutte le Escursioni
        """
        cnx = DBConnect.get_connection()
        result = []
        if cnx is None:
            print("❌ Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """SELECT m.id ,m.nome , m.citta , m.superficie, m.capienza, m.attivo
                   FROM magazzino m , rotta r
                   WHERE (m.id =r.id_magazzino1 or m.id = r.id_magazzino2) and r.anno<=%s"""
        try:
            cursor.execute(query, (anno,))
            for row in cursor:
                magazzino = Magazzino(**row)
                result.append(magazzino)
        except Exception as e:
            print(f"Errore durante la query get_magazzini: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result

    @staticmethod
    def get_rotte(anno,dizionario):
        """
        Restituisce tutte le escursioni
        :return: un dizionario di tutte le Escursioni
        """
        cnx = DBConnect.get_connection()
        result = []
        if cnx is None:
            print("❌ Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """SELECT  id, id_magazzino1, id_magazzino2, distanza, tipo_strada ,durata, anno
                   FROM  rotta
                   WHERE  anno<=%s"""
        try:
            cursor.execute(query, (anno,))
            for row in cursor:
                m1=dizionario[row['id_magazzino1']]
                m2=dizionario[row['id_magazzino2']]
                rotta=Rotta(row['id'],m1,m2,row['distanza'],row['tipo_strada'],row['durata'],row['anno'])
                result.append(rotta)

        except Exception as e:
            print(f"Errore durante la query get_rotte: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result
