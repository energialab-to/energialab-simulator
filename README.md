# Energy Monitor Simulator

Simulador da placa ESP32 do projeto PIBIC Energy Monitor.

O objetivo deste projeto é reproduzir, em software, o comportamento de uma
placa de monitoramento elétrico enviando medições para a API Energy Monitor.

O simulador gera:

- Tensão RMS
- Corrente RMS
- Frequência
- Ângulo de defasagem

e envia os dados para a API utilizando a mesma estrutura prevista para a
ESP32 real.

---

# Requisitos

- Windows 10 ou Windows 11
- Python 3.12
- API Energy Monitor em execução

---

# Estrutura

```text
energy-monitor-simulator/
│
├── main.py
├── config.py
├── api_client.py
├── generator.py
├── scenarios.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md