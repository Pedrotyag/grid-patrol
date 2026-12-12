# Roadmap do mini-simulador

Objetivo final: reproduzir, com código meu, um resultado central do CURUPIRA.
Não é reescrever o CURUPIRA inteiro (27 estratégias, ~8.500 linhas), e sim a espinha:
entrega de informação à base sob comunicação limitada.

## Fase 1: exercícios (um arquivo por atividade, casados com a trilha de leitura)

| # | Tema | Conceito novo de pesquisa | Python novo | Leitura |
|---|------|---------------------------|-------------|---------|
| 1 | Passeio aleatório, ociosidade | transitório e regime permanente | numpy, matplotlib | Portugal & Rocha 2011 |
| 2 | Aleatória contra zigue-zague | limite inferior, pior caso contra média | classes de estratégia, rng, assert | Portugal & Rocha 2011 |
| 3 | Vários drones no mesmo ciclo | como a ociosidade escala com a frota | classe `Drone`, git | Machado 2002 |
| 4 | Regra reativa (vizinho mais ocioso) | reativo contra planejado | estratégia que lê a grade | Machado 2002 |
| 5 | Ciclo único contra partição | quando dividir o território compensa | varredura de parâmetros, CSV | Chevaleyre 2004 |
| 6 | Células com peso (borda de desmatamento) | métrica ponderada | máscaras numpy | Kaul 2012 |
| 7 | Feromônio | calibração de parâmetros | campo numpy com evaporação | Sauter 2005 |
| 8 | Base e rádio de disco | AoI de observação contra AoI de entrega | grafo de conectividade | ICMT 2017 do grupo |

## Fase 2: de exercício a projeto (a virada)

Depois do exercício 8, o código deixa de ser um arquivo por atividade e vira um pacote:

- pasta `mini/` com `mundo.py`, `estrategias/`, `metricas.py`, `experimento.py`;
- testes em `tests/` rodando com `pytest`;
- configuração de cenário em arquivo, não em constantes no topo;
- um executor que roda sementes × estratégias × cenários e grava uma tabela;
- análise e figuras em script separado, lendo só a tabela.

## Fase 3: reconstrução

1. Pêndulo: cobrir desconectado e voltar ao alcance da base a cada T passos (Kobayashi 2025).
2. Varrer T e achar o T ótimo; comparar com a lei T* do estudo 3.
3. Mapa de regimes pequeno: frota × alcance do rádio, 4 estratégias (ciclo, partição, pêndulo, feromônio).
4. Rodar o mesmo cenário no CURUPIRA e comparar os números.

Critério de fim: o mini-simulador reproduz a tendência do CURUPIRA no mesmo cenário,
ou a divergência é explicada. Nos dois casos, o resultado passa a ser defensável por mim.
