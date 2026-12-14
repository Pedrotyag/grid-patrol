import numpy as np

N = 10
STEPS = 10_000
WARMUP = 3_000
SEEDS = [0, 1, 2]
FLEET_SIZES = [1, 2, 4, 5, 10]
FAIL_STEP = 5_000 # passo em que os drones falham
FAIL_FLEET = 10 # tamanho da frota no experimento de falha
FAIL_COUNTS = [1, 3, 5] # quantos drones falham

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

def build_zigzag_route(start_pos: tuple, n: int) -> list[tuple]:
    """Lista as células em um ciclo zigue-zague com corredor na coluna 0."""
    if n < 2 or n % 2 != 0:
        raise ValueError('A rota cíclica exige um n par maior ou igual a 2')

    route = [(0, 0)]
    route.extend((0, column) for column in range(1, n))

    for row in range(1, n):
        columns = range(n - 1, 0, -1) if row % 2 else range(1, n)
        route.extend((row, column) for column in columns)

    route.extend((row, 0) for row in range(n - 1, 0, -1))

    start_index = route.index(start_pos)
    return route[start_index:] + route[:start_index]

def spaced_starts(route: list[tuple], k: int) -> list[tuple]:
    """k posicoes de partida igualmente espacadas ao longo da rota."""

    positions = []
    for j in range(k):
        pos = route[j * len(route) // k]

        positions.append(pos)

    return positions

def make_fleet(name: str, k: int, route: list[tuple], rng) -> list:
    """Devolve a lista de k drones da configuracao pedida."""

    if name == "cycle_spaced":
        drones = [Drone(pos, Cycle(route)) for pos in spaced_starts(route, k)]
    elif name == 'reactive':
        drones = [Drone((0, 0), Reactive(rng)) for _ in range(k)]
    elif name == 'random':
        drones = [Drone((0, 0), RandomWalk(rng)) for _ in range(k)]
    else:
        raise ValueError(f"configuração desconhecida: {name}")

    return drones
#Estratégias
class RandomWalk:
    def __init__(self, rng):
        self.rng = rng

    def next_position(self, pos: tuple, grade) -> tuple:
        """Sorteia um vizinho de pos."""

        positions = neighbor(pos, grade.shape[0])

        return positions[self.rng.integers(len(positions))]

class Cycle:
    def __init__(self, route: list[tuple]):
    # guarda self.route e monta self.index_of: dict {posicao: indice na rota}
        self.route = route

        self.index_of = {}

        for i in range(len(route)):
            self.index_of[route[i]] = i


    def next_position(self, pos: tuple, grid) -> tuple:
        """Posicao seguinte a pos na rota; depois da ultima vem a primeira."""

        next_index = self.index_of[pos] + 1

        if next_index < len(self.route): 
            return self.route[next_index]
        else:
            return self.route[0]

class Reactive:
    def __init__(self, rng):
        self.rng = rng

    def next_position(self, pos: tuple, grid) -> tuple:

        neighbors = np.array(neighbor(pos, grid.shape[0]))

        idleness = grid[neighbors[:, 0], neighbors[:, 1]]

        max_neighbors = neighbors[idleness == idleness.max()]

        return tuple(max_neighbors[self.rng.integers(len(max_neighbors))])

#ambiente
class Drone:
    def __init__(self, start: tuple, strategy):
    # guarda self.pos e self.strategy

        self.pos = start
        self.strategy = strategy

    def step(self, grid) -> None:
        """Pede a proxima posicao a estrategia e atualiza self.pos."""

        self.pos = self.strategy.next_position(self.pos, grid)

        return self.pos

#simulação
def simulate(drones: list, n: int, steps: int,
             fail_step: int = None, fail_count: int = 0):
    """Roda a missao e devolve {'mean_t': array, 'max_t': array}."""

    grid = np.zeros((n, n), dtype=int)
    history = {
            'mean_t': [],
            'max_t': []
        }

    for step in range(steps):
        active_drones = drones
        if fail_step is not None and step >= fail_step:
            active_drones = drones[fail_count:]

        grid += 1

        for drone in active_drones:
            drone.step(grid)
            grid[drone.pos] = 0

        history['mean_t'].append(grid.mean())
        history['max_t'].append(grid.max())

    history['mean_t'] = np.array(history['mean_t'])
    history['max_t'] = np.array(history['max_t'])

    return history

def summarize(result: dict, start: int, end: int = None) -> dict:
    """Devolve {'mean_idleness': ..., 'max_idleness': ...} ignorando o transitorio."""

    summ = {'mean_idleness': result['mean_t'][start:end].mean(),
            'max_idleness' : result['max_t'][start:end].max()
            }

    return summ

def plot_idleness_vs_fleet(rows: list[dict]) -> None:
    import matplotlib.pyplot as plt

    strategies = ('cycle_spaced', 'reactive', 'random')
    metrics = ('mean_idleness', 'max_idleness')
    results = {
        strategy: {metric: [] for metric in metrics}
        for strategy in strategies
    }

    for strategy in strategies:
        for metric in metrics:
            for k in FLEET_SIZES:
                values = [
                    row[metric] for row in rows
                    if row['strategy'] == strategy and row['k'] == k
                ]
                results[strategy][metric].append(np.mean(values))

    figure, axes = plt.subplots(1, 2, figsize=(12, 5))
    for axis, (metric, title) in zip(axes, (
        ('mean_idleness', 'Ociosidade média'),
        ('max_idleness', 'Ociosidade máxima'),
    )):
        for strategy in strategies:
            axis.plot(
                FLEET_SIZES,
                results[strategy][metric],
                marker='o',
                label=strategy,
            )
        axis.set_xscale('log')
        axis.set_yscale('log')
        axis.set_xlabel('Número de drones (K)')
        axis.set_ylabel(title)
        axis.set_title(title)
        axis.legend()

    figure.tight_layout()
    figure.savefig('idleness_vs_fleet.png', dpi=150)
    plt.show()

def plot_failure_results(rows: list[dict]) -> None:
    import matplotlib.pyplot as plt

    strategies = ('cycle_spaced', 'reactive')
    metrics = (
        ('mean', 'Ociosidade média'),
        ('max', 'Ociosidade máxima'),
    )
    figure, axes = plt.subplots(1, 2, figsize=(12, 5))
    failure_positions = np.arange(len(FAIL_COUNTS))
    bar_width = 0.36

    for axis, (metric, title) in zip(axes, metrics):
        for strategy_index, strategy in enumerate(strategies):
            changes = []
            for fail_count in FAIL_COUNTS:
                matching_rows = [
                    row for row in rows
                    if row['strategy'] == strategy and row['failed'] == fail_count
                ]
                before = np.mean([
                    row['{}_before'.format(metric)] for row in matching_rows
                ])
                after = np.mean([
                    row['{}_after'.format(metric)] for row in matching_rows
                ])
                changes.append(100 * (after - before) / before)

            offset = (strategy_index - (len(strategies) - 1) / 2) * bar_width
            bars = axis.bar(
                failure_positions + offset,
                changes,
                width=bar_width,
                label=strategy,
            )
            for bar, change in zip(bars, changes):
                axis.annotate(
                    '{:+.0f}%'.format(change),
                    (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 3 if change >= 0 else -12),
                    textcoords='offset points',
                    ha='center',
                    va='bottom' if change >= 0 else 'top',
                )

        axis.axhline(0, color='black', linewidth=0.8)
        axis.set_xticks(failure_positions, FAIL_COUNTS)
        axis.set_xlabel('Drones com falha')
        axis.set_ylabel('Variação após falha (%)')
        axis.set_title('{}: pós-falha vs pré-falha'.format(title))
        axis.legend()
        axis.grid(True, alpha=0.3)

    figure.suptitle('Impacto das falhas na ociosidade (média entre sementes)')
    figure.tight_layout()
    figure.savefig('idleness_vs_failures.png', dpi=150)
    plt.show()


def run_tests():

    grid = np.array([[12, 7, 30],
                    [ 3, 0, 18],
                    [ 9, 5, 41]])

    #canto com 2 vizinhos
    assert len(neighbor((0,0), grid.shape[0])) == 2

    #bordas esquerda e direita com 3 vizinhos
    assert len(neighbor((grid.shape[0] // 2,0), grid.shape[0])) == 3
    assert len(neighbor((grid.shape[0] // 2, grid.shape[1]-1), grid.shape[0])) == 3

    #bordas superior e inferior
    assert len(neighbor((0,grid.shape[1] // 2), grid.shape[0])) == 3
    assert len(neighbor((grid.shape[0]- 1, grid.shape[1] // 2), grid.shape[0])) == 3

    #meio
    assert len(neighbor((grid.shape[0] // 2,grid.shape[1] // 2), grid.shape[0])) == 4

    #verificações da rota

    route = build_zigzag_route((0, 0), N)

    assert len(route) == N**2
    assert len(route) - len(set(route)) == 0
    assert all(
        abs(route[index][0] - route[(index + 1) % len(route)][0])
        + abs(route[index][1] - route[(index + 1) % len(route)][1]) == 1
        for index in range(len(route))
    )

    for k in FLEET_SIZES:
        drones = [Drone(pos, Cycle(route)) for pos in spaced_starts(route, k)]
        cycle_history = simulate(drones, N, 2 * len(route))
        assert cycle_history['max_t'].max() == len(route) // k - 1


    strategy = Reactive(np.random.default_rng(0))
    assert strategy.next_position((1, 1), grid) == (1, 2)


if __name__ == '__main__':
    run_tests()

    route = build_zigzag_route((0, 0), N)
    rows = []

    for k in FLEET_SIZES:
        for name in ('cycle_spaced', 'reactive', 'random'):
            for seed in SEEDS:
                rng = np.random.default_rng(seed)
                drones = make_fleet(name, k, route, rng)
                history = simulate(drones, N, STEPS)
                summary = summarize(history, WARMUP)
                rows.append({
                    'strategy': name,
                    'k': k,
                    'seed': seed,
                    'mean_idleness': summary['mean_idleness'],
                    'max_idleness': summary['max_idleness'],
                })

    print('strategy\tk\tseed\tmean_idleness\tmax_idleness')
    for row in rows:
        print('{}\t{}\t{}\t{:.2f}\t{:.2f}'.format(
            row['strategy'], row['k'], row['seed'],
            row['mean_idleness'], row['max_idleness'],
        ))

    failure_rows = []
    for fail_count in FAIL_COUNTS:
        for name in ('cycle_spaced', 'reactive'):
            for seed in SEEDS:
                rng = np.random.default_rng(seed)
                drones = make_fleet(name, FAIL_FLEET, route, rng)

                history = simulate(
                    drones, N, STEPS,
                    fail_step=FAIL_STEP,
                    fail_count=fail_count,
                )
                before = summarize(history, WARMUP, FAIL_STEP)
                after = summarize(history, FAIL_STEP + 2000, STEPS)
                if name == 'cycle_spaced':
                    baseline = next(
                        row for row in rows
                        if row['strategy'] == name
                        and row['k'] == FAIL_FLEET
                        and row['seed'] == seed
                    )
                    assert before['max_idleness'] == baseline['max_idleness']
                failure_rows.append({
                    'strategy': name,
                    'failed': fail_count,
                    'seed': seed,
                    'mean_before': before['mean_idleness'],
                    'max_before': before['max_idleness'],
                    'mean_after': after['mean_idleness'],
                    'max_after': after['max_idleness'],
                })

    print('\nstrategy\tfailed\tseed\tmean_before\tmax_before\tmean_after\tmax_after')
    for row in failure_rows:
        print('{}\t{}\t{}\t{:.2f}\t{:.2f}\t{:.2f}\t{:.2f}'.format(
            row['strategy'], row['failed'], row['seed'],
            row['mean_before'], row['max_before'],
            row['mean_after'], row['max_after'],
        ))

    plot_failure_results(failure_rows)
    plot_idleness_vs_fleet(rows)

    