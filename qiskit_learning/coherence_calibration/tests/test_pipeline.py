from pathlib import Path
import sys, unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from coherence_cal.config import load_config
from coherence_cal.pipeline import CoherenceCalibrationPipeline
from coherence_cal.simulator import simulate_scan
from coherence_cal.simulator import append_adaptive_point
from coherence_cal.sequence import compile_sequence


class CoherencePipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.config = load_config(ROOT / "configs" / "nominal.yaml")

    def test_rabi_frequency_is_recovered(self):
        report = CoherenceCalibrationPipeline(self.config).analyze(simulate_scan(self.config, "rabi", np.random.default_rng(1)))
        self.assertAlmostEqual(report["fit"]["rabi_frequency_mhz"]["value"], self.config.truth.rabi_frequency_mhz, delta=.006)
        self.assertTrue(report["next_measurement"]["requires_human_approval"])

    def test_echo_is_longer_than_ramsey_for_nominal_truth(self):
        pipeline = CoherenceCalibrationPipeline(self.config); rng = np.random.default_rng(2)
        ramsey = pipeline.analyze(simulate_scan(self.config, "ramsey", rng)); echo = pipeline.analyze(simulate_scan(self.config, "echo", rng))
        self.assertGreater(echo["fit"]["t2_us"]["value"], ramsey["fit"]["t2_us"]["value"])

    def test_failed_run_is_rejected_without_hardware_command(self):
        report = CoherenceCalibrationPipeline(self.config).analyze(simulate_scan(self.config, "rabi", np.random.default_rng(3), fault="failed_run"))
        self.assertEqual(report["qc"]["status"], "rejected")
        self.assertEqual(report["recommendation"], "data_reacquisition_recommended")
        self.assertEqual(report["hardware_control"], "disabled")

    def test_compiled_sequence_is_review_only_and_non_overlapping(self):
        sequence = compile_sequence("echo", 60)
        self.assertEqual(sequence["execution"], "not_authorized")
        self.assertTrue(sequence["requires_human_approval"])
        pulses = sequence["pulses"]
        self.assertTrue(all(left["start_us"] + left["duration_us"] <= right["start_us"] for left, right in zip(pulses, pulses[1:])))

    def test_adaptive_point_is_added_only_by_simulation_layer(self):
        scan = simulate_scan(self.config, "rabi", np.random.default_rng(9))
        augmented = append_adaptive_point(scan, self.config, 13.5, np.random.default_rng(10), {"rabi_frequency_mhz": .082})
        self.assertEqual(len(augmented["time_us"]), len(scan["time_us"]) + 1)
        self.assertTrue(augmented["metadata"]["adaptive_point_added"])


if __name__ == "__main__": unittest.main()
