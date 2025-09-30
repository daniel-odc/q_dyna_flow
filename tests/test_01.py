# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Unit tests examples with Python
 -
                              -------------------
    Project     :   Template
    Version     :   0.0
    Date        :   2025-09-29
    Author      :   OpenDC
    Email       :   info@open-dc.com
 ***************************************************************************/

"""

import unittest

# Code to test
def add(a, b):
    return a + b

# Test case class
class TestMath(unittest.TestCase):

    def test_add_positive(self):
        self.assertEqual(add(2, 3), 5)

    def test_add_negative(self):
        self.assertEqual(add(-1, -1), -2)

    def test_add_zero(self):
        self.assertEqual(add(0, 5), 5)

# Run tests
if __name__ == "__main__":
    unittest.main()
