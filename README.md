# Super Jump

Petit jeu de plateforme inspiré des jeux de course au saut classiques, réalisé avec Python et Pygame.

## Structure

```text
main.py                  Point d'entrée
super_jump/
  __init__.py
  __main__.py            Module entry point
  branding.py           Icône du jeu
  game.py                Boucle de jeu et écran
  entities.py            Joueur, ennemis, pièces et bonus
  levels.py              Définition des niveaux
  audio.py               Effets et musique générés
  scoreboard.py          Historique persistant des parties
  config.py              Dimensions et couleurs
requirements.txt         Dépendances
tests/
  test_game.py           Tests de collisions et de menu
  test_scoreboard.py     Tests de sauvegarde du tableau des scores
```

## Commandes

- `Flèches` ou `WASD` : se déplacer
- `Espace` ou `Flèche haut` : sauter
- `Entrée` : lancer ou rejouer
- `Échap` : revenir au menu pendant la partie
- `Échap` dans le menu : quitter

Dans le menu, le bouton **TOUCHES** ou la touche `H` affiche l'aide.
Le bouton **SCORES** ou la touche `S` ouvre l'historique des parties terminées ; les flèches permettent de le parcourir.

## Niveaux et bonus

Le jeu contient cinq niveaux :

- Prairie du matin
- Canyon rouge
- Tour des nuages
- Forges brûlantes
- Champ de mines

Ennemis disponibles : marcheurs, sauteurs et créatures volantes.
Le dernier niveau remplace les ennemis sauteurs par des mines posées sur certaines plateformes. Ses plateformes plus étroites surplombent une lave mortelle : tomber dedans déclenche immédiatement le game over.

Les niveaux contiennent des pièces, des ennemis et un drapeau d’arrivée. Les bonus sont espacés des pièces, et le niveau final n’en contient pas.
Bonus disponibles : cœur pour gagner une vie, éclair pour accélérer, étoile pour devenir invincible temporairement.

Le chronomètre mesure le temps total de jeu. Terminer en moins de 25 secondes rapporte 1 000 points bonus, en moins de 50 secondes 500 points, et en moins de 1 min 30 s 250 points.

La musique de jeu accompagne le menu et tous les niveaux. Une mélodie distincte joue lors d'une victoire ou d'un game over.
Les effets sonores originaux signalent aussi les ennemis éliminés et les dégâts reçus.
Le tableau conserve pour chaque partie son score, son temps, son résultat et son niveau d'arrivée ou de défaite dans le dossier de données utilisateur.

## Lancement

Avec l'environnement Conda configuré :

```bash
conda activate mario
python main.py
```

Le jeu peut aussi se lancer comme module :

```bash
python -m super_jump
```

Avec un autre environnement Python compatible :

```bash
python -m pip install pygame
python main.py
```

Les fichiers temporaires Python (`__pycache__`, `.pyc`) sont ignorés par Git.
