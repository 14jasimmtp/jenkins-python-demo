import unittest

from app import total


class OrderTests(unittest.TestCase):
    def test_three_items(self):
        self.assertEqual(total(50, 3), 150)

    def test_empty_order(self):
        self.assertEqual(total(50, 0), 0)
