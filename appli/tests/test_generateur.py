"""Tests du générateur de mots de passe."""

import string
import unittest

import generateur


class TestGenerateur(unittest.TestCase):
    def test_longueur_demandee(self):
        mot_de_passe = generateur.generate_mdp(20)
        self.assertEqual(len(mot_de_passe), 20)

    def test_toutes_les_categories_sont_presentes(self):
        mot_de_passe = generateur.generate_mdp(16)
        self.assertTrue(any(c.islower() for c in mot_de_passe))
        self.assertTrue(any(c.isupper() for c in mot_de_passe))
        self.assertTrue(any(c.isdigit() for c in mot_de_passe))
        self.assertTrue(any(c in string.punctuation for c in mot_de_passe))


if __name__ == "__main__":
    unittest.main()
