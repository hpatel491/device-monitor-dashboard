import random
import math

# =============================================================================
# SensorSimulator
# =============================================================================
# This class is responsible for generating the simulated sensor data that is
# displayed in the monitor. It belongs to the "data/logic" layer of the application.
#
# How the simulation works:
#   - Each sensor value is modelled as a sine wave with a unique period, which
#   causes the readings to rise and fall smoothly over time (mimicking the
#   natural cycles of a real steam boiler).
#   - A small random offset is added on top of each reading to replicate the noise
#   you would see in real hardware.
#
#   Formula per sensor:
#       value = baseline + amplitude * sin(time / period) + random_noise
# =============================================================================
class SensorSimulator:
    def __init__(self):
        """
        Initializes the SensorSimulator.
        self.time acts as an internal tick/time counter. It increments by 1 each time generate_data() is called and is used as the input to the sine functions.
        """
        self.time = 0

    def generate_data(self):
        """
        Generates one set of simulated sensor readings for a single time step.
        Each sensor is modelled independently using its own sine wave parameters so the three values cycle at different rates and stay visually distinct on the chart. random.uniform adds a small noise offset each second.
        Sensor ranges (based on real-life data) produced by these formulas:
            Temperature: roughly 80 – 160°C  (baseline 120, amplitude ±40)
            Humidity:     roughly 25 – 65%    (baseline 45,  amplitude ±20)
            Pressure:     roughly 110 – 180kPa (baseline 145, amplitude ±35)

        Returns:
            dict: A dictionary with three keys ("temperature", "humidity", and "pressure")
        """
        self.time += 1

        temperature = 120 + 40 * math.sin(self.time / 8) + random.uniform(-3, 3)
        humidity = 45 + 20 * math.sin(self.time / 10) + random.uniform(-2, 2)
        pressure = 145 + 35 * math.sin(self.time / 12) + random.uniform(-3, 3)

        return {"temperature": round(temperature, 2), "humidity": round(humidity, 2), "pressure": round(pressure, 2)}