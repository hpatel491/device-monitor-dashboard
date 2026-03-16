import threading
from datetime import datetime
import tkinter as tk
from tkinter import ttk
from sensor_simulator import SensorSimulator
from data_model import DataModel
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

"""
This class is responsible for handling the GUI and visualizing the sensor data.
"""
class DeviceMonitor:
    """
    Default constructor for the DeviceMonitor object.
    """
    def __init__(self, root):
        self.root = root
        self.root.title("Device Monitor Dashboard")
        self.root.geometry("800x900")
        self.simulator = SensorSimulator()
        self.data_model = DataModel()
        self.running = True
        self.flash_warning = False
        self.temp_threshold = 170
        self.humidity_threshold = 60
        self.pressure_threshold = 165
        self.temp_warning = 150
        self.humidity_warning = 55
        self.pressure_warning = 150
        self.dark_mode = False
        self.selected_sensor = tk.StringVar(value = "temperature")
        self.create_ui()
        self.new_data = None
        self.start_timer()
        self.update_gui()

    def start_timer(self):
        if self.running:
            self.new_data = self.simulator.generate_data()
        self.timer = threading.Timer(1.0, self.start_timer)
        self.timer.start()

    """
    Creates the GUI framework to actually display objects.
    """
    def create_ui(self):
        #Title
        title = tk.Label(self.root, text = "Pharmaceutical Steam Boiler Monitor", font = ("Arial", 28, "bold"))
        title.pack(pady = 20)

        #Sensor Frame (any information about sensor display)
        sensor_frame = tk.Frame(self.root)
        sensor_frame.pack(pady = 10)

        self.temp_label = tk.Label(sensor_frame, text = "Temperature: -- °C", font = ("Arial", 14))
        self.temp_label.grid(row = 0, column = 0, padx = 20)

        self.humidity_label = tk.Label(sensor_frame, text = "Humidity: -- %", font = ("Arial", 14))
        self.humidity_label.grid(row = 0, column = 1, padx = 20)

        self.pressure_label = tk.Label(sensor_frame, text = "Pressure: -- kPa", font = ("Arial", 14))
        self.pressure_label.grid(row = 0, column = 2, padx = 20)

        self.status_label = tk.Label(self.root, text = "Status: RUNNING", font = ("Arial", 12))
        self.status_label.pack(pady = 5)

        #Control frame (any object the user can interact with for dynamic display
        control_frame = tk.Frame(self.root)
        control_frame.pack(pady = 10)

        self.toggle_button = tk.Button(control_frame, text = "Start/Stop", width = 12, command = self.toggle_simulation)
        self.toggle_button.grid(row = 3, column = 1, padx = 10)

        self.export_button = tk.Button(control_frame, text = "Export CSV", command = self.export_data)
        self.export_button.grid(row = 3, column = 2, pady = 10)

        self.dark_mode_button = tk.Button(control_frame, text = "Dark Mode", command = self.toggle_dark_mode)
        self.dark_mode_button.grid(row = 3, column = 3, padx = 10, pady = 10)

        tk.Label(control_frame, text = "Control Threshold Values:", font = ("Arial", 14)).grid(row = 0, column = 2)

        self.temp_threshold_slider = tk.Scale(control_frame, from_ = 120, to = 190, orient = "horizontal", command = self.update_temp_threshold)
        self.temp_threshold_slider.set(self.temp_threshold)
        self.temp_threshold_slider.grid(row = 1, column = 1, padx = 10, pady = 10)

        tk.Label(control_frame, text = "Temperature", font = ("Arial", 12)).grid(row = 2, column = 1)

        self.humidity_threshold_slider = tk.Scale(control_frame, from_ = 40, to = 70, orient = "horizontal", command = self.update_humidity_threshold)
        self.humidity_threshold_slider.set(self.humidity_threshold)
        self.humidity_threshold_slider.grid(row = 1, column = 2, padx = 10, pady = 10)

        tk.Label(control_frame, text = "Humidity", font = ("Arial", 12)).grid(row = 2, column = 2)

        self.pressure_threshold_slider = tk.Scale(control_frame, from_ = 120, to = 180, orient = "horizontal", command = self.update_pressure_threshold)
        self.pressure_threshold_slider.set(self.pressure_threshold)
        self.pressure_threshold_slider.grid(row = 1, column = 3, padx = 10, pady = 10)

        tk.Label(control_frame, text = "Pressure", font = ("Arial", 12)).grid(row = 2, column = 3)

        #Bottom frame (for displaying the graphs and the event log)
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack()

        graph_frame = tk.Frame(bottom_frame)
        graph_frame.pack(side = "left", padx = 10, pady = 10)

        tk.Label(graph_frame, text = "Sensor Graph: ").grid(row = 0, column = 0)

        self.sensor_dropdown = ttk.Combobox(graph_frame, textvariable= self.selected_sensor, values = ["temperature", "humidity", "pressure"], state = "readonly")
        self.sensor_dropdown.grid(row = 0, column = 1)

        self.figure = Figure(figsize = (6, 4), dpi = 90)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master = graph_frame)
        self.canvas.get_tk_widget().grid(row = 1, column = 0, columnspan = 2, pady = 20)

        log_frame = tk.Frame(bottom_frame)
        log_frame.pack(side = "left", padx = 10, pady = 10, anchor = "n")

        tk.Label(log_frame, text = "Event Log", font = ("Arial", 12, "bold")).pack(anchor = "w")

        self.log_box = tk.Text(log_frame, height = 25, width = 45, font = ("Courier", 9), state = "disabled")
        self.log_box.pack()
        self.log_box.tag_config("warnings", foreground = "blue")
        self.log_box.tag_config("info", foreground = "gray")

        #System Status Frame (shows the status of the boiler)
        status_frame = tk.Frame(self.root)
        status_frame.pack(pady = 5)

        self.warning_label = tk.Label(self.root, text = "", font = ("Arial", 16, "bold"), foreground = "red")
        self.warning_label.pack(pady = 5)

        tk.Label(status_frame, text = "System Status: ", font = ("Arial", 12, "bold")).grid(row = 0, column = 0)

        self.status_indicator = tk.Label(status_frame, text = "NORMAL", font = ("Arial", 12, "bold"), width = 15, background = "green", foreground = "white")
        self.status_indicator.grid(row = 0, column = 1)


    """
    Updates the data on the GUI every 1000 milliseconds (1 second) as needed. 
    
    Parameters:
        data: the generated data from the start_timer function
    """
    def update_data(self, data):
        if self.running:
            temperature = data["temperature"]
            humidity = data["humidity"]
            pressure = data["pressure"]

            self.temp_label.config(text = f"Temperature: {temperature} °C")
            self.humidity_label.config(text = f"Humidity: {humidity} %")
            self.pressure_label.config(text = f"Pressure: {pressure} kPa")
            self.data_model.add_data(data)

            warning_messages = []
            if temperature > self.temp_threshold:
                self.temp_label.config(foreground = "red")
                warning_messages.append("Temperature too high")
            else:
                self.temp_label.config(foreground = "black")

            if humidity > self.humidity_threshold:
                self.humidity_label.config(foreground = "red")
                warning_messages.append("Humidity too high")
            else:
                self.humidity_label.config(foreground = "black")

            if pressure > self.pressure_threshold:
                self.pressure_label.config(foreground = "red")
                warning_messages.append("Pressure too high")
            else:
                self.pressure_label.config(foreground = "black")

            if warning_messages:
                self.flash_warning = not self.flash_warning
                message = "⚠ WARNING: " + ", ".join(warning_messages) + "!"
                self.log("⚠  " + ", ".join(warning_messages), "warnings")
                if self.flash_warning:
                    self.warning_label.config(foreground = "red")
                else:
                    self.warning_label.config(foreground = "black")
                self.warning_label.config(text = message)
            else:
                self.warning_label.config(text = "")

            critical = (temperature > self.temp_threshold or humidity > self.humidity_threshold or pressure > self.pressure_threshold)
            warning = (temperature > self.temp_warning or humidity > self.humidity_warning or pressure > self.pressure_warning)
            if critical:
                self.status_indicator.config(text = "CRITICAL", background = "red")
            elif warning:
                self.status_indicator.config(text = "WARNING", background = "orange")
            else:
                self.status_indicator.config(text = "NORMAL", background = "green")


            self.update_chart()

    """
    Updates the graph as per the selected sensor to keep dynamic changing into account.
    """
    def update_chart(self):
        sensor = self.selected_sensor.get()
        history = self.data_model.get_history(sensor)

        self.ax.clear()
        self.ax.plot(history, color = "blue")
        self.ax.set_title(f"{sensor.capitalize()} Over Time")
        self.ax.set_xlabel("Time")
        self.ax.set_ylabel(sensor.capitalize())
        self.ax.grid(True)
        self.canvas.draw()

    """
    Redefines the variable to see if the simulation is running or has been stopped and updates changes onto the GUI accordingly.
    """
    def toggle_simulation(self):
        self.running = not self.running
        if self.running:
            self.status_label.config(text = "Status: RUNNING")
            self.log("Simulation resumed", "info")
        else:
            self.status_label.config(text = "Status: STOPPED")
            self.log("Simulation stopped", "info")

    """
    Updates the threshold value as the user changes it.
    
    Parameters:
        value (str): Receives the slider value
    """
    def update_temp_threshold(self, value):
        self.temp_threshold = float(value)

    """
    Updates the threshold value as the user changes it.
    
    Parameters:
        value (str): Receives the slider value
    """
    def update_humidity_threshold(self, value):
        self.humidity_threshold = float(value)

    """
    Updates the threshold value as the user changes it.
    
    Parameters:
        value (str): Receives the slider value
    """
    def update_pressure_threshold(self, value):
        self.pressure_threshold = float(value)

    """
    Exports/writes the sensor values into a CSV file. 
    """
    def export_data(self):
        self.data_model.export_data_csv()
        #self.warning_label.config(text = "Data export to sensor_data.csv")
        self.log("Data exported to sensor_data.csv", "info")

    """
    Allows the user to switch to a dark mode on the GUI.
    """
    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode
        if self.dark_mode:
            background = "black"
            foreground = "white"
        else:
            background = "white"
            foreground = "black"
        self.root.config(background = background)

        for widget in self.root.winfo_children():
            try:
                widget.configure(background = background, foreground = foreground)
            except:
                pass

    """
    Updates the GUI every 1 second
    """
    def update_gui(self):
        if self.new_data and self.running:
            self.update_data(self.new_data)

        self.root.after(1000, self.update_gui)

    """
    Logs every action/change as needed
    """
    def log(self, message, type):
        timestamp = datetime.now().strftime("%H: %M: %S")
        self.log_box.config(state = "normal")
        self.log_box.insert("end", f"[{timestamp}] {message}\n", type)
        self.log_box.see("end")
        self.log_box.config(state = "disabled")

if __name__ == "__main__":
    root = tk.Tk()
    monitor = DeviceMonitor(root)
    root.mainloop()