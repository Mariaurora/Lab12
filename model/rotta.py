from dataclasses import dataclass
from datetime import time

from model.magazzino import Magazzino

@dataclass
class Rotta:
    id :int
    m1 : Magazzino
    m2 : Magazzino
    distanza : float
    tipo_strada : str
    durata : time
    anno : int

    def __str__(self) :
        return f'{self.id}'
    def __repr__(self) :
        return f'{self.id}'
    def __hash__(self) :
        return hash(self.id)