from __future__ import annotations

import os
import time
from typing import Any

from api_client import (
    ApiError,
    EnergyMonitorClient
)

from config import load_settings

from generator import (
    MeasurementGenerator,
    make_timestamp
)

from scenarios import choose_scenario


BANNER = r"""
==========================================================
             ENERGY MONITOR - SIMULADOR
==========================================================

 Simulador do dispositivo ESP32 para o projeto PIBIC.

 O programa gera medições elétricas e envia os dados
 para a API como se fossem enviados pela placa real.

==========================================================
"""


# ==========================================================
# UTILIDADES
# ==========================================================

def clear_screen() -> None:

    os.system(
        "cls"
        if os.name == "nt"
        else "clear"
    )


def build_payload(
    settings,
    generated,
    sequence: int,
    timestamp: str
) -> dict[str, Any]:

    return {

        "device_id":
            settings.device_id,

        "sequence":
            sequence,

        "measured_at":
            timestamp,

        "voltage_rms":
            generated.voltage_rms,

        "current_rms":
            generated.current_rms,

        "frequency_hz":
            generated.frequency_hz,

        "phase_angle_deg":
            generated.phase_angle_deg,

        "firmware_version":
            settings.firmware_version
    }


def print_measurement(
    measurement: dict[str, Any],
    status: str = ""
) -> None:

    print(

        f"[{measurement['measured_at']}] "

        f"V={measurement['voltage_rms']:7.2f} V | "

        f"I={measurement['current_rms']:6.2f} A | "

        f"F={measurement['frequency_hz']:6.3f} Hz | "

        f"θ={measurement['phase_angle_deg']:6.2f}°"

        f"{status}"
    )


# ==========================================================
# API + DISPOSITIVO
# ==========================================================

def ensure_api_and_device(
    client: EnergyMonitorClient,
    settings
) -> bool:

    print()

    # ------------------------------------------------------
    # Testa API
    # ------------------------------------------------------

    try:

        health = client.health()

        print(
            "API: OK"
        )

        print(
            f"Aplicação: "
            f"{health.get('application', 'Energy Monitor API')}"
        )

    except Exception as exc:

        print(
            "\nERRO: não foi possível acessar a API."
        )

        print(
            f"Detalhes: {exc}"
        )

        return False

    # ------------------------------------------------------
    # Já possui API Key?
    # ------------------------------------------------------

    if settings.device_api_key:

        print(
            f"Device: {settings.device_id}"
        )

        print(
            "API Key: configurada ✓"
        )

        return True

    # ------------------------------------------------------
    # Tenta cadastrar automaticamente
    # ------------------------------------------------------

    print(
        "\nDEVICE_API_KEY não encontrada."
    )

    print(
        "Tentando cadastrar o dispositivo..."
    )

    try:

        api_key = (
            client.register_device()
        )

        print()
        print(
            "Dispositivo cadastrado "
            "com sucesso! ✓"
        )

        print(
            f"Device ID: "
            f"{settings.device_id}"
        )

        print(
            f"API Key: "
            f"{api_key}"
        )

        print(
            "\nA chave foi salva "
            "automaticamente no .env."
        )

        return True

    except ApiError as exc:

        print(
            f"\nERRO: {exc}"
        )

        return False


# ==========================================================
# MODO TEMPO REAL
# ==========================================================

def realtime_mode(
    client: EnergyMonitorClient,
    settings,
    scenario: str
) -> None:

    generator = MeasurementGenerator(
        settings.nominal_voltage
    )

    sequence = 1

    print()

    print(
        "=" * 60
    )

    print(
        f" MODO TEMPO REAL"
    )

    print(
        f" Cenário: {scenario.upper()}"
    )

    print(
        f" Intervalo: "
        f"{settings.interval_seconds:g} segundo(s)"
    )

    print(
        " Pressione Ctrl+C para parar."
    )

    print(
        "=" * 60
    )

    print()

    try:

        while True:

            # Gera medição.

            generated = generator.generate(
                scenario,
                sequence
            )

            # Timestamp.

            timestamp = make_timestamp(
                settings.timezone_offset
            )

            # Monta JSON.

            payload = build_payload(
                settings,
                generated,
                sequence,
                timestamp
            )

            try:

                response = (
                    client.send_measurement(
                        payload
                    )
                )

                print_measurement(
                    payload,
                    " | enviado ✓"
                )

                # API pode retornar o status da medição.

                anomaly_status = (
                    response.get(
                        "anomaly_status"
                    )
                )

                if anomaly_status:

                    print(
                        f"             "
                        f"status API: "
                        f"{anomaly_status}"
                    )

                sequence += 1

            except ApiError as exc:

                print_measurement(
                    payload,
                    f" | ERRO: {exc}"
                )

            time.sleep(
                settings.interval_seconds
            )

    except KeyboardInterrupt:

        print()
        print(
            "Simulação encerrada."
        )


# ==========================================================
# DATASET
# ==========================================================

