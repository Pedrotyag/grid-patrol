import numpy as np
import random

N = 10
PASSOS = 10_000
DESCARTE = 3_000
SEMENTES = [0, 1, 2]



#funções auxiliares
def neighbor(pos: tuple, n: int) -> list[tuple]:
    """Devolve as posições válidas acima, abaixo, à esquerda e à direita de pos"""
    
    positions = []

    if pos[0] - 1 >= 0:
        positions.append((pos[0] - 1, pos[1]))
    if pos[0] + 1 < n:
        positions.append((pos[0] + 1, pos[1]))
    if pos[1] + 1 < n:
        positions.append((pos[0], pos[1] + 1))
    if pos[1] - 1 >= 0:
        positions.append((pos[0], pos[1] - 1))

    return positions

def plotar_metricas(
    history_1: dict,
    history_2=None,
    nome_1: str = 'Estratégia 1',
    nome_2: str = 'Estratégia 2',
    descarte: int = DESCARTE,
) -> None:
    import matplotlib.pyplot as plt

    histories = [(history_1, nome_1)]
    if history_2 is not None:
        histories.append((history_2, nome_2))

    figure, axes = plt.subplots(3, 1, figsize=(9, 10))
    summary = []
    for index, (history, name) in enumerate(histories):
        media = history['media_t']
        maxima = history['max_t']
        steps = np.arange(1, len(media) + 1)
        line_style = '-' if index == 0 else '--'
        marker = None if index == 0 else 'o'
        mark_every = max(1, len(steps) // 20)

        axes[0].plot(
            steps, media, label=name, linestyle=line_style,
            marker=marker, markevery=mark_every,
        )
        axes[1].plot(
            steps, maxima, label=name, linestyle=line_style,
            marker=marker, markevery=mark_every,
        )
        summary.append((
            name,
            np.mean(media[descarte:]),
            np.max(maxima[descarte:]),
        ))

    for axis in axes[:2]:
        axis.axvline(descarte, color='black', linestyle=':', label='Limite do descarte')

    axes[0].set_title('Ociosidade média')
    axes[0].set_ylabel('AOI médio')
    axes[0].set_xlabel('Passo')
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].set_title('Ociosidade máxima')
    axes[1].set_ylabel('AOI máximo')
    axes[1].set_xlabel('Passo')
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    metric_positions = np.arange(2)
    bar_width = 0.8 / len(summary)
    for index, (name, average, maximum) in enumerate(summary):
        positions = metric_positions - 0.4 + bar_width / 2 + index * bar_width
        axes[2].bar(positions, [average, maximum], width=bar_width, label=name)

    axes[2].set_title('Comparação após descarte')
    axes[2].set_xticks(metric_positions, ['Ociosidade média', 'Ociosidade máxima'])
    axes[2].set_ylabel('AOI')
    axes[2].grid(True, axis='y', alpha=0.3)
    axes[2].legend()

    figure.tight_layout()
    plt.show()

def animar_percurso(positions: list[tuple], n: int = N, interval: int = 300):
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation

    if not positions:
        raise ValueError('positions não pode estar vazia')
    if any(row < 0 or row >= n or col < 0 or col >= n for row, col in positions):
        raise ValueError('Todas as posições devem estar dentro da grade')

    figure, axis = plt.subplots(figsize=(6, 6))
    axis.set_xlim(-0.5, n - 0.5)
    axis.set_ylim(n - 0.5, -0.5)
    axis.set_aspect('equal')
    axis.set_xticks(np.arange(n))
    axis.set_yticks(np.arange(n))
    axis.set_xticks(np.arange(-0.5, n, 1), minor=True)
    axis.set_yticks(np.arange(-0.5, n, 1), minor=True)
    axis.grid(which='minor', color='gray', linewidth=0.8)
    axis.tick_params(which='minor', bottom=False, left=False)

    trail, = axis.plot([], [], color='tab:blue', alpha=0.7)
    agent, = axis.plot([], [], marker='o', color='tab:red', markersize=10)

    def update(frame):
        visited = positions[:frame + 1]
        rows, cols = zip(*visited)
        trail.set_data(cols, rows)
        agent.set_data([cols[-1]], [rows[-1]])
        axis.set_title('Passo {}/{}'.format(frame, len(positions) - 1))
        return trail, agent

    animation = FuncAnimation(
        figure,
        update,
        frames=len(positions),
        interval=interval,
        blit=True,
        repeat=False,
    )
    plt.show()
    return animation

