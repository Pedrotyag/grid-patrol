import numpy as np
import random

class Map:
    def __init__(self, size: tuple):
        self.size = size

        self.map = np.empty(size, dtype=object)
        
       
        for i in range(self.size[0]):
            for j in range(self.size[1]):
                self.map[i, j] = Cell(game_map=self, position=(i, j))
        
    def update_AOI(self, agent_position):
        
        for i in range(self.size[0]):
            for j in range(self.size[1]):
                if (i, j) == agent_position:
                    self.map[agent_position[0], agent_position[1]].AOI = 0
                else:
                    self.map[i, j].AOI += 1

    def get_AOI_map(self):
        return np.array([
            [cell.AOI for cell in row]
            for row in self.map
        ])
    

class Cell:
    def __init__(self, game_map: Map, position: tuple):
        self.position = position

        self.AOI = 0 
    

class Agent:
    def __init__(self, game_map: Map, initial_position: tuple):
        self.map = game_map
        self.position = initial_position

    def neighbor_direction_to_position(self, direction):
        row = self.position[0]
        col = self.position[1]

        if direction == 'up':
            row -= 1
        elif direction == 'down':
            row += 1
        elif direction == 'left':
            col -= 1
        elif direction == 'right':
            col += 1
        if row >=0 and row < self.map.size[0] and col >=0 and col < self.map.size[1]:
            return (row, col)
        else:
            return None


    def update_position(self, position: tuple):
        self.position = position


class Simulator:
    def __init__(self, game_map: Map, agent: Agent):
        self.agent = agent
        self.game_map = game_map
        self.step_count = 0
        self.visited_positions = {agent.position}
        self.average_idleness_history = []
        self.max_idleness_history = []
        self.exploration_time = (
            0
            if len(self.visited_positions) == game_map.size[0] * game_map.size[1]
            else None
        )

    def record_metrics(self):
        aoi_map = self.game_map.get_AOI_map()
        self.average_idleness_history.append(float(np.mean(aoi_map)))
        self.max_idleness_history.append(int(np.max(aoi_map)))

    def get_metrics(self, exclude_first_n=0):
        if exclude_first_n < 0:
            raise ValueError('exclude_first_n must be non-negative')

        average_history = self.average_idleness_history[exclude_first_n:]
        max_history = self.max_idleness_history[exclude_first_n:]

        return {
            'average_idleness_history': average_history,
            'max_idleness_history': max_history,
            'max_idleness': max(max_history, default=0),
            'exploration_time': self.exploration_time,
        }

    def plot_metrics(self, exclude_first_n=0):
        import matplotlib.pyplot as plt

        metrics = self.get_metrics(exclude_first_n)
        average_history = metrics['average_idleness_history']
        max_history = metrics['max_idleness_history']
        steps = range(exclude_first_n + 1, exclude_first_n + len(average_history) + 1)

        figure, axes = plt.subplots(3, 1, figsize=(9, 10))
        axes[0].plot(steps, average_history)
        axes[0].set_title('Ociosidade média por passo')
        axes[0].set_ylabel('AOI médio')

        axes[1].plot(steps, max_history, color='tab:red')
        axes[1].set_title('Ociosidade máxima por passo')
        axes[1].set_ylabel('AOI máximo')

        exploration_time = metrics['exploration_time']
        if exploration_time is None:
            axes[2].text(0.5, 0.5, 'Exploração ainda não concluída', ha='center', va='center')
            axes[2].set_xticks([])
            axes[2].set_yticks([])
        else:
            axes[2].bar(['Exploração completa'], [exploration_time])
            axes[2].set_ylabel('Passos')
        axes[2].set_title('Tempo de exploração')

        if steps and exploration_time is not None and steps[0] <= exploration_time <= steps[-1]:
            for axis in axes[:2]:
                axis.axvline(exploration_time, color='tab:green', linestyle='--')

        for axis in axes[:2]:
            axis.set_xlabel('Passo')
            axis.grid(True, alpha=0.3)
        figure.tight_layout()
        plt.show()

    def run_one_step(self):

        direction = None

        while not direction:
            direction_text = random.choice([
                'up', 'down', 'left', 'right'
            ])

            direction = self.agent.neighbor_direction_to_position(direction_text)
            
        self.agent.update_position(direction)

        self.game_map.update_AOI(self.agent.position)
        self.step_count += 1
        self.visited_positions.add(self.agent.position)

        total_cells = self.game_map.size[0] * self.game_map.size[1]
        if self.exploration_time is None and len(self.visited_positions) == total_cells:
            self.exploration_time = self.step_count

        self.record_metrics()




if __name__ == '__main__':


    game_map = Map(size=(10, 10))
    drone = Agent(game_map=game_map, initial_position=(0, 0))

    simulator = Simulator(game_map=game_map, agent=drone)
    number_of_steps = 100000

    steps = 1
    while steps <= number_of_steps:
        
        simulator.run_one_step()

        steps += 1

    simulator.plot_metrics()