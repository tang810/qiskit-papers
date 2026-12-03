"""Automated checks for the Hall active-learning research prototype."""
import csv
import tempfile
import unittest
from pathlib import Path
import numpy as np

from hall_active_learning import (FluxOddGaussianProcess, HallObservation, HallPoint, SyntheticHallExperiment,
                                  choose_max_variance_point, evaluate_holdout, load_observations_csv, make_candidate_grid, run_campaign, synthetic_hall_mean,
                                  universal_hall_imbalance, finite_window_plateau_reference, posterior_plateau_onsets, summarize_plateau_onsets,
                                  propagate_hall_ratio)
from hall_ladder_exact import ExactLadder, NoisyExactLadderExperiment
from dmrg_s10_oracle import InterpolatedDmrgExperiment, load_s10b_tube_average
from hall_experiment_io import validate_measurement_csv, write_quality_report
from hall_holdout import evaluate_frozen_holdout, freeze_interaction_window_holdout
from prospective_simulator import SyntheticProspectiveExperiment, run_synthetic_prospective_campaign
from physics_reviewer import audit_cases, review_research_case
from zenodo_hall_data import (observable_transforms_in_csv, read_fig3_experiment, read_fig4_experiment,
                              read_fig2_timecourse, read_figs10_tube_average, write_canonical_csv, write_timecourse_csv)


