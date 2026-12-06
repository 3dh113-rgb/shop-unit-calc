#!/usr/bin/env python3
"""Tests for shop_unit_calc."""

from __future__ import annotations

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shop_unit_calc import (
    INCH_TO_MM,
    feed_rate,
    inch_to_mm,
    m_per_min_from_rpm,
    main,
    mm_to_inch,
    rpm_from_m_per_min,
    rpm_from_sfm,
    sfm_from_rpm,
)


class TestLength(unittest.TestCase):
    def test_exact_inch_definition(self):
        self.assertEqual(INCH_TO_MM, 25.4)
        self.assertAlmostEqual(inch_to_mm(1.0), 25.4)
        self.assertAlmostEqual(mm_to_inch(25.4), 1.0)

    def test_roundtrip(self):
        for mm in (0.0, 1.0, 12.7, 100.0, 254.0):
            self.assertAlmostEqual(inch_to_mm(mm_to_inch(mm)), mm)


class TestSpeed(unittest.TestCase):
    def test_sfm_rpm_roundtrip(self):
        d = 0.5
        sfm = 300.0
        rpm = rpm_from_sfm(sfm, d)
        self.assertAlmostEqual(sfm_from_rpm(rpm, d), sfm)

    def test_metric_roundtrip(self):
        d = 12.0
        vc = 100.0
        rpm = rpm_from_m_per_min(vc, d)
        self.assertAlmostEqual(m_per_min_from_rpm(rpm, d), vc)

    def test_known_sfm(self):
        # RPM = (SFM * 12) / (pi * D)
        rpm = rpm_from_sfm(100.0, 1.0)
        expected = (100.0 * 12.0) / math.pi
        self.assertAlmostEqual(rpm, expected)

    def test_bad_diameter(self):
        with self.assertRaises(ValueError):
            rpm_from_sfm(100.0, 0.0)


class TestFeed(unittest.TestCase):
    def test_basic(self):
        self.assertAlmostEqual(feed_rate(0.1, 4, 1000.0), 400.0)

    def test_bad_teeth(self):
        with self.assertRaises(ValueError):
            feed_rate(0.1, 0, 1000.0)


class TestCLI(unittest.TestCase):
    def test_length_mm(self):
        self.assertEqual(main(["length", "--mm", "25.4"]), 0)

    def test_feed_cli(self):
        self.assertEqual(main(["feed", "--fz", "0.1", "--teeth", "4", "--rpm", "1000"]), 0)

    def test_speed_sfm(self):
        self.assertEqual(
            main(["speed", "--sfm", "300", "--diameter-inch", "0.5"]), 0
        )


if __name__ == "__main__":
    unittest.main()
