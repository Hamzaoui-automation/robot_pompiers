class Incendie:
    def __init__(self, id, position, puissance):
        self.id = id
        self.position = position
        self.puissanceInitiale = puissance
        self.puissanceRestante = puissance

    def reduirePuissance(self, quantite):
        self.puissanceRestante = max(0, self.puissanceRestante - quantite)

    def estEteint(self):
        return self.puissanceRestante == 0

    def reinitialiser(self):
        self.puissanceRestante = self.puissanceInitiale

    def infos(self):
        """Données affichées par le dashboard."""
        return {
            "id": self.id,
            "ligne": self.position.ligne,
            "colonne": self.position.colonne,
            "puissance": self.puissanceRestante,
        }
