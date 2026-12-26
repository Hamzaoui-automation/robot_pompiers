from carte import Carte
from horloge import Horloge
from incendie import Incendie
from manager import Manager
from position import Position
from robot import RobotChenilles, RobotPattes, RobotRoues

# États de la simulation
PREPARATION = "PREPARATION"
EN_COURS = "EN_COURS"
ARRETEE = "ARRETEE"
TERMINEE = "TERMINEE"

TYPES_ROBOT = {
    "Chenilles": RobotChenilles,
    "Pattes": RobotPattes,
    "Roues": RobotRoues,
}


class Simulation:
    """Contient le scénario et le fait évoluer. Ne connaît pas le dashboard.
    Une action impossible lève une ValueError avec un message explicatif."""

    def __init__(self):
        self.dt = 0.2  # durée simulée d'un tick, en secondes
        self.horloge = Horloge(self)
        self.viderScenario(Carte())

    def viderScenario(self, carte):
        self.carte = carte
        self.base = None
        self.robots = []
        self.feux = []
        self.carte.feux = self.feux
        self.numeroFeu = 1
        self.reinitialiser()

    # --- Préparation du scénario ---

    def verifierModifiable(self):
        if self.etat == EN_COURS:
            raise ValueError("Arrêtez la simulation avant de modifier le scénario.")

    def verifierCase(self, position):
        if not self.carte.estAccessible(position):
            raise ValueError("Cette case est un obstacle ou est hors de la carte.")
        if position == self.base:
            raise ValueError("Cette case est occupée par la base.")
        for feu in self.feux:
            if feu.position == position:
                raise ValueError(f"Le feu {feu.id} est déjà défini sur cette case.")

    def chargerCarte(self, fichier):
        """Charge une nouvelle carte et repart d'un scénario vide."""
        self.verifierModifiable()
        carte = Carte()
        carte.chargerImage(fichier)
        self.viderScenario(carte)

    def placerBase(self, ligne, colonne):
        """Place la base unique : tous les robots y sont ramenés."""
        self.verifierModifiable()
        position = Position(ligne, colonne)
        self.verifierCase(position)
        self.base = position
        self.reinitialiser()

    def ajouterRobot(self, nom, type, vitesse, capacite, debit, icone):
        self.verifierModifiable()
        if self.base is None:
            raise ValueError("Placez d'abord la base : les robots en partent.")
        if nom == "":
            raise ValueError("Le robot doit avoir un nom.")
        if nom in [robot.nom for robot in self.robots]:
            raise ValueError(f"Le robot {nom} existe déjà.")
        if not (vitesse > 0 and capacite > 0 and debit > 0):
            raise ValueError("Vitesse, capacité et débit doivent être positifs.")
        classe = TYPES_ROBOT[type]
        self.robots.append(classe(nom, vitesse, capacite, debit, icone, self.carte, self.base))

    def ajouterFeu(self, ligne, colonne, puissance):
        self.verifierModifiable()
        if not puissance > 0:
            raise ValueError("La puissance du feu doit être positive.")
        position = Position(ligne, colonne)
        self.verifierCase(position)
        self.feux.append(Incendie(f"F{self.numeroFeu}", position, puissance))
        self.numeroFeu += 1

    def supprimerFeu(self, ligne, colonne):
        self.verifierModifiable()
        for feu in self.feux:
            if feu.position == Position(ligne, colonne):
                feu.reduirePuissance(feu.puissanceRestante)  # le robot en mission rentrera
                self.feux.remove(feu)
                return
        raise ValueError("Il n'y a pas de feu sur cette case.")

    # --- Pilotage ---

    def demarrer(self):
        """Lance ou reprend la simulation si le scénario est complet."""
        if self.etat == EN_COURS:
            return
        if not self.robots:
            raise ValueError("Il faut une base et au moins un robot.")
        if self.estTerminee():
            raise ValueError("Il faut au moins un feu actif.")
        for feu in self.feux:
            cases = self.carte.casesAdjacentesAccessibles(feu)
            # Les obstacles sont les mêmes pour tous : tester un robot suffit
            if self.robots[0].calculerChemin(cases) is None:
                raise ValueError(f"Aucun robot ne peut atteindre le feu {feu.id}.")
        self.etat = EN_COURS
        self.horloge.demarrer()
        self.journal.append("Simulation lancée")

    def arreter(self):
        if self.etat == EN_COURS:
            self.etat = ARRETEE
            self.horloge.arreter()
            self.journal.append("Simulation arrêtée")

    def reinitialiser(self):
        """Remet le scénario dans son état de départ."""
        self.horloge.arreter()
        self.etat = PREPARATION
        self.tempsSimule = 0
        self.journal = []
        self.manager = Manager()
        for robot in self.robots:
            robot.reinitialiser(self.base)
        for feu in self.feux:
            feu.reinitialiser()

    def estTerminee(self):
        return self.feuxActifs() == []

    def feuxActifs(self):
        return [feu for feu in self.feux if not feu.estEteint()]

    def traiterTick(self):
        """Appelée par l'horloge à chaque tick."""
        self.tempsSimule += self.dt

        for mission in self.manager.attribuerMissions(self.robots, self.feux):
            self.journal.append(f"{mission.robot.nom} affecté à {mission.cible.id}")

        feux_avant = self.feuxActifs()
        for robot in self.robots:
            robot.Evoluer(self.dt)
        for feu in feux_avant:
            if feu.estEteint():
                self.journal.append(f"{feu.id} éteint")

        if self.estTerminee():
            self.etat = TERMINEE
            self.horloge.arreter()
            self.journal.append("Fin : tous les feux sont éteints")

    # --- Lecture par le dashboard ---

    def infosGenerales(self):
        base = None
        if self.base is not None:
            base = (self.base.ligne, self.base.colonne)
        return {
            "etat": self.etat,
            "temps": self.tempsSimule,
            "base": base,
            "journal": self.journal,
        }

    def infosCarte(self):
        """Niveaux de gris de la carte, ligne par ligne."""
        return self.carte.gris

    def infosRobots(self):
        return [robot.infos() for robot in self.robots]

    def infosFeux(self):
        return [feu.infos() for feu in self.feuxActifs()]

    def typesRobot(self):
        return list(TYPES_ROBOT)

    def profilParDefaut(self, type):
        """Vitesse et capacité habituelles d'un type de robot."""
        classe = TYPES_ROBOT[type]
        return classe.VITESSE, classe.CAPACITE
