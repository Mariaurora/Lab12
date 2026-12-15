import networkx as nx

from database.dao import DAO


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.G= nx.Graph()
        self._dizionario_magazzini={}
        self._peso_migliore = float('inf')
        self._cammino_minimo = []


    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G.clear()
        magazzini= DAO.get_magazzini(year)
        for nodo in magazzini:
            self.G.add_node(nodo)
            self._dizionario_magazzini[nodo.id]=nodo

        rotte=DAO.get_rotte(year,self._dizionario_magazzini)
        for rotta in rotte:
            distanza=rotta.distanza
            tipo_strada=rotta.tipo_strada
            if tipo_strada == 'autostrada':
                fattore_stradale = 1
            elif tipo_strada == 'statale':
                fattore_stradale = 1.5
            else :
                fattore_stradale = 2
            peso = float(distanza)*float(fattore_stradale)
            self.G.add_edge(rotta.m1,rotta.m2, weight=peso)


    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        lista_pesi =[]
        for u,v, data in self.G.edges(data=True):
            peso =data['weight']
            lista_pesi.append(peso)
        lista_pesi.sort()
        peso_min = lista_pesi[0]
        peso_max = lista_pesi[-1]
        return peso_min, peso_max




    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        archi =self.G.edges(data=True)
        minori=0
        maggiori=0
        for u,v,data in archi:
            if data['weight'] < soglia:
                minori +=1
            elif data['weight'] > soglia:
                maggiori +=1
        return minori, maggiori




    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
    def cammino_minimo_con_dijkstra(self, soglia):

        archi = []

        # Prendo solo gli archi con peso maggiore della soglia
        for u, v, data in self.G.edges(data=True):
            if data['weight'] > soglia:
                archi.append((u, v))

        # Creo un grafo con solo gli archi accettabili
        H = self.G.edge_subgraph(archi).copy()

        self._peso_migliore = float('inf')
        self._cammino_minimo = []

        nodi = list(H.nodes())

        # Provo tutte le coppie di nodi
        for i in range(len(nodi)):
            for j in range(i + 1, len(nodi)):

                u = nodi[i]
                v = nodi[j]

                G2 = H.copy()

                # Tolgo l'eventuale arco diretto tra i due nodi
                if G2.has_edge(u, v):
                    G2.remove_edge(u, v)

                try:
                    peso, cammino = nx.single_source_dijkstra(
                        G2, u, v, weight='weight'
                    )

                    # Il cammino deve avere almeno due archi
                    if len(cammino) >= 3 and peso < self._peso_migliore:

                        self._peso_migliore = peso
                        self._cammino_minimo = []

                        for k in range(len(cammino) - 1):
                            a = cammino[k]
                            b = cammino[k + 1]

                            data = H.get_edge_data(a, b)
                            self._cammino_minimo.append((a, b, data))

                except nx.NetworkXNoPath:
                    pass

        return self._cammino_minimo

    def cammino_minimo_ricorsivo(self, soglia):

        self._peso_migliore = float('inf')
        self._cammino_minimo = []

        for nodo in self.G.nodes():
            nodi = [nodo]
            archi = []
            self.ricorsione(nodi, archi, soglia)

        return self._cammino_minimo

    def ricorsione(self, nodi, archi, soglia):

        peso_totale = 0

        for u, v, data in archi:
            peso_totale += data['weight']

        # Controllo se ho trovato un cammino migliore
        if len(archi) >= 2:
            peso_totale = self.calcola_peso(archi)
            if peso_totale < self._peso_migliore:
                self._peso_migliore = peso_totale
                self._cammino_minimo = archi.copy()

        # Prendo l'ultimo nodo del cammino
        ultimo = nodi[-1]

        for vicino in self.G.neighbors(ultimo):

            if vicino not in nodi:

                data = self.G.get_edge_data(ultimo, vicino)

                if data['weight'] > soglia:
                    nodi.append(vicino)
                    archi.append((ultimo, vicino, data))

                    self.ricorsione(nodi, archi, soglia)

                    # Torno indietro
                    nodi.pop()
                    archi.pop()

    def calcola_peso(self,archi):
        peso_totale = 0

        for u, v, data in archi:
            peso_totale += data['weight']
        return peso_totale