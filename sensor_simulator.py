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

        temperature = 160 + 8 * math.sin(self.time / 8) + random.uniform(-2, 2)
        humidity = 50 + 6 * math.sin(self.time / 10) + random.uniform(-2, 2)
        pressure = 600 + 40 * math.sin(self.time / 12) + random.uniform(-10, 10)

        return {"temperature": round(temperature, 2), "humidity": round(humidity, 2), "pressure": round(pressure, 2)}