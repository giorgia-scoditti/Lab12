import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self._lista_magazzini = []
        self._dizionario_magazzini = {}

        self._lista_rotte = []
        self._dizionario_rotte = {}

        self.G = nx.Graph()

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # 1. Svuoto il grafo.
        self.G.clear()

        # 2. Popolo il dizionario per risalire al magazzino dall'id.
        magazzini = DAO.get_all_magazzini()
        for magazzino in magazzini:
            self._dizionario_magazzini[magazzino.id] = magazzino

        # 3. Aggiungo un arco per ogni rotta che rientra nell'anno selezionato.
        rotte = DAO.get_all_rotte(year)
        for rotta in rotte:
            u = self._dizionario_magazzini[rotta.id_magazzino1]
            v = self._dizionario_magazzini[rotta.id_magazzino2]
            peso = self.calcola_peso(rotta)
            self.G.add_edge(u, v, weight = peso)

        # 4. Restituisco il grafo.
        return self.G

    def calcola_peso(self, rotta):
        tipo = rotta.tipo_strada
        if tipo == "autostrada":
            fattore = 1
        elif tipo == "statale":
            fattore = 1.5
        else:
            fattore = 2
        return float(rotta.distanza) * fattore

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        if self.G.number_of_edges() == 0:
            return None, None

        archi = self.G.edges
        pesi = []
        for u, v, dati in archi(data = True):
            pesi.append(dati['weight'])
        minimo = min(pesi)
        massimo = max(pesi)
        return minimo, massimo

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        archi = self.G.edges
        minori = 0
        maggiori = 0

        for u, v, dati in archi(data = True):
            if dati['weight'] < soglia:
                minori += 1
            elif dati['weight'] > soglia:
                maggiori += 1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    def grafo_filtrato(self, soglia):
        grafo_filtrato = nx.Graph()
        archi = self.G.edges

        for u, v, dati in archi(data = True):
            if dati['weight'] > soglia:
                grafo_filtrato.add_edge(u, v, weight = dati['weight'])
        return grafo_filtrato

    def nodi(self, grafo, percorso):
        # Lista che conterrà le singole tratte del percorso.
        # Se ho [A, B, C], questa diventerà [(A, B, peso), (B, C, peso)].
        archi = []

        # Con N nodi, ci saranno N - 1 archi.
        for i in range(len(percorso) - 1):
            # Nodo di partenza.
            u = percorso[i]
            # Nodo successivo nel percorso.
            v = percorso[i + 1]
            # Peso salvato nel grafo per questo arco.
            peso = grafo[u][v]['weight']
            archi.append((u, v, peso))
        return archi

    def cammino_minimo_ricorsivo(self, soglia):
        # Questa funzione:
        # 1. Imposta il costo migliore a infinito.
        grafo = self.grafo_filtrato(soglia)
        self._miglior_percorso = []
        self._miglior_costo = float('inf')

        # 2. Fa partire la ricerca da ogni nodo.
        for nodo in grafo.nodes:
            self.ricorsione(grafo, [nodo], 0)

        return self.nodi(grafo, self._miglior_percorso)

    def ricorsione(self, grafo, parziale, costo):
        # Caso finale: almeno 3 nodi.
        if len(parziale) >= 3:
            if costo < self._miglior_costo:
                self._miglior_percorso = list(parziale)
                self._miglior_costo = costo
            return

        # Caso ricorsivo: provo ad aggiungere ogni vicino.
        ultimo = parziale[-1]
        for vicino in grafo.neighbors(ultimo):
            if vicino not in parziale:
                peso = grafo[ultimo][vicino]['weight']
                parziale.append(vicino)
                self.ricorsione(grafo, parziale, costo + peso)
                parziale.pop()

    def cammino_minimo_nx(self, soglia):
        # Questa funzione:
        # 1. Prova tutte le coppie di magazzini.
        # 2. Chiede a NetworkX la strada più economica tra le due.
        # 3. Tiene la strada migliore.
        grafo = self.grafo_filtrato(soglia)
        self._miglior_percorso = []
        self._miglior_costo = float('inf')

        # I due cicli formano ogni coppia possibile.
        nodi = list(grafo.nodes)
        for inizio in nodi:
            for fine in nodi:
                if inizio == fine:
                    continue

                # Servono almeno 2 archi, ma Dijkstra potrebbe scegliere il collegamento diretto.
                # Per questo lo rimuovo da una copia, così il grafo originale resta intatto.
                copia = grafo.copy()
                if copia.has_edge(inizio, fine):
                    copia.remove_edge(inizio, fine)

                # Ricerca.
                # Controlla che esista ancora una strada.
                if nx.has_path(copia, inizio, fine):
                    # Restituisce i nodi del percorso più economico.
                    percorso = nx.dijkstra_path(copia, inizio, fine)
                    # Restituisce il suo costo.
                    costo = nx.dijkstra_path_length(copia, inizio, fine)
                    # Se il costo è minore del migliore, salvo il percorso e il costo.
                    if costo < self._miglior_costo:
                        self._miglior_percorso = percorso
                        self._miglior_costo = costo
        return self.nodi(grafo, self._miglior_percorso)