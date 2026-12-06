# Gestio

Gestio est un petit gestionnaire de mots de passe développé en Python dans le cadre de mon projet de fin d’année.

L’objectif du projet est de pouvoir enregistrer ses identifiants dans un coffre-fort local, puis de les retrouver facilement grâce à une interface graphique simple.

## Fonctionnalités

- Création et vérification d’un mot de passe maître.
- Ajout d’un compte avec un service, un identifiant, un mot de passe et une note.
- Chiffrement des mots de passe avant leur enregistrement.
- Affichage et masquage des mots de passe.
- Recherche par service ou par identifiant.
- Copie d’un mot de passe dans le presse-papiers.
- Génération de mots de passe aléatoires.
- Verrouillage automatique après cinq minutes d’inactivité.
- Nettoyage du presse-papiers après trente secondes.
- Sauvegarde et restauration dans un fichier `.gestio` chiffré.
- Utilisation avec une interface graphique ou dans le terminal.

## Technologies utilisées

- Python pour le fonctionnement général.
- PySide6 pour l’interface graphique.
- SQLite pour la base de données locale.
- Fernet, fourni par `cryptography`, pour le chiffrement.
- `hashlib` pour créer l’empreinte du mot de passe maître.

## Installation

Ouvrir un terminal dans le dossier principal du projet, puis créer un environnement virtuel :

```powershell
py -m venv .venv
```

Activer l’environnement :

```powershell
.\.venv\Scripts\Activate.ps1
```

Installer les dépendances :

```powershell
python -m pip install -r requirements.txt
```

## Lancement

Pour démarrer l’interface graphique :

```powershell
python .\appli\main.py
```

Pour utiliser le menu dans le terminal :

```powershell
python .\appli\main.py --cli
```

Lors du premier lancement, le programme demande de créer un mot de passe maître. Il faudra ensuite utiliser ce même mot de passe pour déverrouiller le coffre.

## Organisation du projet

```text
appli/
├── main.py                 Point de départ du programme
├── interface_graphique.py Interface réalisée avec PySide6
├── base_de_donnee.py      Lecture et écriture dans SQLite
├── Chiffrement.py         Chiffrement et déchiffrement
├── generateur.py          Génération des mots de passe
├── master_key.py          Gestion du mot de passe maître
├── coffre.db              Base créée automatiquement
├── sel_chiffrement.bin    Sel créé automatiquement
├── maitre.txt             Empreinte du mot de passe maître
└── explications/          Explications détaillées du code
```

## Fonctionnement général

Quand un compte est ajouté, son mot de passe passe d’abord dans la fonction de chiffrement. Seule la version chiffrée est enregistrée dans `coffre.db`.

Lorsque l’utilisateur souhaite afficher ou copier ce mot de passe, le programme dérive temporairement la clé avec le mot de passe maître et `sel_chiffrement.bin`, puis déchiffre la donnée lue dans la base.

Le mot de passe maître n’est pas enregistré directement. Une empreinte PBKDF2 avec un sel unique est enregistrée dans `maitre.txt`. La clé Fernet est dérivée du mot de passe maître et d’un second sel local.

## Tests

Depuis le dossier `appli`, les tests peuvent être lancés avec :

```powershell
python -m unittest discover -s tests
```

## Fichiers importants

Les fichiers suivants contiennent des données sensibles :

- `coffre.db`
- `maitre.txt`
- `sel_chiffrement.bin`

Il ne faut pas partager ces fichiers.