def dataset_mode(
    client: EnergyMonitorClient,
    settings,
    scenario: str
) -> None:

    generator = MeasurementGenerator(
        settings.nominal_voltage
    )

    # ------------------------------------------------------
    # Quantidade
    # ------------------------------------------------------

    while True:

        raw = input(
            "\nQuantidade de amostras "
            "(1-100000, 0 para cancelar): "
        ).strip()

        try:

            total = int(raw)

        except ValueError:

            print(
                "Informe um número inteiro."
            )

            continue

        if total == 0:

            return

        if 1 <= total <= 100000:

            break

        print(
            "A quantidade deve estar "
            "entre 1 e 100000."
        )

    # ------------------------------------------------------
    # Intervalo
    # ------------------------------------------------------

    raw_interval = input(

        f"Intervalo entre amostras "
        f"em segundos "
        f"[padrão "
        f"{settings.interval_seconds:g}]: "

    ).strip()

    try:

        interval = (
            float(raw_interval)
            if raw_interval
            else settings.interval_seconds
        )

    except ValueError:

        interval = (
            settings.interval_seconds
        )

        print(
            "Intervalo inválido. "
            "Usando valor do .env."
        )

    # ------------------------------------------------------
    # Configuração
    # ------------------------------------------------------

    batch_size = min(
        settings.batch_size,
        500
    )

    print()

    print(
        "=" * 60
    )

    print(
        " GERANDO DATASET"
    )

    print(
        f" Cenário: {scenario.upper()}"
    )

    print(
        f" Amostras: {total}"
    )

    print(
        f" Tamanho do lote: {batch_size}"
    )

    print(
        "=" * 60
    )

    print()

    generated_count = 0

    # ------------------------------------------------------
    # Geração
    # ------------------------------------------------------

    while generated_count < total:

        current_batch_size = min(
            batch_size,
            total - generated_count
        )

        batch = []

        for index in range(
            current_batch_size
        ):

            sequence = (
                generated_count
                + index
                + 1
            )

            generated = (
                generator.generate(
                    scenario,
                    sequence
                )
            )

            # Coloca as medições em uma
            # sequência temporal.

            seconds_from_now = -int(
                (
                    total
                    - sequence
                )
                * interval
            )

            timestamp = make_timestamp(
                settings.timezone_offset,
                seconds_from_now
            )

            payload = build_payload(
                settings,
                generated,
                sequence,
                timestamp
            )

            batch.append(
                payload
            )

        # --------------------------------------------------
        # Envia lote
        # --------------------------------------------------

        try:

            response = (
                client.send_batch(
                    settings.device_id,
                    batch
                )
            )

            generated_count += (
                current_batch_size
            )

            created = response.get(
                "created_count",
                "?"
            )

            duplicates = response.get(
                "duplicate_count",
                "?"
            )

            print(

                f"Enviado: "
                f"{generated_count}/{total}"
                f" | criadas={created}"
                f" | duplicadas={duplicates}"
            )

        except ApiError as exc:

            print()
            print(
                f"ERRO ao enviar lote:"
            )

            print(
                exc
            )

            print(
                "\nDataset interrompido."
            )

            return

    print()
    print(
        "Dataset enviado com sucesso! ✓"
    )


# ==========================================================
# MAIN
# ==========================================================

def main() -> None:

    clear_screen()

    print(
        BANNER
    )

    settings = load_settings()

    client = EnergyMonitorClient(
        settings
    )

    print(
        f"API:       "
        f"{settings.base_url}"
    )

    print(
        f"Device ID: "
        f"{settings.device_id}"
    )

    print(
        f"Firmware:  "
        f"{settings.firmware_version}"
    )

    # ------------------------------------------------------
    # API + dispositivo
    # ------------------------------------------------------

    if not ensure_api_and_device(
        client,
        settings
    ):

        input(
            "\nPressione ENTER para sair..."
        )

        return

    # ------------------------------------------------------
    # Menu
    # ------------------------------------------------------

    while True:

        print()

        print(
            "=" * 60
        )

        print(
            " MENU PRINCIPAL"
        )

        print(
            "=" * 60
        )

        print(
            "1 - Simulação em tempo real"
        )

        print(
            "2 - Gerar e enviar dataset"
        )

        print(
            "3 - Testar conexão com a API"
        )

        print(
            "0 - Sair"
        )

        option = input(
            "\nEscolha: "
        ).strip()

        # --------------------------------------------------
        # Sair
        # --------------------------------------------------

        if option == "0":

            print(
                "\nEncerrando simulador."
            )

            return

        # --------------------------------------------------
        # Health
        # --------------------------------------------------

        if option == "3":

            try:

                health = (
                    client.health()
                )

                print()
                print(
                    "API funcionando ✓"
                )

                print(
                    health
                )

            except Exception as exc:

                print()
                print(
                    f"Erro: {exc}"
                )

            continue

        # --------------------------------------------------
        # Simulação / Dataset
        # --------------------------------------------------

        if option not in {
            "1",
            "2"
        }:

            print(
                "Opção inválida."
            )

            continue

        scenario = (
            choose_scenario()
        )

        if scenario is None:

            continue

        if option == "1":

            realtime_mode(
                client,
                settings,
                scenario
            )

        else:

            dataset_mode(
                client,
                settings,
                scenario
            )


if __name__ == "__main__":
    main()