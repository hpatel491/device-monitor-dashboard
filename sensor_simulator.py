import random
import math

"""
This class is responsible for generating the simulated and randomized data needed to display in the monitor.
"""
class SensorSimulator:

    """
    This is the default constructor to create the SensorSimulator object.
    """
    def __init__(self):
        self.time = 0

    """
    Generates a new set of simulated sensor values for temperature, humidity, and pressure.
    Utilizes random.uniform to generate noise to better replicate real-life data.
    
    Returns:
        dictionary: A dictionary containing the simulated sensor data.
    """
    def generate_data(self):
        self.time += 1

        temperature = 25 + 5 * math.sin(self.time / 5) + random.uniform(-1, 1)
        humidity = 40 + 10 * math.sin(self.time / 7) + random.uniform(-2, 2)
        pressure = 100 + 2 * math.sin(self.time / 10) + random.uniform(-0.5, 0.5)

        return {"temperature": round(temperature, 2), "humidity": round(humidity, 2), "pressure": round(pressure, 2)}