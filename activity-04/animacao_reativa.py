import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from simulador import N, Drone, make_fleet


def animate_reactive_agents(n=N, steps=300, interval=200, seed=0):
    rng = np.random.default_rng(seed)
    drones = make_fleet('reactive', 3, [], rng)
    grid = np.zeros((n, n), dtype=int)
    paths = [[drone.pos] for drone in drones]
    idleness_history = [grid.astype(np.uint32)]

    for _ in range(steps):
        grid += 1
        for drone, path in zip(drones, paths):
            drone.step(grid)
            grid[drone.pos] = 0
            path.append(drone.pos)
        idleness_history.append(grid.astype(np.uint32))

    figure, axis = plt.subplots(figsize=(7, 7))
    heatmap = axis.imshow(
        idleness_history[0],
        cmap='magma',
        interpolation='nearest',
        vmin=0,
        vmax=max(1, max(frame.max() for frame in idleness_history)),
    )
    figure.colorbar(heatmap, ax=axis, label='Ociosidade (passos)')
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

    colors = ('tab:blue', 'tab:orange', 'tab:green')
    trails = []
    markers = []
    for index, color in enumerate(colors, start=1):
        trail, = axis.plot([], [], color=color, alpha=0.65)
        marker, = axis.plot(
            [], [], marker='o', color=color, markersize=9,
            linestyle='None', label='Agente {}'.format(index),
        )
        trails.append(trail)
        markers.append(marker)
    axis.legend()

    def update(frame):
        heatmap.set_data(idleness_history[frame])
        for path, trail, marker in zip(paths, trails, markers):
            visited = path[:frame + 1]
            rows, columns = zip(*visited)
            trail.set_data(columns, rows)
            marker.set_data([columns[-1]], [rows[-1]])
        axis.set_title('Agentes reativos - passo {}'.format(frame))
        return [heatmap] + trails + markers

    animation = FuncAnimation(
        figure,
        update,
        frames=steps + 1,
        interval=interval,
        blit=True,
        repeat=False,
    )
    plt.show()
    return animation


if __name__ == '__main__':
    animate_reactive_agents()