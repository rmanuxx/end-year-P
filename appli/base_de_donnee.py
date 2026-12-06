import sqlite3
from pathlib import Path

# La base se trouve toujours dans le même dossier que ce fichier Python.
DATA = Path(__file__).resolve().parent / "coffre.db"

def creation_tablesql_pour_lesmdp():
    connexion = sqlite3.connect(DATA)
    #connect va creer le fichier si il n existe pas deja
    #et connecter la base de donnée
    control=connexion.cursor()
    #cursor permet d executer des commandes sqlite

    control.execute("""
    CREATE TABLE IF NOT EXISTS mdp_utilisitateur(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    Service TEXT NOT NULL,
    identifiant TEXT NOT NULL,
    mot_de_passe TEXT NOT NULL,
    note TEXT
    )
    """)
    #NOT NULL pour dire que ce sont des donnée obligatoires 
    #on a creer une table et un colone pour tout
    #autoincrement simplement pour  numeroté

    connexion.commit()
    #va valider et sauvegarder 
    connexion.close()
    #fermeture et deconnexion de la base de donnée

def ajout_comptedb(Service,identifiant,mot_de_passe,note=""):
    creation_tablesql_pour_lesmdp()
    connexion=sqlite3.connect(DATA)
    control =connexion.cursor()

    control.execute("""INSERT INTO
 mdp_utilisitateur(Service,identifiant,mot_de_passe,note)
 VALUES(?,?,?,?)""",(Service,identifiant,mot_de_passe,note))

    connexion.commit()
    connexion.close()


def voir_tous_comptes():
    creation_tablesql_pour_lesmdp()

    connexion=sqlite3.connect(DATA)
    
    control = connexion.cursor()

    control.execute("""
    SELECT id,Service,identifiant,mot_de_passe,note
    FROM mdp_utilisitateur""")

    comptes= control.fetchall()
    connexion.close()
    return comptes

    
def rechercher_compte_db(recherche):
    creation_tablesql_pour_lesmdp()

    connexion = sqlite3.connect(DATA)
    curseur = connexion.cursor()

    recherche = "%" + recherche + "%"

    curseur.execute("""
        SELECT id, Service, identifiant, mot_de_passe, note
        FROM mdp_utilisitateur
        WHERE Service LIKE ? OR identifiant LIKE ?
    """, (recherche, recherche))

    comptes = curseur.fetchall()

    connexion.close()
    return comptes


def modifier_comptedb(numero, service, identifiant, mot_de_passe, note=""):
    """Modifie le compte qui possède le numéro donné."""
    creation_tablesql_pour_lesmdp()
    connexion = sqlite3.connect(DATA)
    curseur = connexion.cursor()
    curseur.execute("""
        UPDATE mdp_utilisitateur
        SET Service = ?, identifiant = ?, mot_de_passe = ?, note = ?
        WHERE id = ?
    """, (service, identifiant, mot_de_passe, note, numero))
    connexion.commit()
    connexion.close()


def supprimer_comptedb(numero):
    """Supprime le compte qui possède le numéro donné."""
    creation_tablesql_pour_lesmdp()
    connexion = sqlite3.connect(DATA)
    curseur = connexion.cursor()
    curseur.execute("DELETE FROM mdp_utilisitateur WHERE id = ?", (numero,))
    connexion.commit()
    connexion.close()


def remplacer_tous_comptes(comptes):
    """Remplace le contenu de la base lors d'une restauration."""
    creation_tablesql_pour_lesmdp()
    connexion = sqlite3.connect(DATA)
    curseur = connexion.cursor()
    curseur.execute("DELETE FROM mdp_utilisitateur")
    curseur.executemany("""
        INSERT INTO mdp_utilisitateur
        (id, Service, identifiant, mot_de_passe, note)
        VALUES (?, ?, ?, ?, ?)
    """, comptes)
    connexion.commit()
    connexion.close()

