# EnergiaLab — Simulador

Simulador da placa ESP32 do projeto EnergiaLab. Reproduz, em software, o
comportamento de uma placa de monitoramento elétrico, gerando medições e
enviando os dados para a API com a mesma estrutura prevista para a ESP32 real.

> Parte do projeto **EnergiaLab** — plataforma inteligente para
> monitoramento, análise e visualização de parâmetros de qualidade da energia
> elétrica utilizando dispositivo de baixo custo.

O simulador gera:

- Tensão RMS
- Corrente RMS
- Frequência
- Ângulo de defasagem

e envia os dados para a API, que valida, processa, armazena e disponibiliza
as medições para o dashboard.

## Tecnologias

- Python 3.12
- `requests`
- `python-dotenv`

## Cenários de simulação

O simulador reproduz diferentes condições de funcionamento da rede elétrica:

| Cenário | Comportamento simulado |
| --- | --- |
| Funcionamento normal | Medições estáveis dentro das faixas nominais (ex.: 220 V e 60 Hz) |
| Subtensão | Quedas nos níveis de tensão RMS, abaixo do limite de conformidade |
| Sobretensão | Elevação nos níveis de tensão RMS |
| Sobrecarga | Picos de corrente RMS, acima da capacidade nominal |
| Frequência fora do padrão | Oscilações acentuadas na frequência da rede |
| Instabilidade / oscilação | Variações rápidas e intermitentes nos parâmetros |

## Requisitos

- Python 3.12
- API EnergiaLab em execução (veja o
  [backend](https://github.com/pibic-qualidade-energia/energy-monitor-backend))

## Como rodar

Instale as dependências:

```bash
pip install -r requirements.txt
```

Crie o arquivo de ambiente:

```bash
cp .env.example .env
```

No PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure no `.env` a URL da API e as chaves de autenticação:

```env
BASE_URL=http://localhost:8000
ADMIN_API_KEY=mesma-chave-ADMIN_API_KEY-da-API
DEVICE_API_KEY=
```

Na primeira execução, `DEVICE_API_KEY` pode ficar vazia: o simulador tenta
cadastrar o dispositivo automaticamente na API e salva a chave gerada no
`.env`. A chave completa só é retornada no cadastro ou na rotação, então
guarde-a — ela não pode ser recuperada depois.

Execute o simulador:

```bash
python main.py
```

No menu, escolha um cenário de simulação e o modo de envio:

1. **Simulação em tempo real** — envia medições uma a uma, no intervalo
   configurado em `INTERVAL_SECONDS` (padrão: 2 segundos).
2. **Envio em lote** — acumula medições e envia em lotes de até
   `BATCH_SIZE` por requisição (a API aceita no máximo 500).

As medições exibidas no terminal mostram tensão, corrente, frequência e
ângulo de fase, por exemplo:

```text
[2026-06-28T10:30:00-03:00] V= 221.70 V | I=  2.35 A | F=60.020 Hz | θ= 18.40°
```

## Configuração

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `BASE_URL` | `http://localhost:8000` | URL da API |
| `DEVICE_ID` | `ESP32-001` | Identificador do dispositivo simulado |
| `DEVICE_NAME` | `Simulador ESP32` | Nome do dispositivo |
| `NOMINAL_VOLTAGE` | `220` | Tensão nominal da rede (V) |
| `FIRMWARE_VERSION` | `1.0.0` | Versão de firmware informada nas medições |
| `ADMIN_API_KEY` | — | Chave administrativa da API (para cadastrar o dispositivo) |
| `DEVICE_API_KEY` | — | Chave do dispositivo (preenchida automaticamente no cadastro) |
| `INTERVAL_SECONDS` | `2` | Intervalo entre medições no modo tempo real |
| `BATCH_SIZE` | `20` | Medições por requisição em lote (máximo 500) |
| `TIMEZONE_OFFSET` | `-03:00` | Fuso horário das medições (Palmas/TO) |

## Estrutura

```text
energy-monitor-simulator/
├── main.py          # menu, modos de simulação e envio
├── config.py        # carregamento das configurações do .env
├── api_client.py    # comunicação HTTP com a API
├── generator.py     # geração das medições elétricas
├── scenarios.py     # cenários de operação simulados
├── requirements.txt
├── .env.example
└── README.md
```

## Repositórios do projeto

- [energy-monitor-backend](https://github.com/pibic-qualidade-energia/energy-monitor-backend) — API FastAPI
- [energy-monitor-simulator](https://github.com/pibic-qualidade-energia/energy-monitor-simulator) — simulador da placa ESP32 (este repositório)
- [energy-monitor-dashboard](https://github.com/pibic-qualidade-energia/energy-monitor-dashboard) — dashboard em Next.js

## Sobre o projeto

Projeto de iniciação científica (PIBIC) **“Plataforma inteligente para
monitoramento, análise e visualização de parâmetros de qualidade da energia
elétrica utilizando dispositivo de baixo custo”**, desenvolvido no Centro
Universitário Católica do Tocantins (UniCatólica-TO), em Palmas-TO, com
vigência de 2025 a 2026.

- Orientador: Neuton Pereira Melo Junior
- Linha de pesquisa: Engenharia de Software

## Licença

MIT — veja o arquivo [LICENSE](LICENSE).
