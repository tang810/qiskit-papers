"""A fail-safe sequence representation: compilation produces metadata, never device instructions."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
import json


@dataclass(frozen=True)
class Pulse:
    channel: str
    start_us: float
    duration_us: float
    phase_deg: float = 0.0
    label: str = "drive"


def compile_sequence(kind: str, evolution_us: float) -> dict:
    if kind not in {"rabi", "ramsey", "echo"}:
        raise ValueError("kind must be rabi, ramsey, or echo")
    if evolution_us < 0:
        raise ValueError("evolution_us must be non-negative")
    pi2 = 1.0
    if kind == "rabi":
        pulses = [Pulse("microwave", 0.0, evolution_us, label="rabi_drive")]
    elif kind == "ramsey":
        pulses = [Pulse("microwave", 0.0, pi2, label="pi_over_2"), Pulse("microwave", pi2 + evolution_us, pi2, phase_deg=0, label="pi_over_2")]
    else:
        pulses = [Pulse("microwave", 0.0, pi2, label="pi_over_2"), Pulse("microwave", pi2 + evolution_us / 2, 2 * pi2, label="pi"),
                  Pulse("microwave", 3 * pi2 + evolution_us, pi2, label="pi_over_2")]
    ordered = sorted(pulses, key=lambda item: item.start_us)
    for left, right in zip(ordered, ordered[1:]):
        if left.channel == right.channel and left.start_us + left.duration_us > right.start_us:
            raise ValueError("overlapping pulses on one channel")
    payload = {"kind": kind, "evolution_us": evolution_us, "pulses": [asdict(pulse) for pulse in ordered],
               "execution": "not_authorized", "requires_human_approval": True}
    payload["sequence_sha256"] = sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    return payload
