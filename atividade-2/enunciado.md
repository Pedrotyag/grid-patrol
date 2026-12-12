Entendo, e é justo: se você quer aprender o jeito padrão, quem precisa mostrar o padrão sou eu. Daqui para frente, os enunciados dizem a estrutura exata e você escreve o corpo.

Sobre as classes: usar classes não foi erro. A regra prática é esta:

- **Classe para o que tem comportamento e varia**, como as estratégias: cada uma decide o próximo passo de um jeito.
- **Array numpy para dados em massa**, como a grade: são só números, sem comportamento.

O `Cell` era um dado vestido de objeto; por isso ficou lento.

---

## Exercício 2: aleatório contra zigue-zague

**Objetivo.** Comparar duas estratégias para um drone numa grade de 10×10: a sua aleatória e um percurso fixo que passa por todas as células e volta ao início.

### Antes de programar: palpite no caderno

Para o zigue-zague, sem simular:

1. Qual será a ociosidade média?
2. E a máxima?
3. Quantas vezes melhor que o aleatório (média ~220)?
4. Algum drone sozinho pode fazer melhor que isso? Por quê?

### Arquivo

Crie um `simulador.py` novo. O `ociosidade.py` fica como histórico; não apague.

### Estrutura, de cima para baixo

**1. Parâmetros no topo**, em maiúsculas:

```python
N = 10
PASSOS = 10_000
DESCARTE = 3_000
SEMENTES = [0, 1, 2]
```

**2. Uma função auxiliar:**

```python
def vizinhos(pos: tuple, n: int) -> list[tuple]:
    """Devolve as posições válidas acima, abaixo, à esquerda e à direita de pos."""
```

**3. As estratégias como classes, todas com o mesmo método `proxima`:**

```python
class Aleatoria:
    def __init__(self, rng):
        ...
    def proxima(self, pos: tuple, grade) -> tuple:
        """Sorteia um vizinho de pos."""

class ZigueZague:
    def __init__(self, n: int):
        # monta self.rota (lista com as n*n posições, em ordem) e self.i = 0
        ...
    def proxima(self, pos: tuple, grade) -> tuple:
        """Devolve a próxima posição da rota, voltando ao início no fim."""
```

Este é o padrão importante. A simulação só chama `estrategia.proxima(...)` e não sabe qual estratégia está rodando. Criar uma estratégia nova vira escrever uma classe nova, sem mexer na simulação. É assim que o CURUPIRA funciona por dentro.

**A rota do zigue-zague.** Ela precisa ser um ciclo: a última posição tem de ser vizinha da primeira. Use a coluna 0 como corredor de volta:

- A linha 0 vai da coluna 0 até a 9.
- As linhas de 1 a 9 andam em zigue-zague só pelas colunas 9 a 1: as linhas ímpares vão da 9 até a 1, as pares da 1 até a 9.
- A linha 9 termina em (9, 1). Dali o drone passa para (9, 0) e sobe pela coluna 0 até (1, 0).
- Do (1, 0), o próximo passo é (0, 0): o ciclo fecha.

Depois de montar a rota, confira com `assert`, que faz o programa parar se a condição for falsa:

```python
assert len(rota) == n * n                    # passa por todas as células
assert len(set(rota)) == n * n               # nenhuma repetida
# e cada posição é vizinha da seguinte, incluindo a última com a primeira
```

A terceira verificação fica para você escrever. Duas posições são vizinhas quando `abs(a[0]-b[0]) + abs(a[1]-b[1]) == 1`.

**4. A simulação, que serve para qualquer estratégia:**

```python
def simular(estrategia, n: int, passos: int, inicio=(0, 0)) -> dict:
    """Roda a missão e devolve {'media_t': array, 'max_t': array}."""
```

Por dentro:

- `grade = np.zeros((n, n), dtype=int)`.
- Laço `for passo in range(passos)`, e em cada passo, nesta ordem:
  1. `grade += 1`
  2. `pos = estrategia.proxima(pos, grade)`
  3. `grade[pos] = 0`
  4. guardar `grade.mean()` e `grade.max()`
- Nada de `print` dentro do laço.

**5. O resumo, separado da simulação:**

```python
def resumir(resultado: dict, descarte: int) -> dict:
    """Devolve {'ociosidade_media': ..., 'ociosidade_maxima': ...} ignorando os primeiros passos."""
```

- A média é a média de `media_t[descarte:]`.
- A máxima é o maior valor de `max_t[descarte:]`, o pior caso da missão depois do transitório.

**6. O bloco principal:**

```python
if __name__ == "__main__":
    ...
```

Para cada estratégia e cada semente:

- crie `rng = np.random.default_rng(semente)`;
- crie a estratégia;
- chame `simular` e depois `resumir`;
- imprima uma linha.

A saída deve sair exatamente neste formato:

```
estrategia   semente  ociosidade_media  ociosidade_maxima
aleatoria    0        ...               ...
aleatoria    1        ...               ...
aleatoria    2        ...               ...
ziguezague   0        ...               ...
...
```

Dica: `f"{nome:<12} {semente:<8} {media:<17.1f} {maxima}"` alinha as colunas.

**7. Uma figura**, com a semente 0, dois painéis um embaixo do outro:

- em cima, `media_t` das duas estratégias no mesmo eixo, com legenda;
- embaixo, `max_t` das duas.

Sem `marker`.

### Dicas de Python

- `rng.choice` não sorteia direto de uma lista de tuplas. Use `lista[rng.integers(len(lista))]`.
- `self.i = (self.i + 1) % len(self.rota)` faz o índice voltar a 0 no fim da rota.
- Guarde as medidas numa lista e converta com `np.array(...)` no fim da simulação.

### Depois de rodar, responda

1. O palpite bateu?
2. Por que as três sementes dão o mesmo resultado no zigue-zague?
3. Releia a conclusão do survey: o ciclo único foi a melhor estratégia na maioria dos casos. Seu resultado concorda? E o que aconteceria com o zigue-zague se uma célula importasse mais que as outras, como a borda de desmatamento?