# GESTIO — Mon coffre-fort en Python

Un mot de passe maître pour ouvrir le coffre. Une interface pour retrouver ses comptes. Et du Python derrière pour comprendre comment tout fonctionne.

**GESTIO** est mon projet de fin d’année : un gestionnaire de mots de passe local, avec une interface graphique et un mode terminal. J’y réunis la gestion des données, le chiffrement et la création d’une application utilisable.

## Ce qu’on peut faire

- Ajouter, modifier et supprimer un compte.
- Enregistrer un service, un identifiant, un mot de passe et une note.
- Rechercher un compte par service ou par identifiant.
- Générer des mots de passe avec des minuscules, majuscules, chiffres et symboles.
- Chiffrer les mots de passe avant de les enregistrer.

L’interface graphique permet aussi de :

- Afficher ou masquer les mots de passe.
- Copier un mot de passe, avec effacement du presse-papiers après 30 secondes s’il contient toujours ce mot de passe.
- Verrouiller le coffre manuellement ou après 5 minutes sans clic, frappe ou défilement dans l’application.
- Créer une sauvegarde chiffrée au format `.gestio` et la restaurer.

## Technologies utilisées

| Outil | Son rôle |
|---|---|
| Python | Logique de l’application |
| PySide6 | Fenêtres, formulaires et tableau des comptes |
| SQLite | Stockage local des comptes |
| `cryptography` / Fernet | Chiffrement et déchiffrement |
| `hashlib` / PBKDF2-HMAC-SHA256 | Empreinte du mot de passe maître et dérivation de clé |
| `secrets` | Génération aléatoire des mots de passe et des sels |
| `unittest` | Tests des principaux modules |

## Installer le projet

Les commandes suivantes sont prévues pour **Windows avec PowerShell**, depuis un ordinateur disposant de Python 3 et de Git.

### 1. Récupérer le dépôt

```powershell
git clone https://github.com/rmanuxx/end-year-P.git
cd end-year-P
```

### 2. Créer un environnement Python

```powershell
python -m venv .venv
```

### 3. Installer les dépendances

```powershell
.\.venv\Scripts\python.exe -m pip install PySide6 cryptography
```

SQLite et les autres modules utilisés font partie de la bibliothèque standard de Python. Il n’est pas nécessaire d’installer un serveur de base de données.

## Lancer GESTIO

### Avec l’interface graphique

Depuis la racine du dépôt :

```powershell
.\.venv\Scripts\python.exe appli\main.py
```

### Dans le terminal

```powershell
.\.venv\Scripts\python.exe appli\main.py --cli
```

La version décrite ici est celle du dossier **`appli/`**. C’est son fichier `main.py` qu’il faut lancer.

## Première utilisation

1. Créer et confirmer un mot de passe maître si aucun n’est encore configuré.
2. Ouvrir le coffre avec ce mot de passe.
3. Ajouter un compte en renseignant le service, l’identifiant et le mot de passe.
4. Retrouver le compte grâce à la recherche.
5. Dans l’interface graphique, utiliser **Sauvegarder** pour exporter le coffre.

Le programme ne propose pas de récupération du mot de passe maître oublié.

## Comment ça fonctionne ?

### Ouvrir le coffre

Le mot de passe maître n’est pas écrit en clair dans `maitre.txt`. Le programme y conserve une empreinte calculée avec PBKDF2-HMAC-SHA256, un sel aléatoire et 600 000 itérations.

Un **sel** est une valeur aléatoire ajoutée au calcul pour que deux mots de passe identiques ne produisent pas systématiquement la même empreinte.

```text
Mot de passe maître saisi
            |
            v
Calcul de son empreinte
            |
            v
Comparaison avec l’empreinte enregistrée
            |
      +-----+-----+
      |           |
   Correct     Incorrect
      |           |
      v           v
Ouvrir le     Refuser
  coffre      l’accès
```

Le mot de passe maître est conservé en mémoire pendant la session. Le verrouillage de l’interface supprime la référence de session utilisée par l’application.

### Enregistrer un mot de passe

