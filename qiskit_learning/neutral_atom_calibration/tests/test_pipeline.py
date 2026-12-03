from pathlib import Path
import sys
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from na_cal.analysis import estimate_geometry, estimate_translation
from na_cal.config import load_config
from na_cal.pipeline import CalibrationPipeline
from na_cal.simulator import render_frame


class CalibrationPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load_config(ROOT / "configs" / "nominal_8x8.yaml")

    def test_translation_is_recovered_to_search_precision(self):
        image, _ = render_frame(self.config, np.random.default_rng(31), offset=(2.0, -1.0))
        dx, dy, snr = estimate_translation(image, self.config)
        self.assertEqual((dx, dy), (2.0, -1.0))
        self.assertGreater(snr, self.config.thresholds.min_snr)

    def test_saturated_frame_is_rejected_and_cannot_update_filter(self):
        pipeline = CalibrationPipeline(self.config)
        baseline, _ = render_frame(self.config, np.random.default_rng(2), offset=(0.0, 0.0))
        pipeline.analyze(baseline, "baseline")
        before = pipeline.state.mean.copy()
        saturated, _ = render_frame(self.config, np.random.default_rng(3), offset=(4.0, 4.0), fault="saturation")
        report = pipeline.analyze(saturated, "bad-frame")
        self.assertEqual(report["qc"]["status"], "rejected")
        np.testing.assert_allclose(pipeline.state.mean, before)
        self.assertEqual(report["recommendation"], "data_reacquisition_recommended")

    def test_rotation_and_spacing_are_recovered_on_coarse_grid(self):
        image, _ = render_frame(self.config, np.random.default_rng(8), rotation_deg=0.5, spacing_scale=1.01)
        rotation, scale = estimate_geometry(image, self.config, (0.0, 0.0))
        self.assertEqual(rotation, 0.5)
        self.assertAlmostEqual(scale, 1.01)

    def test_reports_never_enable_hardware_control(self):
        pipeline = CalibrationPipeline(self.config)
        image, _ = render_frame(self.config, np.random.default_rng(4))
        report = pipeline.analyze(image, "safe")
        self.assertEqual(report["hardware_control"], "disabled")
        self.assertIn(report["recommendation"], {"continue_monitoring", "human_review_recommended", "recalibration_recommended"})


if __name__ == "__main__":
    unittest.main()
