import heapq

# États de la machine à états du robot
A_BASE = "A_BASE"
EN_ROUTE = "EN_ROUTE"
EXTINCTION = "EXTINCTION"
RETOUR_BASE = "RETOUR_BASE"

# Coût ajouté pour qu'un robot contourne les feux quand c'est possible
PENALITE_FEU = 1000


class Robot:
    def __init__(self, nom, vitesseMoyenne, capaciteEau, debitExtinction, icone, carte, base):
        self.nom = nom
        self.vitesseMoyenne = vitesseMoyenne
        self.capaciteEau = capaciteEau
        self.debitExtinction = debitExtinction
        self.icone = icone
        self.carte = carte
        self.reinitialiser(base)

    def reinitialiser(self, base):
        """Remet le robot à la base, réservoir plein, sans mission."""
        self.base = base
        self.position = base
        self.etat = A_BASE
        self.mission = None
        self.trajet = []
        self.avance = 0  # progression vers la prochaine case du trajet
        self.remplirReservoir()

    def coutTerrain(self, difficulte):
        """Coût pour entrer sur une case : défini par chaque type de robot."""
        raise NotImplementedError

    # --- Dialogue avec le manager ---

    def estDisponible(self):
        return self.mission is None and self.eauRestante > 0

    def evaluerProposition(self, feu):
        """Renvoie le coût du plus court chemin vers le feu, ou None si le robot refuse."""
        if not self.estDisponible():
            return None
        resultat = self.calculerChemin(self.carte.casesAdjacentesAccessibles(feu))
        if resultat is None:
            return None
        cout, chemin = resultat
        return cout

    def accepterMission(self, mission):
        self.mission = mission
        cibles = self.carte.casesAdjacentesAccessibles(mission.cible)
        cout, self.trajet = self.calculerChemin(cibles)
        self.avance = 0
        self.etat = EN_ROUTE

    # --- Déplacement ---

    def calculerChemin(self, cibles):
        """Dijkstra : renvoie (cout, chemin) vers la cible la plus proche, ou None."""
        couts = {self.position: 0}
        precedentes = {}
        a_visiter = [(0, self.position)]

        while a_visiter:
            cout, case = heapq.heappop(a_visiter)
            if case in cibles:
                chemin = []
                while case != self.position:
                    chemin.insert(0, case)
                    case = precedentes[case]
                return cout, chemin
            for voisine in self.carte.voisines(case):
                nouveau_cout = cout + self.coutTerrain(self.carte.difficulte(voisine))
                if self.carte.estEnFeu(voisine):
                    nouveau_cout += PENALITE_FEU
                if voisine not in couts or nouveau_cout < couts[voisine]:
                    couts[voisine] = nouveau_cout
                    precedentes[voisine] = case
                    heapq.heappush(a_visiter, (nouveau_cout, voisine))
        return None

    def avancer(self, dt):
        """Avance sur le trajet : plus le terrain est difficile, plus c'est long."""
        self.avance += self.vitesseMoyenne * dt
        while self.trajet:
            cout = self.coutTerrain(self.carte.difficulte(self.trajet[0]))
            if self.avance < cout:
                break
            self.avance -= cout
            self.position = self.trajet.pop(0)

    def retournerBase(self):
        cout, self.trajet = self.calculerChemin([self.base])
        self.avance = 0
        self.etat = RETOUR_BASE

    # --- Extinction ---

    def Extinction(self, dt):
        """1 litre d'eau retire 1 point de puissance au feu."""
        feu = self.mission.cible
        quantite = min(self.debitExtinction * dt, self.eauRestante, feu.puissanceRestante)
        feu.reduirePuissance(quantite)
        self.eauRestante -= quantite
        if feu.estEteint() or self.eauRestante == 0:
            self.terminerMission()

    def terminerMission(self):
        self.mission.cloturerMission()
        self.mission = None
        self.retournerBase()

    def remplirReservoir(self):
        self.eauRestante = self.capaciteEau

    # --- Machine à états, appelée à chaque tick ---

    def Evoluer(self, dt):
        if self.etat == EN_ROUTE:
            if self.mission.cible.estEteint():
                self.terminerMission()
            else:
                self.avancer(dt)
                if not self.trajet:
                    self.etat = EXTINCTION

        elif self.etat == EXTINCTION:
            self.Extinction(dt)

        elif self.etat == RETOUR_BASE:
            self.avancer(dt)
            if not self.trajet:
                self.etat = A_BASE
                self.remplirReservoir()

    def infos(self):
        """Données affichées par le dashboard."""
        cible = "-"
        if self.mission is not None:
            cible = self.mission.cible.id
        return {
            "nom": self.nom,
            "icone": self.icone,
            "etat": self.etat,
            "ligne": self.position.ligne,
            "colonne": self.position.colonne,
            "trajet": [(case.ligne, case.colonne) for case in self.trajet],
            "eau": round(100 * self.eauRestante / self.capaciteEau),
            "cible": cible,
        }


class RobotChenilles(Robot):
    """Lent, grand réservoir, peu gêné par le terrain."""
    VITESSE = 2
    CAPACITE = 100

    def coutTerrain(self, difficulte):
        return 1 + difficulte


class RobotPattes(Robot):
    """Vitesse moyenne, petit réservoir."""
    VITESSE = 3
    CAPACITE = 40

    def coutTerrain(self, difficulte):
        return 1 + 2 * difficulte


class RobotRoues(Robot):
    """Rapide, mais très gêné par le terrain difficile."""
    VITESSE = 5
    CAPACITE = 60

    def coutTerrain(self, difficulte):
        return 1 + 6 * difficulte
