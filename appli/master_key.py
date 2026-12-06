import hashlib
import hmac
import secrets
from pathlib import Path

MAITREEEEE = Path(__file__).resolve().parent / "maitre.txt"
ITERATIONS = 600_000
MOT_DE_PASSE_SESSION = None


def hachage_mot_de_passe_maitre(mot_de_passe):
    # Ancien hachage conservé pour ouvrir les anciens coffres
    return hashlib.sha256(mot_de_passe.encode()).hexdigest()


def creer_empreinte(mot_de_passe):
    # Crée une empreinte PBKDF2 avec un sel unique
    sel = secrets.token_bytes(16)
    empreinte = hashlib.pbkdf2_hmac(
        "sha256", mot_de_passe.encode(), sel, ITERATIONS
    )
    return f"pbkdf2_sha256${ITERATIONS}${sel.hex()}${empreinte.hex()}"


def enregistrer_mdp_maitre(mot_de_passe):
    # Enregistre l'empreinte sécurisée et ouvre la session
    global MOT_DE_PASSE_SESSION
    MAITREEEEE.write_text(creer_empreinte(mot_de_passe), encoding="utf-8")
    MOT_DE_PASSE_SESSION = mot_de_passe


def verifier_empreinte(mot_de_passe):
    # Vérifie une empreinte PBKDF2 ou une ancienne empreinte SHA-256
    global MOT_DE_PASSE_SESSION
    contenu = MAITREEEEE.read_text(encoding="utf-8").strip()

    if contenu.startswith("pbkdf2_sha256$"):
        try:
            _, iterations, sel_hex, empreinte_attendue = contenu.split("$")
            empreinte = hashlib.pbkdf2_hmac( "sha256", mot_de_passe.encode(), bytes.fromhex(sel_hex), int(iterations)).hex()
            correcte = hmac.compare_digest(empreinte, empreinte_attendue)
        except (ValueError, TypeError):
            correcte = False
    else:
        correcte = hmac.compare_digest(  hachage_mot_de_passe_maitre(mot_de_passe), contenu )
        if correcte:
            enregistrer_mdp_maitre(mot_de_passe)

    if correcte:
        MOT_DE_PASSE_SESSION = mot_de_passe
    return correcte


def fermer_session():
    # Oublie le mot de passe maître quand le coffre est verrouillé
    global MOT_DE_PASSE_SESSION
    MOT_DE_PASSE_SESSION = None


def creation_mdp_maitre():
    # Demande la création du mot de passe maître dans le terminal
    if MAITREEEEE.exists():
        return
    while True:
        mdp1 = input("Entrez un mot de passe maître : ")
        mdp2 = input("Confirmez le mot de passe maître : ")
        if not mdp1 or not mdp2:
            print("Veuillez remplir les deux champs.")
        elif mdp1 != mdp2:
            print("Les mots de passe ne correspondent pas.")
        else:
            enregistrer_mdp_maitre(mdp1)
            print("Mot de passe maître configuré avec succès.")
            return


def verification_mdp_maitre():
    #Donne trois essais pour ouvrir le coffre dans le terminal
    creation_mdp_maitre()
    if MOT_DE_PASSE_SESSION is not None:
        return True
    for _ in range(3):
        mdp = input("Entrez le mot de passe maître : ")
        if verifier_empreinte(mdp):
            print("Accès autorisé.")
            return True
        print("Mot de passe incorrect.")
    print("Trop de tentatives. Accès refusé.")
    return False
