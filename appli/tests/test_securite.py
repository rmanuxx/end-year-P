"""Tests du mot de passe maître et du chiffrement."""

import tempfile
import unittest
from pathlib import Path

import Chiffrement as chiffrement
import master_key


class TestSecurite(unittest.TestCase):
    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.ancien_fichier_maitre = master_key.MAITREEEEE
        self.ancien_fichier_sel = chiffrement.FICHIER_SEL
        master_key.MAITREEEEE = Path(self.dossier.name) / "maitre.txt"
        chiffrement.FICHIER_SEL = Path(self.dossier.name) / "sel.bin"

    def tearDown(self):
        master_key.fermer_session()
        master_key.MAITREEEEE = self.ancien_fichier_maitre
        chiffrement.FICHIER_SEL = self.ancien_fichier_sel
        self.dossier.cleanup()

    def test_verification_du_mot_de_passe(self):
        master_key.enregistrer_mdp_maitre("mot-de-passe-test")
        master_key.fermer_session()
        self.assertTrue(master_key.verifier_empreinte("mot-de-passe-test"))
        self.assertFalse(master_key.verifier_empreinte("mauvais"))

    def test_chiffrement_et_dechiffrement(self):
        master_key.MOT_DE_PASSE_SESSION = "mot-de-passe-test"
        secret_chiffre = chiffrement.chiffrement("mon secret")
        self.assertNotIn("mon secret", secret_chiffre)
        self.assertEqual(chiffrement.dechiffrement(secret_chiffre), "mon secret")

    def test_sauvegarde_transportable(self):
        master_key.MOT_DE_PASSE_SESSION = "mot-de-passe-test"
        sauvegarde = chiffrement.chiffrer_sauvegarde("contenu")
        self.assertEqual(chiffrement.dechiffrer_sauvegarde(sauvegarde), "contenu")


if __name__ == "__main__":
    unittest.main()
