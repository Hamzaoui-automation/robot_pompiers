from dataclasses import dataclass


# frozen : une position peut servir de clé de dictionnaire
# order : deux positions peuvent être comparées (utile pour Dijkstra)
@dataclass(frozen=True, order=True)
class Position:
    ligne: int
    colonne: int
