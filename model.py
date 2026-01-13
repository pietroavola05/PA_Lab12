import networkx as nx
from scipy.special.cython_special import cotdg

from database.dao import DAO


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()
        self._lista_rifugi = []


    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei rifugi considerando solo le connessioni con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_difficolta"
        """
        print(year)
        self._lista_rifugi = DAO.get_rifugi_anno(year)
        self._dict_rifugi = {}
        for rifugio in self._lista_rifugi:
            self._dict_rifugi[rifugio.id] = rifugio

        self.G.clear()
        self.G.add_nodes_from(self._lista_rifugi)

        self.connessioni = DAO.get_connessioni(year, self._dict_rifugi)

        for connessione in self.connessioni:
            peso = connessione.calcola_peso()
            self.G.add_edge(connessione.r1, connessione.r2, weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        lista_attributi_grafo = []
        for u,v,data in self.G.edges(data=True):
            lista_attributi_grafo.append(data['weight'])
        if not lista_attributi_grafo:
            return None, None
        else:
            return min(lista_attributi_grafo), max(lista_attributi_grafo)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        lista_attributi_grafo=[]
        for u,v,data in self.G.edges(data=True):
            lista_attributi_grafo.append(data['weight'])

        pesi_inferiori = []
        pesi_superiori = []

        for peso in lista_attributi_grafo:
            if peso < soglia:
                pesi_inferiori.append(peso)
            elif peso > soglia:
                pesi_superiori.append(peso)

        return len(pesi_inferiori), len(pesi_superiori)

    """Implementare la parte di ricerca del cammino minimo"""

    def cammino_minimo(self, soglia):

        #alternativa NX
        """best_costo, best_path = self.get_shortest_path_nx(soglia)
        return best_costo, best_path"""

        #MODELLO RICORSIVO
        # prima di ogni ricerca
        self._soglia = soglia
        self._peso_minimo = float('inf')
        self._sequenza_minima = []

        for nodo in self.G.nodes():
            peso_corrente = 0
            sequenza_parziale = [nodo]

            self._ricorsione(nodo, peso_corrente, sequenza_parziale)

            sequenza_parziale.pop() #in realtà la scrittura sopra si sovrascrive ma meglio precisare

        return self._peso_minimo, self._sequenza_minima


    def _ricorsione(self, nodo, peso_corrente, sequenza_parziale):

        # se supero già un certo costo non ha senso che continui questo ramo
        if peso_corrente >= self._peso_minimo:
            return

        #aggiornamento delle variabili 'Capo'
        if len(sequenza_parziale) >= 3 and peso_corrente < self._peso_minimo:
            self._peso_minimo = peso_corrente
            self._sequenza_minima = list(sequenza_parziale)

        #ricorsione
        for vicino in self.G.neighbors(nodo):
            peso = self.G.get_edge_data(vicino, nodo)['weight']

            if vicino in sequenza_parziale:
                continue

            if peso > self._soglia:
                nuovo_peso_corrente = peso_corrente + peso
                sequenza_parziale.append(vicino)

                self._ricorsione(vicino, nuovo_peso_corrente, sequenza_parziale)

                sequenza_parziale.pop()

        return


    #altra metodologia NX
    def get_shortest_path_nx(self, soglia):
        # Calcola il percorso minimo in un sottografo  (per test e confronto).
        # questa funzione non viene richiamata formalmente dal model ma può essere usata per fare un confronto con l'altra

        # faccio un copia del grafo così possa togliere gli edges che non servono per il vincolo
        G = self.G.copy()

        archi_da_rimuovere = []
        for u, v, att in G.edges(data=True):
            if att['weight'] <= soglia:
                archi_da_rimuovere.append((u, v))

        G.remove_edges_from(archi_da_rimuovere)

        best_costo = float('inf')
        best_path = []

        for source in G.nodes():
            for target in G.nodes():
                if source == target:
                    continue

                try:
                    # l'algoritmo di Dijkstra
                    path = nx.dijkstra_path(G, source, target, weight='weight')
                    path_cost = nx.dijkstra_path_length(G, source, target, weight='weight')

                    # vincolo
                    if len(path) >= 3:
                        if path_cost < best_costo:
                            best_costo = path_cost
                            best_path = path

                except nx.NetworkXNoPath:
                    # è il tipo di eccezione che scaturiste da questa function di nx
                    continue

        return best_costo, best_path


