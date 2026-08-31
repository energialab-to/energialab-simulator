from __future__ import annotations

import math
import random

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass
class Measurement:
    """
    Representa uma medição elétrica.

    Esses são os dados que a placa enviaria para a API.
    """

    voltage_rms: float
    current_rms: float
    frequency_hz: float
    phase_angle_deg: float


class MeasurementGenerator:

    def __init__(
        self,
        nominal_voltage: float = 220
    ):
        self.nominal_voltage = nominal_voltage

    @staticmethod
    def _noise(
        value: float,
        percentage: float
    ) -> float:

        return value * (
            1 + random.uniform(
                -percentage,
                percentage
            )
        )

    # ======================================================
    # NORMAL
    # ======================================================

    def normal(self) -> Measurement:

        voltage = self._noise(
            self.nominal_voltage,
            0.015
        )

        current = self._noise(
            5.0,
            0.08
        )

        frequency = self._noise(
            60.0,
            0.0008
        )

        phase = self._noise(
            18.0,
            0.08
        )

        return Measurement(
            voltage_rms=round(
                voltage,
                2
            ),

            current_rms=round(
                max(current, 0.1),
                2
            ),

            frequency_hz=round(
                frequency,
                3
            ),

            phase_angle_deg=round(
                phase,
                2
            )
        )

    # ======================================================
    # SUBTENSÃO
    # ======================================================

    def subtensao(self) -> Measurement:

        voltage = random.uniform(
            190.0,
            200.0
        )

        current = self._noise(
            5.0,
            0.10
        )

        frequency = self._noise(
            60.0,
            0.001
        )

        phase = self._noise(
            20.0,
            0.10
        )

        return Measurement(
            voltage_rms=round(
                voltage,
                2
            ),

            current_rms=round(
                max(current, 0.1),
                2
            ),

            frequency_hz=round(
                frequency,
                3
            ),

            phase_angle_deg=round(
                phase,
                2
            )
        )

    # ======================================================
    # SOBRETENSÃO
    # ======================================================

    def sobretensao(self) -> Measurement:

        voltage = random.uniform(
            235.0,
            245.0
        )

        current = self._noise(
            5.0,
            0.10
        )

        frequency = self._noise(
            60.0,
            0.001
        )

        phase = self._noise(
            20.0,
            0.10
        )

        return Measurement(
            voltage_rms=round(
                voltage,
                2
            ),

            current_rms=round(
                max(current, 0.1),
                2
            ),

            frequency_hz=round(
                frequency,
                3
            ),

            phase_angle_deg=round(
                phase,
                2
            )
        )

    # ======================================================
    # SOBRECARGA
    # ======================================================

    def sobrecarga(self) -> Measurement:

        voltage = self._noise(
            self.nominal_voltage,
            0.02
        )

        current = random.uniform(
            12.0,
            18.0
        )

        frequency = self._noise(
            60.0,
            0.001
        )

        phase = random.uniform(
            25.0,
            40.0
        )

        return Measurement(
            voltage_rms=round(
                voltage,
                2
            ),

            current_rms=round(
                current,
                2
            ),

            frequency_hz=round(
                frequency,
                3
            ),

            phase_angle_deg=round(
                phase,
                2
            )
        )

    # ======================================================
    # FREQUÊNCIA
    # ======================================================

    def frequencia(self) -> Measurement:

        frequency = random.choice(
            [
                random.uniform(
                    57.0,
                    59.0
                ),

                random.uniform(
                    61.0,
                    63.0
                )
            ]
        )

        voltage = self._noise(
            self.nominal_voltage,
            0.015
        )

        current = self._noise(
            5.0,
            0.10
        )

        phase = self._noise(
            20.0,
            0.10
        )

        return Measurement(
            voltage_rms=round(
                voltage,
                2
            ),

            current_rms=round(
                max(current, 0.1),
                2
            ),

            frequency_hz=round(
                frequency,
                3
            ),

            phase_angle_deg=round(
                phase,
                2
            )
        )

    # ======================================================
    # INSTABILIDADE
    # ======================================================

    def instabilidade(
        self,
        index: int
    ) -> Measurement:

        angle = index * 0.65

        voltage = (
            self.nominal_voltage
            + 18 * math.sin(angle)
        )

        current = (
            5.0
            + 2.5 * math.sin(
                angle * 0.7
            )
        )

        frequency = (
            60.0
            + 0.7 * math.sin(
                angle * 0.45
            )
        )

        phase = (
            18.0
            + 8.0 * math.sin(
                angle * 0.8
            )
        )

        # Pequeno ruído aleatório.

        voltage += random.uniform(
            -2.0,
            2.0
        )

        current += random.uniform(
            -0.3,
            0.3
        )

        frequency += random.uniform(
            -0.05,
            0.05
        )

        phase += random.uniform(
            -0.5,
            0.5
        )

        return Measurement(
            voltage_rms=round(
                max(voltage, 1),
                2
            ),

            current_rms=round(
                max(current, 0.1),
                2
            ),

            frequency_hz=round(
                frequency,
                3
            ),

            phase_angle_deg=round(
                phase,
                2
            )
        )

    # ======================================================
    # GERADOR PRINCIPAL
    # ======================================================

    def generate(
        self,
        scenario: str,
        index: int = 0
    ) -> Measurement:

        generators = {

            "normal":
                self.normal,

            "subtensao":
                self.subtensao,

            "sobretensao":
                self.sobretensao,

            "sobrecarga":
                self.sobrecarga,

            "frequencia":
                self.frequencia,

            "instabilidade":
                lambda:
                self.instabilidade(index)
        }

        scenario = scenario.lower()

        if scenario not in generators:

            raise ValueError(
                f"Cenário desconhecido: {scenario}"
            )

        return generators[scenario]()


def parse_timezone_offset(
    value: str
) -> timezone:

    sign = -1 if value.startswith("-") else 1

    raw = value.lstrip("+-")

    hours, minutes = map(
        int,
        raw.split(":")
    )

    return timezone(
        sign * timedelta(
            hours=hours,
            minutes=minutes
        )
    )


def make_timestamp(
    offset: str,
    seconds_from_now: int = 0
) -> str:

    tz = parse_timezone_offset(
        offset
    )

    measured_at = (
        datetime.now(tz)
        + timedelta(
            seconds=seconds_from_now
        )
    )

    return measured_at.isoformat(
        timespec="seconds"
    )