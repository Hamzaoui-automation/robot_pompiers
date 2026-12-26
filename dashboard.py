import tkinter as tk
from tkinter import filedialog, ttk

LARGEUR_MAX = 720
HAUTEUR_MAX = 520

COULEURS_ETAT = {
    "A_BASE": "blue",
    "EN_ROUTE": "darkorange",
    "EXTINCTION": "red",
    "RETOUR_BASE": "green",
}


class Dashboard:
    """Interface graphique. Elle ne contient aucune règle de la simulation :
    elle appelle les fonctions de Simulation et de Horloge, puis affiche le résultat."""

    def __init__(self, simulation, horloge):
        self.simulation = simulation
        self.horloge = horloge
        self.taille = 1  # taille d'une case en pixels

        self.fenetre = tk.Tk()
        self.fenetre.title("Simulateur de robots pompiers")
        self.fenetre.resizable(False, False)

        self.creerBarre()
        self.creerCarte()
        self.creerPanneau()

        self.dessinerCarte()
        self.rafraichir()

    def lancer(self):
        self.boucle()
        self.fenetre.mainloop()

    def boucle(self):
        """Fait battre l'horloge régulièrement."""
        self.horloge.emettreTick()
        self.rafraichir()
        self.fenetre.after(self.horloge.delai(), self.boucle)

    # --- Construction de la fenêtre ---

    def creerBarre(self):
        barre = ttk.Frame(self.fenetre, padding=5)
        barre.grid(row=0, column=0, columnspan=2, sticky="w")

        ttk.Button(barre, text="Charger carte...", command=self.clicCharger).pack(side="left")
        ttk.Button(barre, text="Lancer / Reprendre", command=self.clicLancer).pack(side="left")
        ttk.Button(barre, text="Arrêter", command=self.clicArreter).pack(side="left")
        ttk.Button(barre, text="Réinitialiser", command=self.clicReinitialiser).pack(side="left")

        ttk.Label(barre, text="   Cadence :").pack(side="left")
        self.choixCadence = ttk.Combobox(barre, values=["1x", "2x", "5x"], width=4, state="readonly")
        self.choixCadence.set("1x")
        self.choixCadence.bind("<<ComboboxSelected>>", self.clicCadence)
        self.choixCadence.pack(side="left")

        self.texteEtat = ttk.Label(barre)
        self.texteEtat.pack(side="left", padx=15)

    def creerCarte(self):
        self.canvas = tk.Canvas(self.fenetre, bg="white")
        self.canvas.grid(row=1, column=0, padx=5, sticky="n")
        self.canvas.bind("<Button-1>", self.clicCarte)

        self.texteErreur = ttk.Label(self.fenetre, foreground="red", padding=5)
        self.texteErreur.grid(row=2, column=0, columnspan=2, sticky="w")

    def creerPanneau(self):
        panneau = ttk.Frame(self.fenetre, padding=5)
        panneau.grid(row=1, column=1, sticky="n")

        # Action réalisée par un clic sur la carte
        cadre = ttk.LabelFrame(panneau, text="Clic sur la carte", padding=5)
        cadre.pack(fill="x")
        self.outil = tk.StringVar(value="feu")
        ttk.Radiobutton(cadre, text="Placer la base", variable=self.outil, value="base").pack(anchor="w")
        ttk.Radiobutton(cadre, text="Ajouter un feu", variable=self.outil, value="feu").pack(anchor="w")
        ttk.Radiobutton(cadre, text="Supprimer un feu", variable=self.outil, value="supprimer").pack(anchor="w")
        self.champPuissance = self.creerChamp(cadre, "Puissance du feu", "50")

        # Profil du robot à ajouter
        cadre = ttk.LabelFrame(panneau, text="Nouveau robot", padding=5)
        cadre.pack(fill="x", pady=5)
        self.champNom = self.creerChamp(cadre, "Nom", "R3")
        self.choixType = self.creerListe(cadre, "Type", self.simulation.typesRobot())
        self.choixType.bind("<<ComboboxSelected>>", self.clicType)
        self.champVitesse = self.creerChamp(cadre, "Vitesse moyenne", "")
        self.champCapacite = self.creerChamp(cadre, "Capacité eau", "")
        self.champDebit = self.creerChamp(cadre, "Débit extinction", "10")
        self.choixIcone = self.creerListe(cadre, "Icône", ["▲", "■", "●", "◆", "★"])
        ttk.Button(cadre, text="Ajouter le robot", command=self.clicAjouterRobot).pack()
        self.clicType()

        # Suivi de la simulation
        cadre = ttk.LabelFrame(panneau, text="État de l'équipe", padding=5)
        cadre.pack(fill="x")
        self.tableau = ttk.Treeview(cadre, columns=("nom", "etat", "eau", "feu"), show="headings", height=4)
        for colonne, titre, largeur in [("nom", "Nom", 60), ("etat", "État", 100), ("eau", "Eau", 50), ("feu", "Feu", 40)]:
            self.tableau.heading(colonne, text=titre)
            self.tableau.column(colonne, width=largeur)
        self.tableau.pack()

        cadre = ttk.LabelFrame(panneau, text="Journal", padding=5)
        cadre.pack(fill="x", pady=5)
        self.journal = tk.Listbox(cadre, height=6)
        self.journal.pack(fill="x")

    def creerChamp(self, parent, texte, valeur):
        ligne = ttk.Frame(parent)
        ligne.pack(fill="x", pady=1)
        ttk.Label(ligne, text=texte, width=18).pack(side="left")
        champ = ttk.Entry(ligne, width=12)
        champ.insert(0, valeur)
        champ.pack(side="left")
        return champ

    def creerListe(self, parent, texte, valeurs):
        ligne = ttk.Frame(parent)
        ligne.pack(fill="x", pady=1)
        ttk.Label(ligne, text=texte, width=18).pack(side="left")
        liste = ttk.Combobox(ligne, values=valeurs, width=10, state="readonly")
        liste.set(valeurs[0])
        liste.pack(side="left")
        return liste

    # --- Actions de l'utilisateur ---

    def executer(self, fonction, *parametres):
        """Appelle une fonction de la simulation et affiche son message en cas d'erreur."""
        try:
            fonction(*parametres)
            self.texteErreur.config(text="")
        except ValueError as erreur:
            self.texteErreur.config(text=str(erreur))
        self.rafraichir()

    def clicCharger(self):
        fichier = filedialog.askopenfilename(filetypes=[("Image PGM", "*.pgm")])
        if fichier:
            self.executer(self.simulation.chargerCarte, fichier)
            self.dessinerCarte()
            self.rafraichir()

    def clicLancer(self):
        self.executer(self.simulation.demarrer)

    def clicArreter(self):
        self.executer(self.simulation.arreter)

    def clicReinitialiser(self):
        self.executer(self.simulation.reinitialiser)

    def clicCadence(self, evenement):
        cadence = int(self.choixCadence.get().replace("x", ""))
        self.horloge.modifierCadence(cadence)

    def clicType(self, evenement=None):
        """Propose la vitesse et la capacité habituelles du type choisi."""
        vitesse, capacite = self.simulation.profilParDefaut(self.choixType.get())
        self.champVitesse.delete(0, "end")
        self.champVitesse.insert(0, vitesse)
        self.champCapacite.delete(0, "end")
        self.champCapacite.insert(0, capacite)

    def clicCarte(self, evenement):
        ligne = evenement.y // self.taille
        colonne = evenement.x // self.taille
        if self.outil.get() == "base":
            self.executer(self.simulation.placerBase, ligne, colonne)
        elif self.outil.get() == "supprimer":
            self.executer(self.simulation.supprimerFeu, ligne, colonne)
        else:
            self.executer(self.ajouterFeu, ligne, colonne)

    def clicAjouterRobot(self):
        self.executer(self.ajouterRobot)

    def ajouterFeu(self, ligne, colonne):
        puissance = self.lireNombre(self.champPuissance)
        self.simulation.ajouterFeu(ligne, colonne, puissance)

    def ajouterRobot(self):
        self.simulation.ajouterRobot(
            self.champNom.get().strip(),
            self.choixType.get(),
            self.lireNombre(self.champVitesse),
            self.lireNombre(self.champCapacite),
            self.lireNombre(self.champDebit),
            self.choixIcone.get(),
        )

    def lireNombre(self, champ):
        try:
            return float(champ.get().replace(",", "."))
        except ValueError:
            raise ValueError(f"« {champ.get()} » n'est pas un nombre.")

    # --- Affichage ---

    def dessinerCarte(self):
        """Dessine le terrain (une seule fois par carte)."""
        gris = self.simulation.infosCarte()
        hauteur = len(gris)
        largeur = len(gris[0])
        self.taille = max(1, min(LARGEUR_MAX // largeur, HAUTEUR_MAX // hauteur))
        self.canvas.config(width=largeur * self.taille, height=hauteur * self.taille)
        self.canvas.delete("all")
        for i in range(hauteur):
            for j in range(largeur):
                niveau = gris[i][j]
                couleur = f"#{niveau:02x}{niveau:02x}{niveau:02x}"
                x, y = j * self.taille, i * self.taille
                self.canvas.create_rectangle(x, y, x + self.taille, y + self.taille,
                                             fill=couleur, outline="lightgray")

    def centre(self, ligne, colonne):
        """Centre d'une case en pixels."""
        return (colonne + 0.5) * self.taille, (ligne + 0.5) * self.taille

    def rafraichir(self):
        """Redessine tout ce qui peut changer à chaque tick."""
        self.canvas.delete("mobile")
        generales = self.simulation.infosGenerales()
        robots = self.simulation.infosRobots()
        feux = self.simulation.infosFeux()

        self.dessinerBase(generales["base"])
        self.dessinerFeux(feux)
        self.dessinerRobots(robots)
        self.afficherSuivi(generales, robots, feux)

    def dessinerBase(self, base):
        if base is not None:
            x, y = self.centre(base[0], base[1])
            r = self.taille * 0.45
            self.canvas.create_rectangle(x - r, y - r, x + r, y + r, fill="lightblue", tags="mobile")
            self.canvas.create_text(x, y, text="B", tags="mobile")

    def dessinerFeux(self, feux):
        for feu in feux:
            x, y = self.centre(feu["ligne"], feu["colonne"])
            r = self.taille * 0.45
            self.canvas.create_oval(x - r, y - r, x + r, y + r, fill="orangered", tags="mobile")
            self.canvas.create_text(x, y, text=f"{feu['id']}\n{feu['puissance']:.0f}",
                                    fill="white", font=("Arial", 8, "bold"), justify="center", tags="mobile")

    def dessinerRobots(self, robots):
        for i, robot in enumerate(robots):
            x, y = self.centre(robot["ligne"], robot["colonne"])
            if robot["etat"] == "A_BASE":
                x += (i % 3 - 1) * self.taille * 0.5  # évite de superposer les robots à la base
            couleur = COULEURS_ETAT[robot["etat"]]
            if robot["trajet"]:
                points = [(x, y)]
                for ligne, colonne in robot["trajet"]:
                    points.append(self.centre(ligne, colonne))
                self.canvas.create_line(points, fill=couleur, dash=(4, 2), tags="mobile")
            self.canvas.create_text(x, y - 5, text=robot["icone"], fill=couleur,
                                    font=("Arial", 16), tags="mobile")
            self.canvas.create_text(x, y + 11, text=robot["nom"], fill=couleur,
                                    font=("Arial", 8, "bold"), tags="mobile")

    def afficherSuivi(self, generales, robots, feux):
        self.texteEtat.config(text=f"{generales['etat']}   |   Temps simulé : {generales['temps']:.1f} s"
                                   f"   |   Feux actifs : {len(feux)}")

        self.tableau.delete(*self.tableau.get_children())
        for robot in robots:
            self.tableau.insert("", "end", values=(robot["nom"], robot["etat"], f"{robot['eau']} %", robot["cible"]))

        # Le journal n'est réécrit que s'il a changé
        if self.journal.size() != len(generales["journal"]):
            self.journal.delete(0, "end")
            for message in generales["journal"]:
                self.journal.insert("end", message)
            self.journal.see("end")
