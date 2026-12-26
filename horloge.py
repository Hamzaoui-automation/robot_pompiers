class Horloge:
    """Produit les ticks qui font avancer la simulation."""

    def __init__(self, simulation):
        self.simulation = simulation
        self.cadence = 1
        self.active = False

    def demarrer(self):
        self.active = True

    def arreter(self):
        self.active = False

    def modifierCadence(self, cadence):
        self.cadence = cadence

    def delai(self):
        """Temps réel entre deux ticks, en millisecondes."""
        return int(1000 * self.simulation.dt / self.cadence)

    def emettreTick(self):
        if self.active:
            self.simulation.traiterTick()
