from mesa import Model
from mesa.space import MultiGrid
from mesa.time import SimultaneousActivation
from mesa.agent import Agent
from mesa.visualization.modules import CanvasGrid, TextElement
from mesa.visualization.ModularVisualization import ModularServer
from mesa.visualization.UserParam import Slider
import random
from queue import PriorityQueue


class RoverAgent(Agent):
    def __init__(self, unique_id, model):
        super().__init__(unique_id, model)
        self.tools_held = 0
        self.score = 0

    def step(self):
        perception = self.perceive()

        if perception["is_on_hazard"]:
            self.avoid_hazard()
        elif perception["is_on_tool"]:
            self.pick_tool()
        elif perception["is_on_base"] and self.tools_held > 0:
            self.deliver_tools()
        else:
            # Move towards nearest tool if empty, else base
            target_pos = self.find_nearest_position(ToolAgent if self.tools_held == 0 else BaseAgent)
            if target_pos:
                path = self.a_star_search(self.pos, target_pos)
                if path:
                    self.model.grid.move_agent(self, path[0])

    def perceive(self):
        perception = {"is_on_tool": False, "is_on_base": False, "is_on_hazard": False}
        for agent in self.model.grid.get_cell_list_contents([self.pos]):
            if isinstance(agent, ToolAgent):
                perception["is_on_tool"] = True
            elif isinstance(agent, BaseAgent):
                perception["is_on_base"] = True
            elif isinstance(agent, HazardAgent):
                perception["is_on_hazard"] = True
        return perception

    def find_nearest_position(self, agent_type):
        min_dist, target_pos = float("inf"), None
        for obj in self.model.schedule.agents:
            if isinstance(obj, agent_type):
                dist = abs(self.pos[0]-obj.pos[0]) + abs(self.pos[1]-obj.pos[1])
                if dist < min_dist:
                    min_dist, target_pos = dist, obj.pos
        return target_pos

    def a_star_search(self, start, goal, avoid_hazards=True):
        def heuristic(a, b): return abs(a[0]-b[0]) + abs(a[1]-b[1])
        open_set = PriorityQueue()
        open_set.put((0, start))
        came_from, g_score = {}, {start:0}

        while not open_set.empty():
            _, current = open_set.get()
            if current == goal:
                path = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.reverse()
                return path

            neighbors = self.model.grid.get_neighborhood(current, moore=False, include_center=False)
            for neighbor in neighbors:
                if avoid_hazards and any(isinstance(a, HazardAgent) for a in self.model.grid.get_cell_list_contents([neighbor])):
                    continue
                tentative_g = g_score[current] + 1
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + heuristic(neighbor, goal)
                    open_set.put((f_score, neighbor))
                    came_from[neighbor] = current
        return []

    def avoid_hazard(self):
        safe_steps = [n for n in self.model.grid.get_neighborhood(self.pos, moore=False, include_center=False)
                      if not any(isinstance(a, HazardAgent) for a in self.model.grid.get_cell_list_contents([n]))]
        if safe_steps:
            self.model.grid.move_agent(self, self.random.choice(safe_steps))

    def deliver_tools(self):
        self.score += self.tools_held * 10
        self.tools_held = 0

        
        remaining_tools = [a for a in self.model.schedule.agents if isinstance(a, ToolAgent)]
        if len(remaining_tools) == 0:
            self.model.mission_status = "✅ Mission Complete!"
            self.model.running = False

    def pick_tool(self):
        for agent in self.model.grid.get_cell_list_contents([self.pos]):
            if isinstance(agent, ToolAgent):
                self.model.grid.remove_agent(agent)
                self.model.schedule.remove(agent)
                self.tools_held += 1
                break

class ToolAgent(Agent): pass
class HazardAgent(Agent): pass
class BaseAgent(Agent): pass


class RoverEscapeModel(Model):
    def __init__(self, width=10, height=10, num_tools=5, num_hazards=3):
        super().__init__()
        self.grid = MultiGrid(width, height, torus=False)
        self.schedule = SimultaneousActivation(self)
        self.running = True
        self.mission_status = "Mission in Progress"

        # Base
        base = BaseAgent("Base", self)
        self.base_pos = (width//2, height//2)
        self.grid.place_agent(base, self.base_pos)
        self.schedule.add(base)

        # Rover
        self.rover = RoverAgent("Rover", self)
        self.grid.place_agent(self.rover, (0,0))
        self.schedule.add(self.rover)

        # Tools
        for i in range(num_tools):
            tool = ToolAgent(f"Tool_{i}", self)
            x, y = self.random.randrange(width), self.random.randrange(height)
            while (x,y) == self.base_pos:
                x, y = self.random.randrange(width), self.random.randrange(height)
            self.grid.place_agent(tool, (x,y))
            self.schedule.add(tool)

        # Hazards
        for i in range(num_hazards):
            hazard = HazardAgent(f"Hazard_{i}", self)
            x, y = self.random.randrange(width), self.random.randrange(height)
            while (x,y) == self.base_pos:
                x, y = self.random.randrange(width), self.random.randrange(height)
            self.grid.place_agent(hazard, (x,y))
            self.schedule.add(hazard)

    def step(self):
        self.schedule.step()


class ScoreText(TextElement):
    def render(self, model):
        tools_left = len([a for a in model.schedule.agents if isinstance(a, ToolAgent)])
        return f"Score: {model.rover.score} | Tools Remaining: {tools_left} | {model.mission_status}"


def rover_escape_portrayal(agent):
    if isinstance(agent, RoverAgent):
        return {"Shape":"circle","Color":"blue","Layer":1,"r":0.8,"Filled":"true","text":str(agent.tools_held),"text_color":"white"}
    elif isinstance(agent, ToolAgent):
        return {"Shape":"circle","Color":"green","Layer":0,"r":0.5,"Filled":"true"}
    elif isinstance(agent, HazardAgent):
        return {"Shape":"circle","Color":"red","Layer":0,"r":0.5,"Filled":"true"}
    elif isinstance(agent, BaseAgent):
        return {"Shape":"rect","Color":"yellow","Layer":0,"w":1,"h":1,"Filled":"true"}


score_text = ScoreText()
grid = CanvasGrid(rover_escape_portrayal, 10, 10, 500, 500)

server = ModularServer(
    RoverEscapeModel,
    [score_text, grid],
    "Rover Escape",
    {
        "width": 10,
        "height": 10,
        "num_tools": Slider("Number of Tools", 5, 1, 15, 1),
        "num_hazards": Slider("Number of Hazards", 3, 1, 10, 1)
    }
)
server.port = 8521

if __name__ == "__main__":
    server.launch()
