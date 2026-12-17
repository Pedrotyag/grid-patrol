# grid-patrol

Mini-simulador de patrulha multiagente em grade, construído atividade por atividade como estudo de
mestrado sobre coordenação de enxames de drones para monitoramento persistente.

Cada atividade acrescenta um conceito de pesquisa (ociosidade, regime permanente, escala com a frota)
e um de Python, e é casada com um artigo clássico da área.

## Atividades

| Pasta | Tema | Leitura associada |
|---|---|---|
| `activity-01` | Passeio aleatório de um drone; ociosidade média e máxima | Portugal & Rocha (2011) |
| `activity-02` | Aleatória contra ciclo em zigue-zague | Portugal & Rocha (2011) |
| `activity-03` | Frota de K drones no mesmo ciclo: espaçada, agrupada e aleatória | Machado et al. (2002) |
| `activity-04` | Regra reativa (vizinho mais ocioso) e falha de drones | Machado et al. (2002) |
| `activity-04b` | Regra reativa com memória própria e alcance de comunicação | Machado et al. (2002) |
| `activity-05` | Ciclo único contra partição num mapa com duas áreas afastadas | Chevaleyre (2004) |

Em cada pasta:

- `enunciado.pdf`: o que a atividade pede (o `.tex` ao lado é a fonte);
- `palpite.txt`: a previsão escrita antes de simular;
- `simulator.py`: o código (na atividade 1, `ociosidade.py`);
- `resultado.txt`: as respostas depois de rodar, incluindo os erros do palpite.

A atividade 1 tem só o enunciado e o código; o palpite e o resultado passaram a ser registrados a partir da atividade 2.

O plano das próximas atividades está em [ROADMAP.md](ROADMAP.md). O CURUPIRA citado ali é o
simulador completo do projeto de pesquisa, que este repositório pretende reproduzir em escala pequena.

## Como rodar

Requer Python 3.10 ou mais novo.

```bash
uv venv --python 3.12
uv pip install numpy matplotlib
.venv/bin/python activity-03/simulator.py
```

## Uso de IA

- Os enunciados e as revisões foram escritos com o Claude, atuando como tutor.
- As funções de gráfico e de animação foram escritas com o GitHub Copilot.
- A lógica de simulação (estratégias, drone, laço de simulação, resumo) e as respostas são do autor.

## Estado

Material de estudo em andamento. O código das primeiras atividades tem pendências conhecidas
(faltam testes, e parte dos nomes ainda não segue a PEP 8); elas são corrigidas nas atividades seguintes.
