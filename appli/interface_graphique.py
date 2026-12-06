import json
import sys
from pathlib import Path
from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QDialog, QFileDialog, QFormLayout, QFrame,
    QHeaderView, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QSpinBox, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
import Chiffrement as chiffrement
import base_de_donnee as db
import generateur
import master_key
class GestioApp(QMainWindow):
    #Cette classe vas servir de moule pour les futur fenetres 
    def __init__(self):# on commence ici
        super().__init__()
        self.setWindowTitle("Gestio - Coffre-fort")  # Donne un titre à la fenêtre.
        self.resize(1050, 650)  # Donne une largeur et une hauteur à la fenêtre.
        self.comptes = [] # la liste des mdp chiffrée
        self.secrets_visibles = False #pour mettre les points points 
        self.timer_inactivite = QTimer(self)
        self.timer_inactivite.setInterval(5 * 60 * 1000)  # 5 minutes en milliseconde
        self.timer_inactivite.timeout.connect(self.verrouiller)#vas verouiller le coffre si l utilisateur est inactif 
        QApplication.instance().installEventFilter(self)
        db.creation_tablesql_pour_lesmdp()
        self.afficher_connexion()

    def eventFilter(self, objet, evenement):
        # Remet le compteur à zéro lors d'un clic ou d'une touche
        activites = (
            QEvent.Type.KeyPress,
            QEvent.Type.MouseButtonPress,
            QEvent.Type.Wheel,
        )
        if self.timer_inactivite.isActive() and evenement.type() in activites:
            self.timer_inactivite.start()
        return super().eventFilter(objet, evenement)
    def effacer_page(self):
        # Efface l'ancienne page avant d'en afficher une autre
        ancienne_page = self.centralWidget()
        if ancienne_page:
            ancienne_page.deleteLater()  # deleteLater sert à supprimer un élément.
    def afficher_connexion(self):
        # Affiche la page qui demande le mot de passe maître
        self.effacer_page()
        page = QWidget()
        page.setStyleSheet("""
            QWidget { background-color: #121212; color: #e8eaed; }
            QFrame { background-color: #1f1f1f; border: 1px solid #3c4043;
                     border-radius: 12px; }
            QLabel { border: none; }
            QLineEdit { background-color: #1f1f1f; color: white;
                        border: 1px solid #8e918f; border-radius: 4px;
                        padding: 12px; }
            QLineEdit:focus { border: 2px solid #8ab4f8; }
            QPushButton { background-color: #8ab4f8; color: #202124;
                          border: none; border-radius: 18px; padding: 9px 22px;
                          font-weight: bold; }
            QPushButton:hover { background-color: #aecbfa; }
        """) # la feuille de style de la page de connexion 

        layout_page = QVBoxLayout(page)
        carte = QFrame()
        carte.setFixedWidth(430)
        layout = QVBoxLayout(carte)
        layout.setContentsMargins(38, 32, 38, 32)
        layout.setSpacing(10)

        logo = QLabel("◆")
        logo.setStyleSheet("color: #8ab4f8; font-size: 26px; font-weight: bold;")
        logo.setAlignment(Qt.AlignCenter)
        layout.addWidget(logo)

        titre = QLabel("GESTIO")
        titre.setStyleSheet("font-size: 24px; font-weight: bold;")
        titre.setAlignment(Qt.AlignCenter)
        layout.addWidget(titre)

        self.nouveau = not master_key.MAITREEEEE.exists()
        texte = "Créez votre mot de passe maître" if self.nouveau else "Connectez-vous à votre coffre-fort"
        sous_titre = QLabel(texte)
        sous_titre.setAlignment(Qt.AlignCenter)
        layout.addWidget(sous_titre)
        layout.addSpacing(14)

        self.champ_maitre = QLineEdit()
        self.champ_maitre.setPlaceholderText(" entrez le mot de passe ")
        self.champ_maitre.setEchoMode(QLineEdit.Password)  # Cache le texte avec des points.
        layout.addWidget(self.champ_maitre)  # addWidget ajoute un élément à la page.

        if self.nouveau:
            self.champ_confirmation = QLineEdit()
            self.champ_confirmation.setPlaceholderText("Confirmez le mot de passe")
            self.champ_confirmation.setEchoMode(QLineEdit.Password)
            layout.addWidget(self.champ_confirmation)

        layout.addSpacing(8)
        bouton = QPushButton("Valider")
        bouton.clicked.connect(self.verifier_connexion)
        # connect sert à lancer une fonction quand on clique sur le bouton.
        ligne_bouton = QHBoxLayout()
        ligne_bouton.addStretch()
        ligne_bouton.addWidget(bouton)
        layout.addLayout(ligne_bouton)

        layout_page.addStretch()
        layout_page.addWidget(carte, alignment=Qt.AlignCenter)
        layout_page.addStretch()
        self.setCentralWidget(page)  # Affiche la page au centre de la fenêtre.
    def verifier_connexion(self):
        # Vérifie si le mot de passe maître est correct
        mot_de_passe = self.champ_maitre.text()  # text sert à lire ce qui est écrit.
        if not mot_de_passe:
            QMessageBox.warning(self, "Erreur", "Entrez un mot de passe.")
            return  # return arrête immédiatement la fonction.
        if self.nouveau:
            if mot_de_passe != self.champ_confirmation.text():
                QMessageBox.warning(self, "Erreur", "Les mots de passe sont différents.")
                return
            master_key.enregistrer_mdp_maitre(mot_de_passe)
        else:
            if not master_key.verifier_empreinte(mot_de_passe):
                QMessageBox.warning(self, "Erreur", "Mot de passe incorrect.")
                return
        self.timer_inactivite.start()
        self.afficher_coffre()


    def verrouiller(self):
        # Ferme la session et retourne à la page de connexion
        self.timer_inactivite.stop()
        master_key.fermer_session()
        QApplication.clipboard().clear()
        self.comptes = []
        self.afficher_connexion()
    def afficher_coffre(self):
        # Affiche les boutons et le tableau contenant les comptes
        self.effacer_page()
        page = QWidget()
        page.setStyleSheet("""
            QWidget { background-color: #121212; color: #e8eaed; }
            QLabel#titreCoffre { font-size: 26px; font-weight: bold; }
            QLabel#texteSecondaire { color: #9aa0a6; }
            QLineEdit { background-color: #1f1f1f; color: white; border: 1px solid #5f6368; border-radius: 7px; padding: 9px; }
            QLineEdit:focus { border: 2px solid #8ab4f8; }
            QPushButton { background-color: #303134; color: #e8eaed; border: 1px solid #5f6368; border-radius: 7px; padding: 8px 13px; }
            QPushButton:hover { background-color: #3c4043; }
            QPushButton:disabled { color: #777; background-color: #202124; }
            QPushButton#principal { background-color: #8ab4f8; color: #202124; border: none; font-weight: bold; }
            QPushButton#danger { color: #f28b82; border-color: #8c4843; }
            QTableWidget { background-color: #1f1f1f; color: #e8eaed; border: 1px solid #3c4043; border-radius: 8px; gridline-color: #3c4043; selection-background-color: #394457; }
            QHeaderView::section { background-color: #292a2d; color: #bdc1c6; border: none; padding: 10px; font-weight: bold; }
        """)
        #C est l equivalent du css
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)
        entete = QHBoxLayout()
        titres = QVBoxLayout()
        titre = QLabel("Mon coffre-fort")
        titre.setObjectName("titreCoffre")
        sous_titre = QLabel("Gérez vos comptes enregistrés en toute simplicité.")
        sous_titre.setObjectName("texteSecondaire")
        titres.addWidget(titre)
        titres.addWidget(sous_titre)
        entete.addLayout(titres)
        entete.addStretch()
        bouton_verrouiller = QPushButton("Verrouiller")
        bouton_verrouiller.clicked.connect(self.verrouiller)
        entete.addWidget(bouton_verrouiller)
        layout.addLayout(entete)
        ligne = QHBoxLayout()
        self.recherche = QLineEdit()
        self.recherche.setPlaceholderText("Rechercher un service ou un identifiant...")
        self.recherche.setClearButtonEnabled(True)
        self.recherche.textChanged.connect(self.rechercher)
        ligne.addWidget(self.recherche)
        bouton_ajouter = QPushButton("+ Ajouter un compte")
        bouton_ajouter.setObjectName("principal")
        bouton_ajouter.clicked.connect(self.ajouter_compte)
        ligne.addWidget(bouton_ajouter)
        layout.addLayout(ligne)
        actions = QHBoxLayout()
        indication = QLabel("Sélectionnez un compte pour agir :")
        indication.setObjectName("texte Secondaire")
        actions.addWidget(indication)
        self.bouton_modifier = QPushButton("Modifier")
        self.bouton_modifier.clicked.connect(self.modifier_compte)
        actions.addWidget(self.bouton_modifier)
        self.bouton_copier = QPushButton("Copier le mot de passe")
        self.bouton_copier.clicked.connect(self.copier_secret)
        actions.addWidget(self.bouton_copier)
        self.bouton_supprimer = QPushButton("Supprimer")
        self.bouton_supprimer.setObjectName("danger")
        self.bouton_supprimer.clicked.connect(self.supprimer_compte)
        actions.addWidget(self.bouton_supprimer)
        actions.addStretch()
        layout.addLayout(actions)
        self.tableau = QTableWidget(0, 5)
        self.tableau.setHorizontalHeaderLabels(
            ["Service", "Identifiant", "Mot de passe", "Note", "ID"]
        )
        self.tableau.setColumnHidden(4, True)
        self.tableau.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tableau.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tableau.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tableau.verticalHeader().setVisible(False)
        self.tableau.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tableau.itemSelectionChanged.connect(self.actualiser_actions)
        self.tableau.doubleClicked.connect(self.copier_secret)
        layout.addWidget(self.tableau)
        pied = QHBoxLayout()
        self.compteur = QLabel()
        self.compteur.setObjectName("texte Secondaire")
        pied.addWidget(self.compteur)
        pied.addStretch()
        for texte, fonction in [("Afficher / Masquer", self.changer_visibilite), ("Générateur", self.generer_secret), ("Sauvegarder", self.sauvegarder), ("Restaurer", self.restaurer)]:
            bouton = QPushButton(texte)
            bouton.clicked.connect(fonction)
            pied.addWidget(bouton)
        layout.addLayout(pied)
        self.setCentralWidget(page)
        self.actualiser_actions()
        self.charger_comptes()

    def actualiser_actions(self):
        # Active les actions seulement lorsqu'un compte est sélectionné.
        compte_selectionne = self.tableau.currentRow() >= 0
        self.bouton_modifier.setEnabled(compte_selectionne)
        self.bouton_copier.setEnabled(compte_selectionne)
        self.bouton_supprimer.setEnabled(compte_selectionne)
    def charger_comptes(self):
        #Demande à la base de données de donner tous les comptes
        self.remplir_tableau(db.voir_tous_comptes())
    def rechercher(self, texte):
        # Cherche les comptes qui contiennent le texte tapé.
        if texte.strip():  # strip enlève les espaces au début et à la fin.
            resultats = db.rechercher_compte_db(texte)
        else:
            resultats = db.voir_tous_comptes()
        self.remplir_tableau(resultats)
    def remplir_tableau(self, comptes):
        # Transforme chaque compte en une ligne visible dans le tableau 
        self.comptes = comptes
        self.tableau.setRowCount(len(comptes))  # len donne le nombre de comptes.
        self.compteur.setText(f"{len(comptes)} compte(s) affiché(s)")
        for ligne, compte in enumerate(comptes):
            numero, service, identifiant, secret_chiffre, note = compte
            try:
                secret = chiffrement.dechiffrement(secret_chiffre)
            except Exception:
                secret = "Erreur"
            secret_affiche = secret if self.secrets_visibles else "********"
            valeurs = [service, identifiant, secret_affiche, note or "", numero]
            for colonne, valeur in enumerate(valeurs):
                self.tableau.setItem(ligne, colonne, QTableWidgetItem(str(valeur)))
            self.tableau.setRowHeight(ligne, 42)
        self.actualiser_actions()

    def ajouter_compte(self):
        # Ouvre un formulaire puis enregistre un nouveau compte
        dialogue = QDialog(self)
        dialogue.setWindowTitle("Ajouter un compte")
        formulaire = QFormLayout(dialogue)  # QFormLayout aligne titres et champs.
        service, identifiant, secret, note = QLineEdit(), QLineEdit(), QLineEdit(), QLineEdit()
        secret.setEchoMode(QLineEdit.Password)
        formulaire.addRow("Service", service)
        formulaire.addRow("Identifiant", identifiant)
        formulaire.addRow("Mot de passe", secret)
        formulaire.addRow("Note", note)
        def enregistrer():
            #Récupère, chiffre et sauvegarde les informations du formulaire
            if not service.text() or not identifiant.text() or not secret.text():
                QMessageBox.warning(dialogue, "Erreur", "Remplissez les champs obligatoires.")
                return
            secret_chiffre = chiffrement.chiffrement(secret.text())
            db.ajout_comptedb(service.text(), identifiant.text(), secret_chiffre, note.text())
            dialogue.accept()  # accept ferme le dialogue en indiquant un succès.
        bouton = QPushButton("Enregistrer")
        bouton.clicked.connect(enregistrer)
        formulaire.addRow(bouton)
        if dialogue.exec() == QDialog.Accepted:  # exec affiche le dialogue et attend.
            self.charger_comptes()

    def modifier_compte(self):
        # Modifie le compte sélectionné dans le tableau
        ligne = self.tableau.currentRow()
        if ligne < 0:
            QMessageBox.warning(self, "Erreur", "Choisissez un compte à modifier.")
            return

        numero = int(self.tableau.item(ligne, 4).text())
        compte = next((c for c in self.comptes if c[0] == numero), None)
        if compte is None:
            return

        dialogue = QDialog(self)
        dialogue.setWindowTitle("Modifier un compte")
        formulaire = QFormLayout(dialogue)
        service, identifiant, secret, note = QLineEdit(), QLineEdit(), QLineEdit(), QLineEdit()
        service.setText(compte[1])
        identifiant.setText(compte[2])
        note.setText(compte[4] or "")
        try:
            secret.setText(chiffrement.dechiffrement(compte[3]))
        except Exception:
            secret.setText("")
        secret.setEchoMode(QLineEdit.Password)

        formulaire.addRow("Service", service)
        formulaire.addRow("Identifiant", identifiant)
        formulaire.addRow("Mot de passe", secret)
        formulaire.addRow("Note", note)

        def enregistrer():
            if not service.text() or not identifiant.text() or not secret.text():
                QMessageBox.warning(dialogue, "Erreur", "Remplissez les champs obligatoires.")
                return
            secret_chiffre = chiffrement.chiffrement(secret.text())
            db.modifier_comptedb(
                numero, service.text(), identifiant.text(), secret_chiffre, note.text()
            )
            dialogue.accept()

        bouton = QPushButton("Enregistrer les modifications")
        bouton.clicked.connect(enregistrer)
        formulaire.addRow(bouton)
        if dialogue.exec() == QDialog.Accepted:
            self.charger_comptes()

    def supprimer_compte(self):
        # Supprime le compte sélectionné après une confirmation
        ligne = self.tableau.currentRow()
        if ligne < 0:
            QMessageBox.warning(self, "Erreur", "Choisissez un compte à supprimer.")
            return

        numero = int(self.tableau.item(ligne, 4).text())
        service = self.tableau.item(ligne, 0).text()
        reponse = QMessageBox.question(
            self,
            "Confirmer la suppression",
            f"Voulez-vous vraiment supprimer le compte {service} ?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if reponse == QMessageBox.Yes:
            db.supprimer_comptedb(numero)
            self.charger_comptes()

    def changer_visibilite(self):
        # Remplace les étoiles par les vrais mots de passe, ou l'inverse
        self.secrets_visibles = not self.secrets_visibles
        self.remplir_tableau(self.comptes)
    def copier_secret(self, *_):
        # Copie le mot de passe sélectionné 
        ligne = self.tableau.currentRow()  # currentRow donne le numéro de la ligne choisie.
        if ligne < 0:
            QMessageBox.warning(self, "Erreur", "Choisissez un compte.")
            return
        numero = int(self.tableau.item(ligne, 4).text())
        compte = next((c for c in self.comptes if c[0] == numero), None)
        if compte:
            secret = chiffrement.dechiffrement(compte[3])
            QApplication.clipboard().setText(secret)  # Place le texte dans le copier-coller.
            QTimer.singleShot(30_000, lambda: self.vider_presse_papiers(secret))
            QMessageBox.information(
                self, "Copié", "Mot de passe copié. Il sera effacé après 30 secondes."
            )

    def vider_presse_papiers(self, ancien_texte):
        # Efface le presse-papiers seulement s'il contient encore le secret
        presse_papiers = QApplication.clipboard()
        if presse_papiers.text() == ancien_texte:
            presse_papiers.clear()

    def sauvegarder(self):
        # Exporte tous les comptes dans un fichier entièrement chiffré
        chemin, _ = QFileDialog.getSaveFileName(
            self, "Créer une sauvegarde", "sauvegarde.gestio", "Gestio (*.gestio)" 
            )
        if not chemin:
            return
        comptes = []
        for numero, service, identifiant, secret_chiffre, note in db.voir_tous_comptes():
            secret = chiffrement.dechiffrement(secret_chiffre)
            comptes.append([numero, service, identifiant, secret, note])
        donnees = json.dumps(comptes, ensure_ascii=False)
        contenu = chiffrement.chiffrer_sauvegarde(donnees)
        Path(chemin).write_text(contenu, encoding="utf-8")
        QMessageBox.information(self, "Sauvegarde", "Sauvegarde chiffrée créée.")

    def restaurer(self):
        # Remplace les comptes avec ceux d'une sauvegarde chiffrée 
        chemin, _ = QFileDialog.getOpenFileName(
            self, "Ouvrir une sauvegarde", "", "Gestio (*.gestio)"
        )
        if not chemin:
            return
        reponse = QMessageBox.question(
            self, "Restaurer", "La restauration remplacera les comptes actuels. Continuer ?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if reponse != QMessageBox.Yes:
            return
        try:
            contenu = Path(chemin).read_text(encoding="utf-8")
            donnees = chiffrement.dechiffrer_sauvegarde(contenu)
            comptes = json.loads(donnees)
            comptes_chiffres = []
            for numero, service, identifiant, secret, note in comptes:
                comptes_chiffres.append(
                    [numero, service, identifiant, chiffrement.chiffrement(secret), note]
                )
            db.remplacer_tous_comptes(comptes_chiffres)
            self.charger_comptes()
            QMessageBox.information(self, "Restauration", "Sauvegarde restaurée.")
        except Exception:
            QMessageBox.warning(
                self, "Erreur", "Sauvegarde invalide ou mot de passe maître différent."
            )

    def generer_secret(self):
        #Demande une longueur puis fabrique un mot de passe au hasard
        dialogue = QDialog(self)
        formulaire = QFormLayout(dialogue)
        longueur = QSpinBox()
        longueur.setRange(4, 64)
        resultat = QLineEdit()
        formulaire.addRow("Longueur", longueur)
        formulaire.addRow("Résultat", resultat)

        bouton = QPushButton("Générer")
        bouton.clicked.connect(lambda: resultat.setText(generateur.generate_mdp(longueur.value())))
        # lambda sert à écrire une petite fonction directement sur une ligne.
        formulaire.addRow(bouton)
        dialogue.exec()


def lancer_interface():#la main loop 
    #Crée l'application, montre la fenêtre et attend les actions de l'utilisateur
    application = QApplication(sys.argv)
    fenetre = GestioApp()
    fenetre.show()  # show sert à rendre la fenêtre visible
    application.exec()  # exec garde le programme ouvert jusqu'à sa fermeture


if __name__ == "__main__":
    lancer_interface() 

