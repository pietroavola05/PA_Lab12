
import datetime
from dataclasses import dataclass
from model.rifugio import Rifugio


@dataclass
class Connessione:
    id: int
    r1: Rifugio
    r2: Rifugio
    distanza: float
    difficolta: str
    durata: datetime.time
    anno: int

    def __str__(self):
        return (f"Connessione: {self.r1.nome} - {self.r2.nome}, "
                f"distanza: {self.distanza} km, difficoltà: {self.difficolta}, "
                f"tempo: {self.durata}")

    def __repr__(self):
        return (f"Connessione: {self.r1.nome} - {self.r2.nome}, "
                f"distanza: {self.distanza} km, difficoltà: {self.difficolta}, "
                f"tempo: {self.durata}")

    def calcola_peso(self):
        #Calcola peso in base alla difficolta appartenente all'oggetto Connessione
        if self.difficolta == "facile":
            grado_difficolta = 1
        elif self.difficolta == "media":
            grado_difficolta = 1.5
        elif self.difficolta == "difficile":
            grado_difficolta = 2
        else:
            grado_difficolta = 0

        peso = float(self.distanza) * float(grado_difficolta)
        return peso

