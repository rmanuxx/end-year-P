import base64
import hashlib
import secrets
from pathlib import Path

from cryptography.fernet import Fernet

import master_key

DOSSIER = Path(__file__).resolve().parent
FICHIER_SEL = DOSSIER / "sel_chiffrement.bin"
ITERATIONS = 600_000


def charger_sel():
    # Crée un sel unique ou relit celui du coffre
    if not FICHIER_SEL.exists():
        FICHIER_SEL.write_bytes(secrets.token_bytes(16))
    return FICHIER_SEL.read_bytes()


def charger_fernet():
    # Dérive la clé Fernet depuis le mot de passe maître et le sel
    mot_de_passe = master_key.MOT_DE_PASSE_SESSION
    if mot_de_passe is None:
        raise ValueError("Le coffre doit être déverrouillé.")
    return creer_fernet(mot_de_passe, charger_sel())


def creer_fernet(mot_de_passe, sel):
    # Fabrique une machine Fernet avec un mot de passe et un sel
    cle = hashlib.pbkdf2_hmac(
        "sha256", mot_de_passe.encode(), sel, ITERATIONS, dklen=32
    )
    return Fernet(base64.urlsafe_b64encode(cle))


def chiffrement(texte):
    # Chiffre un texte avec la clé dérivée
    return charger_fernet().encrypt(texte.encode()).decode()


def dechiffrement(texte_chiffre):
    # Déchiffre un texte avec la clé dérivée actuelle
    return charger_fernet().decrypt(texte_chiffre.encode()).decode()


def chiffrer_sauvegarde(texte):
    # Chiffre une sauvegarde avec un nouveau sel transportable
    if master_key.MOT_DE_PASSE_SESSION is None:
        raise ValueError("Le coffre doit être déverrouillé.")
    sel = secrets.token_bytes(16)
    machine = creer_fernet(master_key.MOT_DE_PASSE_SESSION, sel)
    contenu = machine.encrypt(texte.encode()).decode()
    return "GESTIO1$" + base64.urlsafe_b64encode(sel).decode() + "$" + contenu


def dechiffrer_sauvegarde(sauvegarde):
    # Déchiffre une sauvegarde avec son sel et le mot de passe de session."""
    version, sel_texte, contenu = sauvegarde.strip().split("$", 2)
    if version != "GESTIO1" or master_key.MOT_DE_PASSE_SESSION is None:
        raise ValueError("Sauvegarde invalide.")
    sel = base64.urlsafe_b64decode(sel_texte.encode())
    machine = creer_fernet(master_key.MOT_DE_PASSE_SESSION, sel)
    return machine.decrypt(contenu.encode()).decode()
