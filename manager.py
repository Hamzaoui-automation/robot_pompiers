from mission import Mission


class Manager:
    """Répartit les incendies entre les robots."""

    def __init__(self):
        self.affectations = []  # missions en cours

    def attribuerMissions(self, robots, feux):
        """Stratégie : chaque feu reçoit le robot libre le plus proche.
        Renvoie les nouvelles missions."""
        self.affectations = [m for m in self.affectations if not m.terminee]
        feux_pris = [mission.cible for mission in self.affectations]
        feux_libres = [f for f in feux if not f.estEteint() and f not in feux_pris]

        offres = self.collecterOffres(robots, feux_libres)
        missions = []
        robots_pris = []
        for feu in feux_libres:
            meilleure = None
            for offre in offres:
                if offre.cible is feu and offre.robot not in robots_pris:
                    if meilleure is None or offre.coutEstime < meilleure.coutEstime:
                        meilleure = offre
            if meilleure is not None:
                missions.append(meilleure)
                robots_pris.append(meilleure.robot)

        self.appliquerAffectations(missions)
        return missions

    def collecterOffres(self, robots, feux):
        """Propose chaque feu à chaque robot et garde les réponses positives."""
        offres = []
        for feu in feux:
            for robot in robots:
                cout = robot.evaluerProposition(feu)
                if cout is not None:
                    offres.append(Mission(robot, feu, cout))
        return offres

    def appliquerAffectations(self, missions):
        for mission in missions:
            mission.robot.accepterMission(mission)
            self.affectations.append(mission)
