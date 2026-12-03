"""Import the figure-level Hall data released with Zenodo record 7485725.

The release contains processed points used to draw the paper figures, not raw
TOF/Stern--Gerlach images.  In particular, Fig. 3 and Fig. 4 label the measured
vertical coordinate ``t_y_tilde/t_y * <Delta_H>``.  This module preserves that
fact in a provenance column rather than silently treating it as raw Delta_H.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from hall_active_learning import propagate_hall_ratio


@dataclass(frozen=True)
class HistoricalHallRow:
    interaction: float
    interaction_error: float
    synthetic_tunnelling: float
    synthetic_tunnelling_error: float
    flux: float
    hall_value: float
    standard_error: float
    source_figure: str
    observable_transform: str


@dataclass(frozen=True)
class HistoricalTimePoint:
    time: float
    current: float
    current_error: float
    scaled_polarization: float
    scaled_polarization_error: float
    scaled_hall_imbalance: float
    scaled_hall_imbalance_error: float


@dataclass(frozen=True)
class DmrgTubeAveragePoint:
    control: float
    hall_imbalance: float
    panel: str
    total_atoms_thousands: int


FIGURE_CONSTANTS = {
    "Fig3": {"interaction": 6.56, "synthetic_tunnelling_error": np.nan},
    "Fig4": {"synthetic_tunnelling": 1.15, "interaction_error": np.nan},
}
OBSERVABLE_TRANSFORM = "time_averaged_tilde_ty_over_ty_times_Delta_H"


def _rows(path: str | Path) -> list[list[str]]:
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.reader(handle))


def _numeric_rows(rows: list[list[str]], expected_columns: int) -> list[list[float]]:
    result = []
    for row in rows:
        if len(row) < expected_columns or not row[0].strip():
            if result:
                break
            continue
        try:
            result.append([float(row[index]) for index in range(expected_columns)])
        except ValueError:
            if result:
                break
    return result


def read_fig3_experiment(path: str | Path) -> list[HistoricalHallRow]:
    """Read the six published Fig. 3D experimental tunnelling-sweep points."""
    rows = _rows(path)
    header_index = next(index for index, row in enumerate(rows)
                        if row and row[0].strip() == "t_y/t_x" and len(row) > 2 and "Delta_H" in row[2])
    values = _numeric_rows(rows[header_index + 1:], 4)
    return [HistoricalHallRow(FIGURE_CONSTANTS["Fig3"]["interaction"], np.nan, value[0], value[1], .32*np.pi,
                              value[2], value[3], "Fig3", OBSERVABLE_TRANSFORM) for value in values]


def read_fig4_experiment(path: str | Path) -> list[HistoricalHallRow]:
    """Read the six published Fig. 4 experimental interaction-sweep points."""
    rows = _rows(path)
    header_index = next(index for index, row in enumerate(rows)
                        if row and row[0].strip() == "U/t_x" and len(row) > 2 and "Delta_H" in row[2])
    values = _numeric_rows(rows[header_index + 1:], 4)
    return [HistoricalHallRow(value[0], value[1], FIGURE_CONSTANTS["Fig4"]["synthetic_tunnelling"], np.nan, .32*np.pi,
                              value[2], value[3], "Fig4", OBSERVABLE_TRANSFORM) for value in values]


def read_fig2_timecourse(path: str | Path) -> list[HistoricalTimePoint]:
    """Read Fig. 2 experimental time points and propagate the ratio error.

    The polarization column is published as ``t_y_tilde/t_y * P_y``.  Therefore
    the calculated ratio is labelled ``scaled_hall_imbalance`` and is not raw
    Delta_H.  A 3-sigma current-stability gate returns NaN instead of dividing
    by a statistically unresolved longitudinal current.
    """
    rows = _rows(path)
    header_index = next(index for index, row in enumerate(rows)
                        if row and row[0].strip() == "Tau" and len(row) > 1 and row[1].strip() == "J_x")
    values = _numeric_rows(rows[header_index + 1:], 5)
    result = []
    for time, current, current_error, polarization, polarization_error in values:
        estimate = propagate_hall_ratio(polarization, polarization_error, current, current_error,
                                        min_current_sigma=3.0)
        result.append(HistoricalTimePoint(time, current, current_error, polarization, polarization_error,
                                          estimate.value, estimate.standard_error))
    return result


def write_timecourse_csv(path: str | Path, rows: list[HistoricalTimePoint]) -> None:
    fields = ["time", "current", "current_error", "scaled_polarization", "scaled_polarization_error",
              "scaled_hall_imbalance", "scaled_hall_imbalance_error", "source_figure", "observable_transform"]
    with Path(path).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader()
        for item in rows:
            writer.writerow({"time": item.time, "current": item.current, "current_error": item.current_error,
                             "scaled_polarization": item.scaled_polarization,
                             "scaled_polarization_error": item.scaled_polarization_error,
                             "scaled_hall_imbalance": item.scaled_hall_imbalance,
                             "scaled_hall_imbalance_error": item.scaled_hall_imbalance_error, "source_figure": "Fig2",
                             "observable_transform": "tilde_ty_over_ty_times_Py_over_Jx"})


def read_figs10_tube_average(path: str | Path, panel: str, total_atoms_thousands: int = 25) -> list[DmrgTubeAveragePoint]:
    """Read a tube-averaged DMRG curve from released Fig. S10 source data.

    Panel A scans t_y/t_x at U/t_x=6.56; panel B scans U/t_x at
    t_y/t_x=1.15.  Values are zero-temperature DMRG time averages over
    tau in [1,5], as stated by the supplementary figure caption.
    """
    if panel not in {"A", "B"}:
        raise ValueError("panel must be 'A' or 'B'")
    rows = _rows(path)
    section = f"Source data for Figure S10{panel}"
    section_index = next(index for index, row in enumerate(rows) if row and row[0].strip() == section)
    header = rows[section_index + 1]
    needle = f"Tube Averaged {total_atoms_thousands}k"
    column = next(index for index, value in enumerate(header) if needle in value)
    values = []
    for row in rows[section_index + 2:]:
        if len(row) <= column or not row[0].strip():
            if values:
                break
            continue
        try:
            values.append((float(row[0]), float(row[column])))
        except ValueError:
            if values:
                break
    return [DmrgTubeAveragePoint(control, value, panel, total_atoms_thousands) for control, value in values]


def write_canonical_csv(path: str | Path, rows: list[HistoricalHallRow]) -> None:
    """Write the generic Hall CSV schema plus provenance columns.

    ``shots=0`` explicitly means unavailable in this figure-level release; it
    must not be interpreted as a zero-shot measurement.
    """
    fields = ["interaction", "interaction_error", "synthetic_tunnelling", "synthetic_tunnelling_error", "flux",
              "hall_imbalance", "standard_error", "shots", "source_figure", "observable_transform"]
    with Path(path).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for item in rows:
            writer.writerow({"interaction": item.interaction, "interaction_error": item.interaction_error,
                             "synthetic_tunnelling": item.synthetic_tunnelling,
                             "synthetic_tunnelling_error": item.synthetic_tunnelling_error, "flux": item.flux,
                             "hall_imbalance": item.hall_value, "standard_error": item.standard_error, "shots": 0,
                             "source_figure": item.source_figure, "observable_transform": item.observable_transform})


def observable_transforms_in_csv(path: str | Path) -> set[str]:
    """Return nonempty transform labels from an optional provenance column."""
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or "observable_transform" not in reader.fieldnames:
            return set()
        return {row["observable_transform"].strip() for row in reader if row.get("observable_transform", "").strip()}
