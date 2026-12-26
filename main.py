import os

from dashboard import Dashboard
from simulation import Simulation

DOSSIER = os.path.dirname(os.path.abspath(__file__))


def preparerExemple(simulation):
    """Scénario de départ : deux robots et deux feux."""
    simulation.chargerCarte(os.path.join(DOSSIER, "cartes", "carte1.pgm"))
    simulation.placerBase(7, 2)
    simulation.ajouterRobot("R1", "Chenilles", 2, 100, 10, "■")
    simulation.ajouterRobot("R2", "Roues", 5, 60, 10, "●")
    simulation.ajouterFeu(2, 15, 50)
    simulation.ajouterFeu(11, 13, 80)


if __name__ == "__main__":
    simulation = Simulation()
    preparerExemple(simulation)
    dashboard = Dashboard(simulation, simulation.horloge)
    dashboard.lancer()
