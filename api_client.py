from __future__ import annotations

from typing import Any

import requests

from config import (
    Settings,
    save_device_api_key
)


class ApiError(RuntimeError):
    pass


class EnergyMonitorClient:

    def __init__(
        self,
        settings: Settings
    ):

        self.settings = settings

        self.session = requests.Session()

        self.session.headers.update(
            {
                "Content-Type":
                    "application/json"
            }
        )

    # ======================================================
    # HEALTH CHECK
    # ======================================================

    def health(self) -> dict[str, Any]:

        response = self.session.get(
            (
                f"{self.settings.base_url}"
                "/api/v1/health"
            ),

            timeout=10
        )

        response.raise_for_status()

        return response.json()

    # ======================================================
    # CADASTRO DO DISPOSITIVO
    # ======================================================

    def register_device(self) -> str:

        if not self.settings.admin_api_key:

            raise ApiError(
                "ADMIN_API_KEY não configurada."
            )

        payload = {

            "device_id":
                self.settings.device_id,

            "name":
                self.settings.device_name,

            "nominal_voltage":
                self.settings.nominal_voltage
        }

        response = self.session.post(

            (
                f"{self.settings.base_url}"
                "/api/v1/devices"
            ),

            headers={
                "X-Admin-Key":
                    self.settings.admin_api_key
            },

            json=payload,

            timeout=10
        )

        # Cadastro realizado.

        if response.status_code == 201:

            data = response.json()

            api_key = data.get(
                "api_key"
            )

            if not api_key:

                raise ApiError(
                    "A API cadastrou o dispositivo, "
                    "mas não retornou a API Key."
                )

            # Salva automaticamente no .env.

            save_device_api_key(
                api_key
            )

            return api_key

        # Dispositivo já existe.

        if response.status_code == 409:

            raise ApiError(
                "O dispositivo já existe. "
                "Coloque a DEVICE_API_KEY existente "
                "no .env ou faça a rotação da chave."
            )

        raise ApiError(
            f"Falha ao cadastrar dispositivo "
            f"({response.status_code}): "
            f"{response.text}"
        )

    # ======================================================
    # ENVIO INDIVIDUAL
    # ======================================================

    def send_measurement(
        self,
        measurement: dict[str, Any]
    ) -> dict[str, Any]:

        api_key = (
            self.settings.device_api_key
        )

        if not api_key:

            raise ApiError(
                "DEVICE_API_KEY não configurada."
            )

        response = self.session.post(

            (
                f"{self.settings.base_url}"
                "/api/v1/measurements"
            ),

            headers={
                "X-API-Key":
                    api_key
            },

            json=measurement,

            timeout=10
        )

        if not response.ok:

            raise ApiError(
                f"Falha ao enviar medição "
                f"({response.status_code}): "
                f"{response.text}"
            )

        return response.json()

    # ======================================================
    # ENVIO EM LOTE
    # ======================================================

    def send_batch(
        self,
        device_id: str,
        measurements: list[
            dict[str, Any]
        ]
    ) -> dict[str, Any]:

        api_key = (
            self.settings.device_api_key
        )

        if not api_key:

            raise ApiError(
                "DEVICE_API_KEY não configurada."
            )

        payload = {

            "device_id":
                device_id,

            "measurements":
                measurements
        }

        response = self.session.post(

            (
                f"{self.settings.base_url}"
                "/api/v1/measurements/batch"
            ),

            headers={
                "X-API-Key":
                    api_key
            },

            json=payload,

            timeout=20
        )

        if not response.ok:

            raise ApiError(
                f"Falha ao enviar lote "
                f"({response.status_code}): "
                f"{response.text}"
            )

        return response.json()