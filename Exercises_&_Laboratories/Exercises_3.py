import tkinter as tk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from abc import ABC, abstractclassmethod
from enum import Enum, auto

from matplotlib.pyplot import plot, show, pause, xlim, ylim, cla, figure, close
from numpy import linspace, sin, cos, tan, size, polyfit, polyval
from numpy.random import randn, uniform, choice


class Simulation:

    def __init__(self, active_vessels: list = [], simulation = False):

        self.active_vessels = active_vessels
        self.simulation = simulation

        self.root = tk.Tk()
        self.root.title('Simulation')
        self.root.geometry('850x700')


        self.add_button1 =tk.Button(self.root, text='Add Sea Vessel', command=self.add_Sea_Vessel)
        # self.add_button2 = tk.Button(self.root, text='Add Air Vessel', command=self.add_Air_Vessel)
        self.add_button1.pack(side=tk.BOTTOM, pady=10, padx=(200, 0))
        # self.add_button2.pack(side=tk.BOTTOM, pady=10, padx=(0, 200))

        self.the_button = tk.Button(self.root, text='Start Simulation', command=self.simulate)
        self.the_button.pack(side=tk.TOP, pady=(0, 10))


        self.figure = Figure(figsize=(8, 6), dpi=100)
        self.axes = self.figure.add_subplot(111, projection='3d')
        self.axes.set_xlim(-25, 25)
        self.axes.set_ylim(-25, 25)
        self.axes.set_zlim(0, 25)

        self.canvas = FigureCanvasTkAgg(self.figure, self.root)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)


    def add_Sea_Vessel(self):
        if len(self.active_vessels) >= 10:
            self.add_button1.config(state=tk.DISABLED)
            print("TOO MANY VESSELS!!!")
            pause(1)
            self.add_button1.config(state=tk.NORMAL)
        else:
            self.add_button1.config(state=tk.DISABLED)  # I suggest to add it here, so that the user cannot click the button again while the simulation is running.
            vessel_name = f'Vessel{len(self.active_vessels) + 1}'
            name = f"Vessel{len(self.active_vessels) + 1}"  # Curious piece of code from Gemini
            # self.vessels[name] = MobileSeaVessel('Vessel_2', (20.0, 23.0), speed=-2, sigma=1, threat=ThreatValues.HOSTILE) another curiosity, I will do it differently and then we will see if this also works
            # another curious suggestion by ai, the choice I mean

            name = MobileSeaVessel(id = vessel_name, position= (uniform(-25, 25), uniform(-25, 25), 0.0), threat=choice(list(ThreatValues)), speed = uniform(0, 5), sigma = 2*randn())
            self.active_vessels.append(name)
            # self.active_vessels[len(self.active_vessels)] = name
            self.add_button1.config(state=tk.NORMAL)

            pos = len(self.active_vessels) - 1
            self.draw(pos)
    #
    # def add_Air_Vessel(self):
    #     self.the_button2.config(state=tk.DISABLED)
    #     Vessel = MobileVessel("parameters")
    #     self._update_plot()
    #     self.the_button2.config(state=tk.NORMAL)



    def simulate(self):
        if self.simulation:
            self.the_button.config(text = 'Start Simulation')
            self.simulation = False

        elif not self.simulation:
            self.the_button.config(text = 'Stop Simulation')
            self.simulation = True

            while self.simulation:
                for i in range(len(self.active_vessels)):
                    self.active_vessels[i].history()
                    self.active_vessels[i].move()
                    self.draw(i)
                pause(0.01)
                self.root.update()
#             also add later a function that deletes vessels that wonder off



    def draw(self, i):
        # self.axes.cla()
        # self.axes.set_xlim(-25, 25)
        # self.axes.set_ylim(-25, 25)
        # self.axes.set_zlim(0, 25)

        match self.active_vessels[i].threat:
            case ThreatValues.HOSTILE:
                color = 'ro'
            case ThreatValues.NEUTRAL:
                color = 'go'
            case ThreatValues.FRIENDLY:
                color = 'bo'
            case _:
                color = 'yo'

        self.axes.plot(self.active_vessels[i].position[0], self.active_vessels[i].position[1],
                   self.active_vessels[i].position[2], color, label=self.active_vessels[i].id)
        self.canvas.draw_idle()
        pause(0.01)





class ThreatValues(Enum):
    UNIDENTIFIED = auto()
    UNKNOWN = auto()
    HOSTILE = auto()
    FRIENDLY = auto()
    NEUTRAL = auto()


class BasicVessel:
    def __init__(self, id: str, position: tuple = (0.0, 0.0, 0.0), threat: ThreatValues = ThreatValues.UNIDENTIFIED):
        self.id = id
        self.position = position
        self.threat = threat


class MobileVessel(ABC, BasicVessel):
    def __init__(self, id: str, position: tuple, threat: ThreatValues = ThreatValues.UNIDENTIFIED, trajectory: list = [] ):
        super().__init__(id, position, threat)
        self.trajectory = trajectory

    @abstractclassmethod
    def move(self):
        ...
    def history(self):
        self.trajectory.append(self.position)



class MobileSeaVessel(MobileVessel, BasicVessel):
    def __init__(self, id: str, position: tuple, threat: ThreatValues = ThreatValues.UNIDENTIFIED, speed: float = 0.0,
                 sigma: float = 0.8):
        super().__init__(id, position, threat)
        self.speed = speed
        self.sigma = sigma  # standard deviation

    def move(self):
        self.position = (self.position[0] + self.speed + randn() * self.sigma ** 2,
                         self.position[1] + self.speed + randn() * self.sigma ** 2, 0.0)


class MobileAerialVessel(MobileVessel, BasicVessel):
    def __init__(self, id: str, position: tuple, threat: ThreatValues = ThreatValues.UNIDENTIFIED, speed: float = 0.0,
                 sigma: float = 0.8, max_altitude: float = 15.0, min_altitude: float = 0.0):
        super().__init__(id, position, threat)
        self.speed = speed
        self.sigma = sigma  # standard deviation
        self.max_altitude = max_altitude
        self.min_altitude = min_altitude

    def move(self):
        self.position = (self.position[0] + self.speed + randn() * self.sigma ** 2,
                         self.position[1] + self.speed + randn() * self.sigma ** 2,
                         self.position[2] + 0.3 * self.speed + randn() * self.sigma ** 2)
        if self.position[2] > self.max_altitude:
            self.position = (self.position[0], self.position[1], self.max_altitude)
        elif self.position[2] < self.min_altitude:
            self.position = (self.position[0], self.position[1], self.min_altitude)



if __name__ == '__main__':
    Battle_of_Tsushima = Simulation()
    Battle_of_Tsushima.root.mainloop()