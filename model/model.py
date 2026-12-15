import networkx as nx
from database.dao import DAO


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self._lista_nodi = []
        self._dizionario_nodi = {}

        self._lista_rotte = []
        self._dizionario_rotte = {}

        self._fattore_strada = None
        self.G = nx.Graph()

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        self.G.clear()

        if len(self._lista_nodi) != 0:
            pass
        else:
            self._lista_nodi = DAO.get_all_nodi(year)

        if self.G is not None:
            return self.G

        self.G.add_nodes_from(self._lista_nodi)

        rotte = self.get_rotte(year)
        for rotta in rotte:
            u = rotta.id_magazzino1
            v = rotta.id_magazzino2

            if rotta.tipo_strada == "autostrada":
                self._fattore_strada = 1
            elif rotta.tipo_strada == "statale":
                self._fattore_strada = 1.5
            else:
                self._fattore_strada = 2

            peso_calcolato = rotta.distanza * self._fattore_strada
            self.G.add_edge(u, v, peso = peso_calcolato)

        return self.G

    def get_rotte(self, anno):
        if not self._lista_rotte:
            self._lista_rotte = DAO.get_all_rotte(anno)

        for rotta in self._lista_rotte:
            self._dizionario_rotte[rotta.id] = rotta

        return self._lista_rotte

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        archi = self.G.edges
        pesi = [dati['peso'] for u, v, dati in archi(data = True)]
        ???
        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
