"""Tests des opérations principales de la base SQLite."""

import tempfile
import unittest
from pathlib import Path

import base_de_donnee as db


class TestBaseDeDonnee(unittest.TestCase):
    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.ancienne_base = db.DATA
        db.DATA = Path(self.dossier.name) / "test.db"

    def tearDown(self):
        db.DATA = self.ancienne_base
        self.dossier.cleanup()

    def test_ajouter_modifier_et_supprimer(self):
        db.ajout_comptedb("Service", "Utilisateur", "Secret", "Note")
        compte = db.voir_tous_comptes()[0]
        db.modifier_comptedb(compte[0], "Nouveau", "Autre", "Secret2", "")
        self.assertEqual(db.voir_tous_comptes()[0][1], "Nouveau")
        db.supprimer_comptedb(compte[0])
        self.assertEqual(db.voir_tous_comptes(), [])


if __name__ == "__main__":
    unittest.main()
