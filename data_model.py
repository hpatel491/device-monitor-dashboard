import csv

"""
This class is responsible for managing the data by storing sensor history.
"""
class DataModel:
    """
    Default constructor for the DataModel class.
    """
    def __init__(self, max_time = 25):
        self.max_time = max_time
        self.history = {"temperature" : [], "humidity": [], "pressure": []}

    """
    Adds new sensor data to history. 
    If the history exceeds the maximum number of data points (max_time), the old value is removed.
    
    Parameters:
        data (dict): Dictionary with the sensor values and temperature, humidity, and pressure keys.
    """
    def add_data(self, data):
        for key in self.history:
            self.history[key].append(data[key])
            if len(self.history[key]) > self.max_time:
                self.history[key].pop(0)

    """
    Returns the history data for a specific sensor object.
    
    Parameters:
        sensor (str): Name of the sensor ("temperature", "humidity", or "pressure").
    
    Returns:
        A list of the recorded values of that specific sensor
    """
    def get_history(self, sensor):
        return self.history[sensor]

    def export_data_csv(self, filename = "sensor_data.csv"):
        with open(filename, "w", newline = "") as file:
            writer = csv.writer(file)
            writer.writerow(["Temperature", "Humidity", "Pressure"])
            for i in range(len(self.history["temperature"])):
                writer.writerow([self.history["temperature"][i], self.history["humidity"][i], self.history["pressure"][i]])
