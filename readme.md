# Simulateur de robots pompiers

Prototype en Python du mini-projet UML « Les robots pompiers ».

## Lancer le programme

Il faut Python 3.8 ou plus récent. Aucune bibliothèque n'est à installer : l'interface utilise `tkinter`, fourni avec Python (sous Linux, il faut parfois installer le paquet `python3-tk`).

```
python main.py
```

Le programme s'ouvre sur un exemple prêt à lancer : deux robots et deux feux.

## Utilisation

1. **Charger carte...** : choisir une image du dossier `cartes`. Le scénario repart de zéro.
2. **Placer la base**, puis cliquer sur la carte.
3. Remplir le profil du robot, puis **Ajouter le robot**. Il part de la base.
4. **Ajouter un feu**, puis cliquer sur la carte.
5. **Lancer / Reprendre**, **Arrêter**, **Réinitialiser**, et choisir la cadence (1x, 2x, 5x).

Le scénario se modifie seulement quand la simulation est à l'arrêt. Les erreurs s'affichent en rouge sous la carte.

Couleur des robots : bleu = à la base, orange = en route, rouge = extinction, vert = retour à la base.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `main.py` | Crée la simulation et le dashboard |
| `dashboard.py` | Interface graphique uniquement |
| `simulation.py` | Scénario, états de la simulation, traitement d'un tick |
| `horloge.py` | Ticks et cadence |
| `manager.py` | Répartition des feux entre les robots |
| `robot.py` | `Robot` (machine à états, Dijkstra) et ses trois types |
| `mission.py` | Affectation d'un robot à un feu |
| `incendie.py` | Feu et sa puissance |
| `carte.py` | Lecture de l'image et cases voisines |
| `position.py` | Ligne et colonne |

### Séparation entre le dashboard et les classes

- Le dashboard ne contient aucune règle de la simulation. Il appelle seulement des fonctions de `Simulation` et de `Horloge`.
- Pour agir, il appelle par exemple `ajouterFeu()`, `demarrer()` ou `modifierCadence()`.
- Pour afficher, il lit `infosGenerales()`, `infosCarte()`, `infosRobots()` et `infosFeux()`.
- Les autres classes n'utilisent ni `tkinter` ni le dashboard. La simulation peut donc fonctionner sans interface.

## Fonctionnement

À chaque tick :

1. le manager propose les feux libres aux robots ;
2. les robots occupés ou sans eau refusent, les autres renvoient le coût de leur plus court chemin ;
3. chaque feu est donné au robot libre le plus proche ;
4. chaque robot évolue selon son état : `A_BASE`, `EN_ROUTE`, `EXTINCTION` ou `RETOUR_BASE`.

Un litre d'eau retire un point de puissance au feu. Un robot vide libère sa mission et rentre remplir son réservoir. La simulation se termine quand tous les feux sont éteints.

La carte est une image PGM au format texte (P2) : clair = facile, foncé = difficile, noir (0) = obstacle.

## Couverture de la spécification

Réalisé : lecture de la carte, base unique, trois types de robots, profil du robot (nom, type, vitesse, eau, débit, icône), protocole manager/robots, plus court chemin, retour à la base avec nouvelle mission possible, visualisation, arrêt, reprise, réinitialisation et cadence.

Non réalisé ou simplifié :

- un seul robot à la fois par feu (le sujet permet d'en affecter plusieurs) ;
- seul le format d'image PGM texte est lu ;
- les feux ne se propagent pas ;
- plusieurs robots peuvent se trouver sur la même case ;
- un robot contourne les feux, mais peut en traverser un s'il n'existe aucun autre passage ;

