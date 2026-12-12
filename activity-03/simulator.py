import numpy as np
import random

N = 10
STEPS = 10_000
SEEDS = [0, 1, 2]
WARMUP = 3_000
FLEET_SIZES = [1, 2, 4, 5, 10]

#funções auxiliares
def show_positions(
    positions: list[tuple],
    n: int,
    route: list[tuple] = None,
) -> np.ndarray:
    """Mostra a rota e as posições dos drones numa grade n x n."""
    import matplotlib.pyplot as plt

    grid = np.zeros((n, n), dtype=int)

    for row, column in positions:
        if not (0 <= row < n and 0 <= column < n):
            raise ValueError('Posição fora dos limites da grade')
        grid[row, column] += 1

    figure, axis = plt.subplots(figsize=(7, 7))
    axis.imshow(grid, cmap='Blues', vmin=0, vmax=max(1, grid.max()))
    axis.set_xlim(-0.5, n - 0.5)
    axis.set_ylim(n - 0.5, -0.5)
    axis.set_aspect('equal')
    axis.set_xticks(np.arange(n))
    axis.set_yticks(np.arange(n))
    axis.set_xticks(np.arange(-0.5, n, 1), minor=True)
    axis.set_yticks(np.arange(-0.5, n, 1), minor=True)
    axis.grid(which='minor', color='gray', linewidth=0.8)
    axis.tick_params(which='minor', bottom=False, left=False)
    axis.set_xlabel('Coluna')
    axis.set_ylabel('Linha')
    axis.set_title('Posições dos drones na grade')

    if route:
        for row, column in route:
            if not (0 <= row < n and 0 <= column < n):
                raise ValueError('Posição da rota fora dos limites da grade')
        route_rows, route_columns = zip(*route)
        axis.plot(
            route_columns + (route_columns[0],),
            route_rows + (route_rows[0],),
            color='tab:blue', alpha=0.65, linewidth=1.5, label='Rota', zorder=2,
        )

    if positions:
        colors = plt.get_cmap('tab10')
        for index, (row, column) in enumerate(positions, start=1):
            color = colors((index - 1) % 10)
            axis.scatter(column, row, color=[color], s=180, edgecolors='white', zorder=3)
            axis.text(
                column, row, str(index), color='white',
                ha='center', va='center', weight='bold', zorder=4,
            )
            axis.plot([], [], marker='o', linestyle='None', color=color, label='Drone {}'.format(index))
        axis.legend()

    figure.tight_layout()
    plt.show()

    return grid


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

def build_zigzag_route(start_pos: tuple, n: int) -> list[tuple]:
    """Lista com as n*n posicoes do ciclo, em ordem, comecando em (0, 0)."""
    zigzag_estrategy = ZigueZague(n)

    route = [start_pos]
    grid = np.zeros((n, n))

    pos = start_pos
    for _ in range(n*n - 1):
        pos = zigzag_estrategy.next(pos, grid)

        route.append(pos)

    return route

