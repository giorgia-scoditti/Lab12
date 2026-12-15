from dataclasses import dataclass

@dataclass
class Magazzino():
    id : int
    nome : str
    citta : str
    superficie : int
    capienza : int
    attivo : bool

    def __str__(self):
        return f"{self.nome} ({self.id})"