import sys
import Chiffrement as chiffrement
import base_de_donnee as db
import generateur
import master_key


def demander_valeur(message):
    # Demande une valeur obligatoire 
    while True:
        valeur = input(message).strip()
        if valeur:
            return valeur
        print("Ce champ est obligatoire.")


def afficher_compte(compte):
    # Déchiffre et affiche un compte provenant de la base de données
    id_compte, service, identifiant, mot_de_passe_chiffre, note = compte
    try:
        mot_de_passe = chiffrement.dechiffrement(mot_de_passe_chiffre)
    except Exception:
        mot_de_passe = "[impossible à déchiffrer]"

    print("\n--------------------------")
    print(f"ID : {id_compte}")
    print(f"Service : {service}")
    print(f"Identifiant : {identifiant}")
    print(f"Mot de passe : {mot_de_passe}")
    if note:
        print(f"Note : {note}")
    print("--------------------------")


def ajouter_compte():
    # Chiffre et enregistre un nouveau compte
    service = demander_valeur("Nom du site ou de l'application : ")
    identifiant = demander_valeur("E-mail ou nom d'utilisateur : ")
    mot_de_passe = generateur.choisir()
    note = input("Note optionnelle : ").strip()
    db.ajout_comptedb(
        service, identifiant, chiffrement.chiffrement(mot_de_passe), note
    )
    print("Compte ajouté avec succès.")


def voir_comptes():
    # Affiche tous les comptes enregistrés
    comptes = db.voir_tous_comptes()
    if not comptes:
        print("Aucun mot de passe enregistré.")
        return
    for compte in comptes:
        afficher_compte(compte)


def rechercher_compte():
    # Recherche un compte par service ou identifiant
    recherche = demander_valeur("Service ou identifiant à rechercher : ")
    comptes = db.rechercher_compte_db(recherche)
    if not comptes:
        print("Aucun compte correspondant.")
        return
    for compte in comptes:
        afficher_compte(compte)


def generer_mot_de_passe():
    # Génère un mot de passe sans l'enregistrer
    while True:
        try:
            longueur = int(input("Longueur du mot de passe (minimum 4) : "))
            if longueur < 4:
                print("La longueur doit être d'au moins 4 caractères.")
                continue
            print(f"Mot de passe généré : {generateur.generate_mdp(longueur)}")
            return
        except ValueError:
            print("Veuillez saisir un nombre entier.")


def modifier_compte():
    """Modifie un compte choisi avec son numéro."""
    voir_comptes()
    try:
        numero = int(input("Numéro du compte à modifier : "))
    except ValueError:
        print("Le numéro doit être un nombre.")
        return

    compte = next((c for c in db.voir_tous_comptes() if c[0] == numero), None)
    if compte is None:
        print("Compte introuvable.")
        return

    service = input(f"Service [{compte[1]}] : ").strip() or compte[1]
    identifiant = input(f"Identifiant [{compte[2]}] : ").strip() or compte[2]
    nouveau_mdp = input("Nouveau mot de passe (vide pour conserver l'ancien) : ")
    note = input(f"Note [{compte[4] or ''}] : ").strip() or compte[4]

    if nouveau_mdp:
        secret_chiffre = chiffrement.chiffrement(nouveau_mdp)
    else:
        secret_chiffre = compte[3]

    db.modifier_comptedb(numero, service, identifiant, secret_chiffre, note)
    print("Compte modifié avec succès.")


def supprimer_compte():
    # Supprime un compte choisi après une confirmation
    voir_comptes()
    try:
        numero = int(input("Numéro du compte à supprimer : "))
    except ValueError:
        print("Le numéro doit être un nombre.")
        return

    compte = next((c for c in db.voir_tous_comptes() if c[0] == numero), None)
    if compte is None:
        print("Compte introuvable.")
        return

    confirmation = input(f"Supprimer le compte {compte[1]} ? (oui/non) : ")
    if confirmation.strip().lower() != "oui":
        print("Suppression annulée.")
        return

    db.supprimer_comptedb(numero)
    print("Compte supprimé avec succès.")


def menu():
    """Authentifie l'utilisateur puis lance le menu principal."""
    db.creation_tablesql_pour_lesmdp()
    if not master_key.verification_mdp_maitre():
        return

    actions = {
        "1": ajouter_compte,
        "2": voir_comptes,
        "3": rechercher_compte,
        "4": generer_mot_de_passe,
        "5": modifier_compte,
        "6": supprimer_compte,
    }

    while True:
        print("\n===  GESTIO - Gestionnaire de mots de passe ===")
        print("1. Ajouter un compte")
        print("2. Voir tous les comptes")
        print("3. Rechercher un compte")
        print("4. Générer un mot de passe")
        print("5. Modifier un compte")
        print("6. Supprimer un compte")
        print("7. Quitter")

        choix = input("Votre choix : ").strip()
        if choix == "7":
            print("À bientôt !")
            break

        action = actions.get(choix)
        if action:
            action()
        else:
            print("Choix invalide. Entrez un nombre de 1 à 7.")


if __name__ == "__main__":
    if "--cli" in sys.argv:
        menu()
    else:
        from interface_graphique import lancer_interface

        lancer_interface()