def spaced_starts(route: list[tuple], k: int) -> list[tuple]:
    """k posicoes de partida igualmente espacadas ao longo da rota."""

    positions = []
    for j in range(k):
        pos = route[j * len(route) // k]

        positions.append(pos)

    return positions


def add_one_in_route(route):
    pass



#Estratégias
class Estrategy:
    def __init__(self):
        pass

    def next(self):
        raise NotImplementedError("Método não criado nessa estratégia")

class RandomWalk(Estrategy):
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

class Cycle:
    def __init__(self, route: list[tuple]):
    # guarda self.route e monta self.index_of: dict {posicao: indice na rota}
        self.route = route

        self.index_of = {}

        for i in range(len(route)):
            self.index_of[route[i]] = i


    def next(self, pos: tuple, grid) -> tuple:
        """Posicao seguinte a pos na rota; depois da ultima vem a primeira."""

        next_index = self.index_of[pos] + 1

        if next_index < len(self.route): 
            return self.route[next_index]
        else:
            return (0, 0)
        

#Ambiente

class Drone:
    def __init__(self, start: tuple, strategy):
    # guarda self.pos e self.strategy

        self.pos = start
        self.strategy = strategy

    def step(self, grid) -> None:
        """Pede a proxima posicao a estrategia e atualiza self.pos."""

        self.pos = self.strategy.next(self.pos, grid)

        return self.pos

#main

def simulate(drones: list, n: int, steps: int) -> dict:
    """Roda a missao e devolve {'mean_t': array, 'max_t': array}."""

    grid = np.zeros((n, n), dtype=int)
    
    history = {
        'mean_t': [],
        'max_t': []
    }

    for step in range(steps):
        grid += 1

        for _ in drones:
            pos = _.step(grid)

            grid[pos] = 0

        history['mean_t'].append(grid.mean())
        history['max_t'].append(grid.max())

    history['mean_t'] = np.array(history['mean_t'])
    history['max_t'] = np.array(history['max_t'])

    return history

def summarize(result: dict, warmup: int) -> dict:
    """Devolve {'mean_idleness': ..., 'max_idleness': ...} ignorando o transitorio."""

    summ = {'mean_idleness': result['mean_t'][warmup:].mean(),
            'max_idleness' : result['max_t'][warmup:].max()
            }

    return summ

def plot_idleness_vs_fleet(results: dict) -> None:
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(1, 2, figsize=(12, 5))
    metrics = (
        ('mean_idleness', 'Ociosidade média'),
        ('max_idleness', 'Ociosidade máxima'),
    )

    for axis, (metric, title) in zip(axes, metrics):
        random_values = np.asarray(results['random'][metric], dtype=float)
        if random_values.ndim > 1:
            random_values = random_values.mean(axis=0)

        series = (
            ('cycle_spaced', results['cycle_spaced'][metric]),
            ('cycle_clumped', results['cycle_clumped'][metric]),
            ('random', random_values),
        )
        for name, values in series:
            axis.plot(FLEET_SIZES, values, marker='o', label=name)

        axis.set_xscale('log')
        axis.set_yscale('log')
        axis.set_xlabel('Número de drones (K)')
        axis.set_ylabel(title)
        axis.set_title(title)
        axis.legend()

        annotation = axis.annotate(
            '',
            xy=(0, 0),
            xytext=(12, 12),
            textcoords='offset points',
            bbox={'boxstyle': 'round', 'fc': 'white', 'alpha': 0.9},
            arrowprops={'arrowstyle': '->'},
        )
        annotation.set_visible(False)

        def show_point(event, axis=axis, annotation=annotation, title=title):
            if event.inaxes is not axis:
                annotation.set_visible(False)
                figure.canvas.draw_idle()
                return

            for line in axis.lines:
                contains, details = line.contains(event)
                if contains and len(details['ind']):
                    point_index = details['ind'][0]
                    k = line.get_xdata()[point_index]
                    value = line.get_ydata()[point_index]
                    annotation.xy = (k, value)
                    annotation.set_text('{}\nK: {:g}\n{}: {:.2f}'.format(
                        line.get_label(), k, title, value,
                    ))
                    annotation.set_visible(True)
                    figure.canvas.draw_idle()
                    return

            annotation.set_visible(False)
            figure.canvas.draw_idle()

        figure.canvas.mpl_connect('motion_notify_event', show_point)

    figure.tight_layout()
    figure.savefig('idleness_vs_fleet.png', dpi=150)
    plt.show()

if __name__ == "__main__":


    resume = {}

    grid = np.zeros((N, N))

    fleet_size = 5

    #random
    for seed in SEEDS:
        rng = np.random.default_rng(seed)

        random_walk = RandomWalk(rng)
        drones = [Drone((0,0), random_walk) for _ in range(fleet_size)]

        history = simulate(drones, N, STEPS)


        resume[f"random-{seed}"] = {}
        resume[f"random-{seed}"]['k'] = fleet_size
        resume[f"random-{seed}"]['seed'] = seed

        summarize_random = summarize(history, WARMUP)

        resume[f"random-{seed}"]['mean_idleness'] = summarize_random['mean_idleness']
        resume[f"random-{seed}"]['max_idleness'] = summarize_random['max_idleness']
    
    #cycles
    route = build_zigzag_route((0, 0), N)
    cycle_spaced = Cycle(route)
    cycle_clumped = Cycle(route)

    #cycle_spaced
    drones = [Drone(int_pos, cycle_spaced) for int_pos in spaced_starts(route, fleet_size)]

    history = simulate(drones, N, STEPS)
    
    resume['cycle_spaced'] = {}
    resume['cycle_spaced']['k'] = fleet_size
    resume['cycle_spaced']['seed'] = '-'

    summarize_cycle_spaced = summarize(history, WARMUP)

    resume['cycle_spaced']['mean_idleness'] = summarize_cycle_spaced['mean_idleness']
    resume['cycle_spaced']['max_idleness'] = summarize_cycle_spaced['max_idleness']
    
    #cycle_clumped
    drones = [Drone((0,0), cycle_clumped) for _ in range(fleet_size)]

    history = simulate(drones, N, STEPS)
    
    resume['cycle_clumped'] = {}
    resume['cycle_clumped']['k'] = fleet_size
    resume['cycle_clumped']['seed'] = '-'

    summarize_cycle_clumped = summarize(history, WARMUP)

    resume['cycle_clumped']['mean_idleness'] = summarize_cycle_clumped['mean_idleness']
    resume['cycle_clumped']['max_idleness'] = summarize_cycle_clumped['max_idleness']
  

    print("strategy\tk\tseed\tmean_idleness\tmax_idleness")
    for strategy in resume:
        pass
        print(f"{strategy}\t{resume[strategy]['k']}\t{resume[strategy]['seed']}\t{round(resume[strategy]['mean_idleness'], 2)}\t\t{round(resume[strategy]['max_idleness'], 2)}")

    plot_results = {
        strategy: {
            'mean_idleness': [0] * len(FLEET_SIZES),
            'max_idleness': [0] * len(FLEET_SIZES),
        }
        for strategy in ('cycle_spaced', 'cycle_clumped', 'random')
    }
    current_k_index = FLEET_SIZES.index(fleet_size)
    for metric in ('mean_idleness', 'max_idleness'):
        plot_results['random'][metric][current_k_index] = np.mean([
            resume['random-{}'.format(seed)][metric] for seed in SEEDS
        ])
        plot_results['cycle_spaced'][metric][current_k_index] = resume['cycle_spaced'][metric]
        plot_results['cycle_clumped'][metric][current_k_index] = resume['cycle_clumped'][metric]

    for k_index, fleet_size in enumerate(FLEET_SIZES):
        if fleet_size == FLEET_SIZES[current_k_index]:
            continue

        random_summaries = []
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            random_walk = RandomWalk(rng)
            drones = [Drone((0, 0), random_walk) for _ in range(fleet_size)]
            random_summaries.append(summarize(simulate(drones, N, STEPS), WARMUP))

        for metric in ('mean_idleness', 'max_idleness'):
            plot_results['random'][metric][k_index] = np.mean([
                summary[metric] for summary in random_summaries
            ])

        spaced_drones = [
            Drone(start, Cycle(route))
            for start in spaced_starts(route, fleet_size)
        ]
        spaced_summary = summarize(simulate(spaced_drones, N, STEPS), WARMUP)
        plot_results['cycle_spaced']['mean_idleness'][k_index] = spaced_summary['mean_idleness']
        plot_results['cycle_spaced']['max_idleness'][k_index] = spaced_summary['max_idleness']

        clumped_drones = [Drone((0, 0), Cycle(route)) for _ in range(fleet_size)]
        clumped_summary = summarize(simulate(clumped_drones, N, STEPS), WARMUP)
        plot_results['cycle_clumped']['mean_idleness'][k_index] = clumped_summary['mean_idleness']
        plot_results['cycle_clumped']['max_idleness'][k_index] = clumped_summary['max_idleness']

    plot_idleness_vs_fleet(plot_results)