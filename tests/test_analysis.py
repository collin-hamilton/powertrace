import unittest

from powertrace.analysis import Sample, analyze, capture_transients, classify
from powertrace.simulator import generate


class AnalysisTests(unittest.TestCase):
    def test_constant_load_energy_is_exact(self) -> None:
        samples = [Sample(timestamp, 24, 2) for timestamp in range(11)]
        metrics = analyze(samples)
        self.assertAlmostEqual(48, metrics.average_power_w)
        self.assertAlmostEqual(48 * 10 / 3600, metrics.energy_wh)

    def test_startup_has_high_inrush_ratio(self) -> None:
        normal = analyze(generate("normal"))
        startup = analyze(generate("startup"))
        self.assertGreater(startup.inrush_ratio, normal.inrush_ratio * 4)
        self.assertEqual("warning", classify(startup)["status"])

    def test_stall_is_alarm_and_captured(self) -> None:
        samples = generate("stall")
        metrics = analyze(samples)
        self.assertEqual("alarm", classify(metrics)["status"])
        captures = capture_transients(samples, threshold_a=4, pre_samples=5, post_samples=5)
        self.assertEqual(1, len(captures))
        self.assertLess(captures[0][0].current, 4)
        self.assertLess(captures[0][-1].current, 4)

    def test_intermittent_events_do_not_merge(self) -> None:
        captures = capture_transients(generate("intermittent"), threshold_a=4, pre_samples=2, post_samples=2)
        self.assertEqual(3, len(captures))


if __name__ == "__main__":
    unittest.main()

