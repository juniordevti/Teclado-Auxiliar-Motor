# RhythmScope Keyboard Visualizer

[![CI](https://github.com/juniordevti/Teclado-Auxiliar-Motor/actions/workflows/ci.yml/badge.svg)](https://github.com/juniordevti/Teclado-Auxiliar-Motor/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-black)

Visualizador de teclado em tempo real feito em Python com **pygame-ce**. Cada tecla
pressionada vira feedback visual: teclado virtual iluminado, partículas, ondas de energia
e um painel que mede sua velocidade de digitação (teclas/s, WPM, pico e total).

## Funcionalidades

- Teclado virtual sincronizado com o teclado físico
- Sistema de partículas independente da taxa de quadros, com limite de memória
- Medição de velocidade em janela deslizante: teclas/s, WPM, pico e total de teclas
- Classificação por nível: `LENTO` → `NORMAL` → `RÁPIDO` → `INSANO` → `GODLIKE`
- Energia suavizada que sobe ao digitar e decai quando você para
- Janela redimensionável e modo tela cheia
- Dois modos de captura: **global** (em todo o sistema) ou **window** (só com a janela em foco)

## Instalação

Requer Python 3.10 ou superior.

```bash
git clone https://github.com/juniordevti/Teclado-Auxiliar-Motor.git
cd Teclado-Auxiliar-Motor
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -e .
```

## Uso

```bash
rhythmscope                 # comando instalado
python -m rhythmscope       # como módulo
python main.py              # compatível com a forma antiga
```

| Opção | Descrição | Padrão |
| --- | --- | --- |
| `--width`, `--height` | Tamanho da janela (mínimo 800x600) | `1400` x `850` |
| `--fullscreen` | Abre em tela cheia | desligado |
| `--fps` | Limite de quadros por segundo | `60` |
| `--capture {global,window}` | Captura em todo o sistema ou só com a janela em foco | `global` |
| `--show-fps` | Mostra o contador de FPS | desligado |
| `--log-level` | `DEBUG`, `INFO`, `WARNING` ou `ERROR` | `INFO` |
| `--version` | Mostra a versão | |

`ESC` ou fechar a janela encerra o programa.

> **Privacidade:** no modo `global` o programa escuta o teclado do sistema inteiro (via
> `pynput`) para que funcione mesmo com outra janela em foco (ex.: durante uma live).
> Nada do que é digitado é salvo, enviado ou registrado em log; o texto só existe em memória
> enquanto o programa está aberto. Se preferir, use `--capture window`.
> No macOS é preciso conceder permissão de *Monitoramento de Entrada* ao terminal.

## Arquitetura

```text
rhythmscope/
├── cli.py            # argparse → Settings, logging, tratamento de erros
├── app.py            # ciclo de vida e loop principal (entrada → atualização → render)
├── config.py         # Settings validadas, tema, layout do teclado e níveis de velocidade
├── input_sources.py  # fontes de entrada (pynput global / eventos pygame) → KeyEvent
├── metrics.py        # métricas de digitação (lógica pura, testável)
├── text_buffer.py    # buffer de texto com tamanho limitado
├── particles.py      # sistema de partículas baseado em delta-time
└── renderer.py       # todo o desenho; recebe um FrameState imutável por quadro
```

Decisões principais:

- **Segurança entre threads.** O `pynput` executa os callbacks em outra thread. Eles apenas
  enfileiram `KeyEvent`s em uma `queue.SimpleQueue`, e o loop principal consome a fila. Todo
  o estado é lido e alterado por uma única thread.
- **Separar lógica e renderização.** Métricas, buffer de texto e regras de entrada não
  dependem de vídeo e são testados de forma isolada. O renderer só lê um `FrameState`.
- **Desempenho.** Fontes, rótulos das teclas e superfícies de brilho são criados uma vez
  só. As partículas são desenhadas em uma única camada alfa reutilizada, em vez de criar
  uma `Surface` por partícula a cada quadro.
- **Independência de FPS.** Movimento, decaimento e suavização usam delta-time, então a
  animação tem a mesma velocidade a 30 ou a 240 FPS.

## Desenvolvimento

```bash
pip install -e ".[dev]"
pytest --cov=rhythmscope   # testes (rodam sem tela: SDL_VIDEODRIVER=dummy)
ruff check . && ruff format --check .
mypy rhythmscope           # modo strict
```

O CI (GitHub Actions) roda lint, checagem de tipos e testes no Ubuntu e no Windows com
Python 3.10, 3.12 e 3.13.

## Roadmap

- Efeitos sonoros
- Layouts de teclado adicionais (ABNT2, numérico)
- Temas configuráveis por arquivo
- Exportação de estatísticas da sessão

## Autor

**ŇỮĆŁΞΔŘΔ¡̳Ň - Junior TI**. Projeto criado para estudo de programação gráfica,
eventos de teclado e animação em tempo real com Python.
