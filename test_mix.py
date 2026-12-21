from decimal import Decimal
from pathlib import Path
import unittest
from mix import load, results

FIXTURE = Path(__file__).with_name('fixture.csv')


def row(stamp='2026-04-06T00:00:00+00:00', wind='1'):
    return dict(interval_start_utc=stamp, wind_mwh=wind, solar_mwh='2', other_mwh='3')


class MixTest(unittest.TestCase):
    def test_complete_and_incomplete_days(self):
        days = load(FIXTURE)
        self.assertEqual([d['coverage'] for d in days], [96, 88, 0, 96, 96, 96])
        d = days[0]
        self.assertEqual(d['renewable'], Decimal('4804'))
        self.assertEqual(d['total'], Decimal('8440'))
        self.assertEqual(d['share'], Decimal('56.9'))
        for d in days[1:3]:
            self.assertIsNone(d['total'])
            self.assertIsNone(d['share'])

    def test_duplicate_interval_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            results([row(), row()])

    def test_invalid_measurements_rejected(self):
        for value in ('-1', 'NaN', 'Infinity', ''):
            with self.subTest(value=value), self.assertRaises(ValueError):
                results([row(wind=value)])

    def test_off_grid_or_local_timestamps_rejected(self):
        for stamp in ('2026-04-06T00:10:00+00:00', '2026-04-06T00:00:00', '2026-04-06T02:00:00+02:00'):
            with self.subTest(stamp=stamp), self.assertRaises(ValueError):
                results([row(stamp)])
