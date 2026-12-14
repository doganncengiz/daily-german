import unittest
from lesen_timings import align_units, units_by_paragraph, valid_starts


class TimingTests(unittest.TestCase):
    def test_title_and_sentence_boundary_rule(self):
        self.assertEqual(units_by_paragraph({'titel': 'Ein Titel?', 'absaetze': ['Dr. *Mina* liest: Ja! Gut? Ende.']}),
                         [['Ein Titel.'], ['Dr.', 'Mina liest:', 'Ja!', 'Gut?', 'Ende.']])

    def test_paragraph_first_then_sentence_pauses(self):
        groups = [['Titel.'], ['Erster.', 'Zweiter.'], ['Letzter.']]
        pauses = [(0, .1), (2, 3), (5, 5.4), (8, 9.2), (11.8, 12)]
        self.assertEqual(align_units(groups, pauses, 12), ([0, 3, 5.4, 9.2], 0))

    def test_no_pauses_character_fallback(self):
        self.assertEqual(align_units([['aa'], ['bb', 'cccc']], [], 8), ([0, 2, 4], 2))

    def test_partial_missing_boundaries_preserve_observed_pause(self):
        starts, count = align_units([['aa', 'bb', 'cc', 'dd']], [(3.5, 4)], 8)
        self.assertEqual(starts, [0, 2, 4, 6])
        self.assertEqual(count, 2)

    def test_longest_pauses_in_order_not_input_order(self):
        self.assertEqual(align_units([['a','b','c']], [(6,7), (1,1.1), (2,3)], 10), ([0,3,7],0))

    def test_invalid_marks_and_inputs(self):
        for starts in [[], [0,0], [1,2], [0,float('nan')], [0,-1], [False,1]]:
            self.assertFalse(valid_starts(starts, 2))
        with self.assertRaises(ValueError):
            align_units([], [], 10)


class WeakBoundaryTests(unittest.TestCase):
    def test_dates_and_abbreviations_do_not_take_a_pause(self):
        from lesen_timings import weak_boundary, spoken_runs, align_units
        self.assertTrue(weak_boundary('Am 19.', 'November ging es los.'))
        self.assertTrue(weak_boundary('Er sprach mit Dr.', 'Meier.'))
        self.assertTrue(weak_boundary('Das gilt z.', 'B. für Kinder.'))
        self.assertFalse(weak_boundary('Das Haus ist alt.', 'Es steht am Fluss.'))
        self.assertEqual(spoken_runs(['Am 19.', 'November ging es los.', 'Dann kam Regen.']), [[0, 1], [2]])
        # Title, then one paragraph "Am 19. | November ging es los. | Dann kam Regen." with one real pause.
        groups = [['Titel.'], ['Am 19.', 'November ging es los.', 'Dann kam Regen.']]
        starts, estimated = align_units(groups, [(1.0, 1.6), (4.0, 4.4)], 7.0)
        self.assertEqual(starts[0], 0)
        self.assertAlmostEqual(starts[1], 1.6)
        self.assertEqual(starts[3], 4.4, 'the real pause goes to the real sentence end')
        self.assertTrue(starts[1] < starts[2] < starts[3])
        self.assertEqual(estimated, 0)

