from position import Position


class Carte:
    """Terrain lu dans une image en niveaux de gris (clair = facile, noir = obstacle)."""

    def __init__(self):
        self.largeur = 0
        self.hauteur = 0
        self.gris = []  # gris[ligne][colonne] entre 0 et 255
        self.feux = []  # incendies présents sur le terrain

    def chargerImage(self, fichier):
        """Lit une image PGM au format texte (P2)."""
        try:
            with open(fichier) as f:
                lignes = [ligne.split("#")[0] for ligne in f]  # sans les commentaires
            mots = " ".join(lignes).split()
            if len(mots) < 4 or mots[0] != "P2":
                raise ValueError
            largeur, hauteur, maximum = int(mots[1]), int(mots[2]), int(mots[3])
            valeurs = [int(mot) for mot in mots[4:]]
            if largeur <= 0 or hauteur <= 0 or len(valeurs) != largeur * hauteur:
                raise ValueError
            if maximum <= 0 or min(valeurs) < 0 or max(valeurs) > maximum:
                raise ValueError
        except (OSError, ValueError):
            raise ValueError("Carte illisible : il faut une image PGM texte (P2) valide.")

        self.largeur = largeur
        self.hauteur = hauteur
        self.gris = []
        for i in range(hauteur):
            ligne = valeurs[i * largeur:(i + 1) * largeur]
            self.gris.append([valeur * 255 // maximum for valeur in ligne])

    def estAccessible(self, position):
        """Vrai si la case est dans la carte et n'est pas un obstacle (noir)."""
        if not (0 <= position.ligne < self.hauteur and 0 <= position.colonne < self.largeur):
            return False
        return self.gris[position.ligne][position.colonne] > 0

    def difficulte(self, position):
        """Difficulté du terrain : 0 (blanc, facile) à 1 (noir)."""
        return 1 - self.gris[position.ligne][position.colonne] / 255

    def estEnFeu(self, position):
        for feu in self.feux:
            if feu.position == position and not feu.estEteint():
                return True
        return False

    def voisines(self, position):
        """Cases accessibles en haut, en bas, à gauche et à droite."""
        cases = [
            Position(position.ligne - 1, position.colonne),
            Position(position.ligne + 1, position.colonne),
            Position(position.ligne, position.colonne - 1),
            Position(position.ligne, position.colonne + 1),
        ]
        return [case for case in cases if self.estAccessible(case)]

    def casesAdjacentesAccessibles(self, feu):
        """Cases depuis lesquelles un robot peut éteindre le feu."""
        return self.voisines(feu.position)