class TestHallActiveLearning(unittest.TestCase):
    def test_flux_reversal_is_odd_in_synthetic_physics(self):
        plus, minus = HallPoint(6.0, 1.2, .32*np.pi), HallPoint(6.0, 1.2, -.32*np.pi)
        self.assertAlmostEqual(synthetic_hall_mean(plus), -synthetic_hall_mean(minus), places=12)
        self.assertAlmostEqual(universal_hall_imbalance(plus), -universal_hall_imbalance(minus), places=12)

    def test_synthetic_quench_response_turns_on_in_time(self):
        early = HallPoint(6., 1.2, .32*np.pi, .1)
        late = HallPoint(6., 1.2, .32*np.pi, 4.)
        self.assertLess(abs(synthetic_hall_mean(early)), abs(synthetic_hall_mean(late)))

    def test_strong_interaction_approaches_universal_response(self):
        point = HallPoint(30.0, 1.2, .32*np.pi)
        ratio = abs(synthetic_hall_mean(point) / universal_hall_imbalance(point))
        self.assertGreater(ratio, .85); self.assertLess(ratio, 1.0)

    def test_gp_posterior_obeys_flux_odd_symmetry(self):
        observations = [HallObservation(HallPoint(2., 1.1, .32*np.pi), .4, .03, 500),
                        HallObservation(HallPoint(5., 1.4, .32*np.pi), .8, .03, 500)]
        model = FluxOddGaussianProcess().fit(observations)
        plus, _ = model.predict([HallPoint(3.2, 1.25, .32*np.pi)])
        minus, _ = model.predict([HallPoint(3.2, 1.25, -.32*np.pi)])
        self.assertAlmostEqual(float(plus[0]), -float(minus[0]), places=10)

    def test_unconstrained_ablation_does_not_add_reflected_data(self):
        observation = HallObservation(HallPoint(2., 1.1, .32*np.pi), .4, .03, 500)
        constrained = FluxOddGaussianProcess().fit([observation])
        unconstrained = FluxOddGaussianProcess(enforce_flux_odd=False).fit([observation])
        self.assertEqual(constrained._x.shape[0], 2)
        self.assertEqual(unconstrained._x.shape[0], 1)

    def test_flux_constraint_transfers_to_an_unseen_reversed_flux(self):
        positive = HallPoint(5., 1.2, .32*np.pi)
        observation = HallObservation(positive, synthetic_hall_mean(positive), .01, 500)
        negative = HallPoint(5., 1.2, -.32*np.pi)
        constrained, _ = FluxOddGaussianProcess().fit([observation]).predict([negative])
        unconstrained, _ = FluxOddGaussianProcess(enforce_flux_odd=False).fit([observation]).predict([negative])
        truth = synthetic_hall_mean(negative)
        self.assertLess(abs(float(constrained[0])-truth), abs(float(unconstrained[0])-truth))

    def test_campaign_is_deterministic_and_respects_budget(self):
        candidates = make_candidate_grid(np.linspace(0, 8, 9), np.linspace(.8, 2., 4))
        first = run_campaign(SyntheticHallExperiment(seed=4), candidates, total_count=12, policy="active")
        second = run_campaign(SyntheticHallExperiment(seed=4), candidates, total_count=12, policy="active")
        self.assertEqual(len(first), 12); self.assertEqual([x.point for x in first], [x.point for x in second])
        self.assertEqual(len({x.point for x in first}), 12)

    def test_hybrid_campaign_is_deterministic_and_respects_budget(self):
        candidates = make_candidate_grid(np.linspace(0, 8, 9), np.linspace(.8, 2., 4))
        first = run_campaign(SyntheticHallExperiment(seed=4), candidates, total_count=12, policy="hybrid", hybrid_switch_count=8)
        second = run_campaign(SyntheticHallExperiment(seed=4), candidates, total_count=12, policy="hybrid", hybrid_switch_count=8)
        self.assertEqual([x.point for x in first], [x.point for x in second])
        self.assertEqual(len({x.point for x in first}), 12)

    def test_candidate_grid_can_include_time_as_a_control(self):
        grid = make_candidate_grid(np.array([1.]), np.array([1.2]), times=np.array([1., 2.]))
        self.assertEqual(len(grid), 2)
        self.assertEqual([point.time for point in grid], [1., 2.])

    def test_candidate_grid_can_include_density_as_a_control(self):
        grid = make_candidate_grid(np.array([1.]), np.array([1.2]), densities=np.array([.8, 1.1]))
        self.assertEqual([point.density for point in grid], [.8, 1.1])

    def test_ratio_error_propagation_rejects_low_current_signal_to_noise(self):
        stable = propagate_hall_ratio(.3, .02, .5, .04)
        unstable = propagate_hall_ratio(.3, .02, .05, .04)
        self.assertTrue(stable.valid); self.assertTrue(np.isfinite(stable.standard_error))
        self.assertFalse(unstable.valid); self.assertTrue(np.isnan(unstable.value))

    def test_uniform_campaign_is_deterministic_and_equal_budget(self):
        candidates = make_candidate_grid(np.linspace(0, 8, 17), np.array([1.2]))
        observations = run_campaign(SyntheticHallExperiment(seed=4), candidates, total_count=9, policy="uniform")
        self.assertEqual(len(observations), 9)
        self.assertEqual(observations[0].point, candidates[0])
        self.assertEqual(observations[-1].point, candidates[-1])

    def test_variance_acquisition_returns_an_unsampled_control(self):
        candidates = make_candidate_grid(np.array([0., 2., 4.]), np.array([1.2]))
        observations = [SyntheticHallExperiment(seed=1).measure(candidates[0])]
        point = choose_max_variance_point(FluxOddGaussianProcess().fit(observations), candidates, {candidates[0]})
        self.assertNotEqual(point, candidates[0])

    def test_real_data_csv_contract(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "observations.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["interaction", "synthetic_tunnelling", "flux", "hall_imbalance", "standard_error", "shots"])
                writer.writeheader(); writer.writerow({"interaction": 3, "synthetic_tunnelling": 1.2, "flux": 1., "hall_imbalance": .5, "standard_error": .02, "shots": 600})
            loaded = load_observations_csv(path)
        self.assertEqual(len(loaded), 1); self.assertEqual(loaded[0].shots, 600)

    def test_prospective_quality_gate_requires_auditable_provenance(self):
        fields = ["interaction", "synthetic_tunnelling", "density", "flux", "time", "hall_imbalance", "standard_error", "shots",
                  "run_id", "timestamp_utc", "source", "calibration_id", "raw_data_uri", "quality_flag"]
        row = {"interaction": 3, "synthetic_tunnelling": 1.2, "density": 1., "flux": 1., "time": 3., "hall_imbalance": .5,
               "standard_error": .02, "shots": 600, "run_id": "2026-09-21-A017",
               "timestamp_utc": "2026-09-21T08:20:00Z", "source": "prospective_experiment",
               "calibration_id": "cal-2026-09-21-03", "raw_data_uri": "lab://hall/A017/raw",
               "quality_flag": "accepted"}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "prospective.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader(); writer.writerow(row)
            report = write_quality_report(path, Path(directory) / "qc.json", strict_prospective=True)
            self.assertTrue(report.passed); self.assertEqual(report.valid_rows, 1)
            row["raw_data_uri"] = ""
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader(); writer.writerow(row)
            rejected = validate_measurement_csv(path, strict_prospective=True)
            self.assertFalse(rejected.passed)
            self.assertTrue(any(issue.field == "raw_data_uri" for issue in rejected.issues))

    def test_figure_data_cannot_pass_prospective_quality_gate(self):
        root = Path(__file__).resolve().parents[1] / "data" / "processed"
        report = validate_measurement_csv(root / "zenodo_7485725_fig3_experiment.csv", strict_prospective=True)
        self.assertFalse(report.passed)
        self.assertTrue(any(issue.field == "header" for issue in report.issues))

    def test_frozen_holdout_rejects_changed_input_and_has_no_label_leakage(self):
        fields = ["interaction", "synthetic_tunnelling", "flux", "hall_imbalance", "standard_error", "shots"]
        with tempfile.TemporaryDirectory() as directory:
            path, manifest_path = Path(directory) / "measurements.csv", Path(directory) / "frozen.json"
            rows = [{"interaction": i, "synthetic_tunnelling": 1.2, "flux": 1., "hall_imbalance": .1 * i,
                     "standard_error": .02, "shots": 500} for i in range(8)]
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
            import json
            manifest_path.write_text(json.dumps(freeze_interaction_window_holdout(path, 3., 5.)), encoding="utf-8")
            result = evaluate_frozen_holdout(path, manifest_path)
            self.assertEqual(result["train_rows"], 5); self.assertEqual(result["held_out_rows"], 3)
            rows[0]["hall_imbalance"] = 99.
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
            with self.assertRaisesRegex(ValueError, "hash differs"):
                evaluate_frozen_holdout(path, manifest_path)

    def test_synthetic_prospective_campaign_keeps_rejected_attempts_out_of_learner(self):
        control, values = load_s10b_tube_average()
        candidates = [HallPoint(float(u), 1.15, .32*np.pi, 3.) for u in np.linspace(control.min(), control.max(), 16)]
        def run_once():
            oracle = InterpolatedDmrgExperiment(control, values, seed=8)
            experiment = SyntheticProspectiveExperiment(oracle, seed=8, failure_probability=.35)
            return run_synthetic_prospective_campaign(experiment, candidates, accepted_budget=8, policy="active", seed=8)
        observations, records = run_once(); again, repeated_records = run_once()
        self.assertEqual(len(observations), 8)
        self.assertGreater(len(records), 8)
        self.assertEqual([record.run_id for record in records], [record.run_id for record in repeated_records])
        self.assertEqual([item.point for item in observations], [item.point for item in again])
        self.assertTrue(all(record.hall_imbalance is None for record in records if record.quality_flag == "rejected"))

    def test_physics_reviewer_finds_expected_failure_modes(self):
        root = Path(__file__).resolve().parents[1]
        import json
        cases = json.loads((root / "physics_review_benchmark" / "cases.json").read_text(encoding="utf-8"))
        results = audit_cases(cases)
        self.assertTrue(all(item["passed"] for item in results))
        findings = review_research_case({"metadata": {"minimum_abs_current": 1e-5, "current_stability_threshold": 1e-3,
                                                       "system_rungs": 3, "claims_thermodynamic_universality": True}})
        self.assertEqual([item.rule_id for item in findings], ["NUM-002", "PHYS-004"])

    def test_surface_prediction_has_finite_error(self):
        candidates = make_candidate_grid(np.linspace(0, 8, 7), np.linspace(.8, 2., 3))
        observations = run_campaign(SyntheticHallExperiment(seed=5), candidates, total_count=10, policy="active")
        model = FluxOddGaussianProcess().fit(observations)
        truth = np.asarray([synthetic_hall_mean(point, 1.2, .1) for point in candidates])
        prediction, variance = model.predict(candidates)
        self.assertTrue(np.isfinite(np.sqrt(np.mean((prediction-truth)**2))))
        self.assertTrue(np.all(variance > 0))

    def test_exact_ladder_is_hermitian_and_has_odd_hall_response(self):
        ladder = ExactLadder()
        positive, negative = HallPoint(4., 1.2, .32*np.pi), HallPoint(4., 1.2, -.32*np.pi)
        hamiltonian = ladder.hamiltonian(positive, include_tilt=True)
        self.assertTrue(np.allclose(hamiltonian, hamiltonian.conj().T))
        current_plus, polarization_plus, imbalance_plus = ladder.observables_after_quench(positive)
        current_minus, polarization_minus, imbalance_minus = ladder.observables_after_quench(negative)
        self.assertAlmostEqual(current_plus, current_minus, places=10)
        self.assertAlmostEqual(polarization_plus, -polarization_minus, places=10)
        self.assertAlmostEqual(imbalance_plus, -imbalance_minus, places=10)

    def test_noisy_exact_ladder_oracle_returns_a_finite_observation(self):
        experiment = NoisyExactLadderExperiment(seed=3)
        point = HallPoint(4., 1.2, .32*np.pi, 2.)
        self.assertTrue(experiment.is_stable(point))
        observation = experiment.measure(point)
        self.assertTrue(np.isfinite(observation.hall_imbalance))
        self.assertGreater(observation.standard_error, 0.)

    def test_holdout_evaluation_reports_calibrated_metrics(self):
        candidates = make_candidate_grid(np.linspace(0, 8, 9), np.array([1.2]))
        observations = [SyntheticHallExperiment(seed=9).measure(point) for point in candidates]
        metrics = evaluate_holdout(observations[:6], observations[6:])
        self.assertEqual(metrics["test_points"], 3.0)
        self.assertTrue(np.isfinite(metrics["rmse"]))
        self.assertGreaterEqual(metrics["coverage_95"], 0.0)
        self.assertLessEqual(metrics["coverage_95"], 1.0)

    def test_joint_posterior_supports_auditable_plateau_onset_interval(self):
        controls = np.linspace(0., 8., 17)
        points = [HallPoint(float(u), 1.2, .32*np.pi, 3.) for u in controls]
        observations = [SyntheticHallExperiment(seed=12).measure(point) for point in points[::2]]
        model = FluxOddGaussianProcess().fit(observations)
        mean, covariance = model.predict_covariance(points)
        self.assertTrue(np.allclose(covariance, covariance.T))
        self.assertTrue(np.all(np.linalg.eigvalsh(covariance) >= -1e-8))
        reference = finite_window_plateau_reference(mean, tail_points=4)
        onset_draws = posterior_plateau_onsets(model, points, plateau_reference=reference, samples=25, seed=5)
        self.assertEqual(len(onset_draws), 25)
        self.assertTrue(np.all(np.isnan(onset_draws) | np.isin(onset_draws, controls)))
        summary = summarize_plateau_onsets(onset_draws)
        self.assertAlmostEqual(summary["finite_onset_fraction"] + summary["no_onset_fraction"], 1.0)
        self.assertGreaterEqual(summary["interval_width_95"], 0.)

    def test_zenodo_figure_import_preserves_rescaled_observable_provenance(self):
        root = Path(__file__).resolve().parents[1] / "data" / "zenodo_7485725"
        fig3, fig4 = read_fig3_experiment(root / "Fig3" / "Fig3.csv"), read_fig4_experiment(root / "Fig4" / "Fig4.csv")
        self.assertEqual((len(fig3), len(fig4)), (6, 6))
        self.assertTrue(all("tilde_ty" in row.observable_transform for row in fig3 + fig4))
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "historical.csv"; write_canonical_csv(output, fig4)
            self.assertEqual(len(load_observations_csv(output)), 6)
            self.assertIn("time_averaged_tilde_ty_over_ty_times_Delta_H", observable_transforms_in_csv(output))

    def test_zenodo_fig2_timecourse_propagates_ratio_uncertainty(self):
        source = Path(__file__).resolve().parents[1] / "data" / "zenodo_7485725" / "Fig2" / "Fig2.csv"
        points = read_fig2_timecourse(source)
        self.assertEqual(len(points), 10)
        self.assertTrue(np.isnan(points[0].scaled_hall_imbalance))
        self.assertTrue(np.all(np.isfinite([point.scaled_hall_imbalance for point in points[1:]])))
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "time.csv"; write_timecourse_csv(output, points)
            self.assertTrue(output.exists())

    def test_zenodo_s10_dmrg_tube_average_import(self):
        source = Path(__file__).resolve().parents[1] / "data" / "zenodo_7485725" / "FigS10" / "FigS10.csv"
        panel_a, panel_b = read_figs10_tube_average(source, "A", 25), read_figs10_tube_average(source, "B", 25)
        self.assertGreater(len(panel_a), 20)
        self.assertGreater(len(panel_b), 5)
        self.assertEqual(panel_b[0].control, 0.827586207)

    def test_dmrg_oracle_interpolates_released_curve_with_declared_noise(self):
        control, values = load_s10b_tube_average()
        observation = InterpolatedDmrgExperiment(control, values, seed=2).measure(
            HallPoint(float(control[3]), 1.15, .32*np.pi, 3.), shots=100)
        self.assertAlmostEqual(observation.standard_error, .05)
        self.assertTrue(np.isfinite(observation.hall_imbalance))


if __name__ == "__main__":
    unittest.main(verbosity=2)
