from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE)


@dataclass(frozen=True)
class Settings:
    base_url: str
    device_id: str
    device_name: str
    nominal_voltage: float
    firmware_version: str

    admin_api_key: str
    device_api_key: str

    interval_seconds: float
    batch_size: int
    timezone_offset: str


def load_settings() -> Settings:
    """
    Carrega as configurações do arquivo .env.
    """

    batch_size = int(
        os.getenv("BATCH_SIZE", "20")
    )

    # A API permite no máximo 500 medições por lote.
    batch_size = max(1, min(batch_size, 500))

    return Settings(
        base_url=os.getenv(
            "BASE_URL",
            "http://localhost:8000"
        ).rstrip("/"),

        device_id=os.getenv(
            "DEVICE_ID",
            "ESP32-001"
        ),

        device_name=os.getenv(
            "DEVICE_NAME",
            "Simulador ESP32"
        ),

        nominal_voltage=float(
            os.getenv(
                "NOMINAL_VOLTAGE",
                "220"
            )
        ),

        firmware_version=os.getenv(
            "FIRMWARE_VERSION",
            "1.0.0"
        ),

        admin_api_key=os.getenv(
            "ADMIN_API_KEY",
            ""
        ),

        device_api_key=os.getenv(
            "DEVICE_API_KEY",
            ""
        ),

        interval_seconds=float(
            os.getenv(
                "INTERVAL_SECONDS",
                "2"
            )
        ),

        batch_size=batch_size,

        timezone_offset=os.getenv(
            "TIMEZONE_OFFSET",
            "-03:00"
        ),
    )


def save_device_api_key(api_key: str) -> None:
    """
    Salva a API Key do dispositivo dentro do .env.

    A API retorna a chave completa somente no cadastro
    ou na rotação da chave.
    """

    if not ENV_FILE.exists():
        raise FileNotFoundError(
            "Arquivo .env não encontrado."
        )

    lines = ENV_FILE.read_text(
        encoding="utf-8"
    ).splitlines()

    found = False
    new_lines = []

    for line in lines:

        if line.startswith("DEVICE_API_KEY="):

            new_lines.append(
                f"DEVICE_API_KEY={api_key}"
            )

            found = True

        else:

            new_lines.append(line)

    if not found:

        new_lines.append(
            f"DEVICE_API_KEY={api_key}"
        )

    ENV_FILE.write_text(
        "\n".join(new_lines) + "\n",
        encoding="utf-8"
    )