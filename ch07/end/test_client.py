"""Offline student checks.
Book: Chapter 7, section 7.4
Run: python lab.py test all
"""
import unittest
from client import resolve, validate


class RuleChecks(unittest.TestCase):
    def test_selection(self):
        names = ["team:rules", "archive:rules"]
        self.assertEqual(resolve(names, "archive:rules"), names[1])
        for query in ("rules", "missing"):
            with self.assertRaises(ValueError):
                resolve(names, query)

    def test_validation(self):
        row = dict(project="API", version="v1", found=True, conditions=[])
        self.assertEqual(validate(row, "API"), ())
        for change in (dict(project="Web"), dict(version="v2"), dict(found=False),
                       dict(conditions="text")):
            with self.assertRaises(ValueError):
                validate(row | change, "API")
        self.assertEqual(validate(row | dict(conditions=["Write outside project"]), "API"),
                         ("Write outside project",))
