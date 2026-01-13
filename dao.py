from database.DB_connect import DBConnect
from model.connessione import Connessione
from model.rifugio import Rifugio


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """

    @staticmethod
    def get_rifugi_anno(anno) -> list[Rifugio] | None:
        """
        Restituisce tutti i rifugi di uno specifico anno
        :return: una lista di Rifugio
        """
        cnx = DBConnect.get_connection()
        result = []
        if cnx is None:
            print("Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """ select distinct r.id, r.nome, r.localita, r.altitudine, r.capienza, r.aperto
                        from rifugio r, connessione c 
                        where c.anno <= %s and (r.id = c.id_rifugio1 or r.id = c.id_rifugio2 )"""
        try:
            cursor.execute(query, (anno,))
            for row in cursor:
                rifugio = Rifugio(**row)
                result.append(rifugio)
        except Exception as e:
            print(f"Errore durante la query get_rifugi_anno: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result

    @staticmethod
    def get_connessioni(anno, dict_rifugi) -> list[Connessione] | None:
        cnx = DBConnect.get_connection()
        result = []
        if cnx is None:
            print("Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """ select *
                       from connessione c 
                       where c.anno <= %s """
        try:
            cursor.execute(query, (anno,))
            for row in cursor:
                rifugio1 = dict_rifugi[row['id_rifugio1']]
                rifugio2 = dict_rifugi[row['id_rifugio2']]

                connessione = Connessione(
                    id=row['id'],
                    r1=rifugio1,
                    r2=rifugio2,
                    distanza=row['distanza'],
                    difficolta=row['difficolta'],
                    durata=row['durata'],
                    anno=row['anno'],
                )

                result.append(connessione)
        except Exception as e:
            print(f"Errore durante la query get_connessioni: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result
    # TODO
