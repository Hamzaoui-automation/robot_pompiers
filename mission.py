class Mission:
    """Affectation d'un robot à un incendie."""

    def __init__(self, robot, cible, coutEstime):
        self.robot = robot
        self.cible = cible
        self.coutEstime = coutEstime
        self.terminee = False

    def cloturerMission(self):
        self.terminee = True