Une clé Fernet est dérivée du mot de passe maître et d’un second sel, stocké dans `sel_chiffrement.bin`.

```text
Mot de passe maître + sel de chiffrement
                    |
                    v
           Dérivation de la clé
                    |
                    v
Mot de passe du compte --> Chiffrement Fernet
                                  |
                                  v
                       Mot de passe chiffré
                                  |
                                  v
                         Base SQLite locale
```

Pour afficher ou copier le mot de passe, l’application effectue le chemin inverse : elle lit la valeur chiffrée puis la déchiffre avec la clé dérivée.

**Dans la base SQLite, seuls les mots de passe des comptes sont chiffrés.** Les services, identifiants et notes restent lisibles. La sauvegarde `.gestio`, elle, chiffre l’ensemble des comptes exportés.

## Sauvegarder et restaurer

Le bouton **Sauvegarder** produit un fichier `.gestio` contenant les comptes chiffrés et le sel nécessaire à la dérivation de sa clé.

Pour le restaurer, ouvrir un coffre avec **le même mot de passe maître que celui utilisé lors de l’export**, puis choisir **Restaurer**.

> La restauration remplace les comptes présents dans le coffre après confirmation. Elle ne fusionne pas les deux listes.

## Organisation du code

```text
end-year-P/
|-- README.md
|-- appli/
|   |-- main.py                  Démarrage et menu terminal
|   |-- interface_graphique.py   Interface PySide6
|   |-- master_key.py            Authentification et session
|   |-- Chiffrement.py           Chiffrement et sauvegardes
|   |-- base_de_donnee.py        Opérations SQLite
|   |-- generateur.py            Génération et évaluation simple
|   |-- tests/                  Tests automatisés
|   |-- explications/           Notes sur le code
|   `-- README.md
`-- Autres scripts Python à la racine
```

Le coffre utilise trois fichiers locaux dans `appli/` :

| Fichier | Contenu |
|---|---|
| `coffre.db` | Comptes et mots de passe chiffrés |
| `maitre.txt` | Empreinte du mot de passe maître |
| `sel_chiffrement.bin` | Sel nécessaire à la dérivation de la clé du coffre |

La base est créée si elle n’existe pas. Les autres fichiers sont créés lors de la configuration du mot de passe maître et du premier usage du chiffrement.

**Le dépôt contient déjà un fichier `appli/coffre.db`.** Il ne faut pas supposer que le clonage fournit un coffre vierge. Pour un essai neuf, mettre cette base de côté avant de lancer l’application ; ne pas supprimer les fichiers d’un coffre que l’on souhaite conserver.

Ces fichiers locaux et les sauvegardes personnelles ne doivent pas être publiés avec le code. Pour conserver un coffre local existant, garder ensemble la base, l’empreinte et le sel de chiffrement.
NOTE IMPORTANTE NE JAMAIS SUPPRIMER sel_chiffrement.bin OU sel.sel qui sera générer au premier lancement au risque de ne plus pouvoir déchiffrer les données ce sont des données uniques chacun d eux est générer aléatoirement 


## Lancer les tests

Depuis la racine du projet :

```powershell
cd appli
..\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Les tests présents couvrent notamment :

- La longueur et les catégories de caractères des mots de passe générés.
- L’ajout, la modification et la suppression d’un compte.
- La vérification du mot de passe maître.
- Le chiffrement et le déchiffrement.
- Le déchiffrement d’une sauvegarde avec son sel embarqué.

## Ce que ce projet me permet de travailler

- Découper une application en plusieurs modules.
- Manipuler une base SQLite avec des requêtes paramétrées.
- Relier les boutons d’une interface aux fonctions Python.
- Comprendre la différence entre hachage et chiffrement.
- Gérer une session, des fichiers et des sauvegardes.
- Écrire des tests pour vérifier les fonctions principales.

GESTIO reste un projet pédagogique en évolution. La présence de chiffrement et de tests ne constitue pas un audit de sécurité ; utiliser des comptes de démonstration pour découvrir le projet.

---

Projet de fin d’année de [rmanuxx](https://github.com/rmanuxx).