#Estratégias
class Estrategy:
    def __init__(self):
        pass

    def next(self):
        raise NotImplementedError("Método não criado nessa estratégia")

class Aleatória(Estrategy):
    def __init__(self, rng):
        self.rng = rng

    def next(self, pos: tuple, grade) -> tuple:
        """Sorteia um vizinho de pos."""

        positions = neighbor(pos, grade.shape[0])

        return positions[self.rng.integers(len(positions))]


class ZigueZague(Estrategy):
    def __init__(self, n: int):
        self.n = n

    def next(self, pos: tuple, grade) -> tuple:
        """Devolve a proxima posição da rota, voltando ao início no fim"""
        
        n = grade.shape[0]
        next_pos = None
        
        #se estiver na primeira linha
        if pos[0] == 0:
            # e na ultima
            if pos[1] == n - 1:
                next_pos = (pos[0] + 1, pos[1])
            # e não na ultima
            else:
                next_pos = (pos[0], pos[1] + 1) 
        # se estiver na ultima linha
        elif pos[0] == n-1:
            #e na primeira coluna
            if pos[1] == 0:
                next_pos = (pos[0] - 1, pos[1])
            # e não na primeira coluna
            else:
                next_pos = (pos[0], pos[1] - 1)
        # se estiver entre a primeira e a ultima
        else:
            # e na primeira coluna
            if pos[1] == 0:
                next_pos = (pos[0] - 1, pos[1])
            #e não na primeira coluna
            else:
                #se a linha for impar
                if pos[0]%2 != 0:
                    # e estiver na segunda coluna
                    if pos[1] == 1:
                        next_pos = (pos[0] + 1, pos[1])
                    else:
                        next_pos = (pos[0], pos[1] - 1)
                #se for par
                else:
                    # e estiver na ultima coluna
                    if pos[1] == n - 1:
                        next_pos = (pos[0] + 1, pos[1])
                    else:
                        next_pos = (pos[0], pos[1] + 1)

        return next_pos




#main

def simular(strategy, n: int, steps: int, initial_pos=(0,0)) -> dict:
    """Roda a missão e devolve 
        {'media_t: array,
        'max_t': array
        }
    """

    map = np.zeros((n, n), dtype=int)
    pos = initial_pos

    assert map.min() >= 0
    
    history = {
        'media_t': [],
        'max_t': []
    }

    step = 1
    while step <= steps:
        
        map += 1
        old_pos = pos

        pos = strategy.next(pos, map)

        assert abs(pos[0] - old_pos[0]) + abs(pos[1] - old_pos[1]) == 1
        
        map[pos] = 0

        history['media_t'].append(map.mean())
        history['max_t'].append(map.max())

        step += 1
    return history

if __name__ == "__main__":
    assert len(neighbor((0, 0), 10)) == 2
    assert len(neighbor((0, 5), 10)) == 3
    assert len(neighbor((5, 5), 10)) == 4
    
    

    zigzag_estrategy = ZigueZague(N)
    zigzag_estrategy_history = simular(zigzag_estrategy, N, PASSOS, initial_pos=(0, 0))
    random_histories = {}
    results = []

    for seed in SEMENTES:
        rng = np.random.default_rng(seed)
        random_estrategy = Aleatória(rng)
        history = simular(random_estrategy, N, PASSOS, initial_pos=(0, 0))
        random_histories[seed] = history
        results.append((
            'aleatoria',
            seed,
            np.mean(history['media_t'][DESCARTE:]),
            np.max(history['max_t'][DESCARTE:]),
        ))

    results.append((
        'ziguezague',
        SEMENTES[0],
        np.mean(zigzag_estrategy_history['media_t'][DESCARTE:]),
        np.max(zigzag_estrategy_history['max_t'][DESCARTE:]),
    ))

    plotar_metricas(
        random_histories[SEMENTES[0]],
        zigzag_estrategy_history,
        nome_1='Aleatória',
        nome_2='Zigue-zague',
        descarte=DESCARTE,
    )

    print('{:<12} {:>7} {:>18} {:>19}'.format(
        'estrategia', 'semente', 'ociosidade_media', 'ociosidade_maxima'
    ))
    for strategy_name, seed, average, maximum in results:
        print('{:<12} {:>7} {:>18.2f} {:>19.0f}'.format(
            strategy_name, seed, average, maximum
        ))
    
