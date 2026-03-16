import threading
from datetime import datetime
import tkinter as tk
from tkinter import ttk
from sensor_simulator import SensorSimulator
from data_model import DataModel
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# =============================================================================
# DeviceMonitor
# =============================================================================
# This class is the main controller for the application. It is responsible for:
#   - Building and managing the entire tkinter GUI
#   - Connecting the SensorSimulator (data generation) to the DataModel (storage)
#   - Updating all visual elements in real time as new sensor data arrives
#   - Handling all user interactions (buttons, sliders, dropdown)
#
# Design pattern: this class acts as the "View + Controller" layer. It does not
# generate or store data itself — it delegates that to SensorSimulator and
# DataModel respectively, keeping the logic and UI cleanly separated.
# =============================================================================
class DeviceMonitor:
    def __init__(self, root):
        """
        Initializes the DeviceMonitor application.
        Sets up the main window, creates instances of the simulator and data model, initializes all state variables, and then builds the UI and starts the data loop.

        Parameters:
            root (tk.Tk): The root tkinter window passed in from __main__.
        """

        # Main window setup
        self.root = root
        self.root.title("Boiler Device Monitor Dashboard")
        self.root.geometry("800x900")

        # Data generation and storage
        self.simulator = SensorSimulator()
        self.data_model = DataModel()

        # Simulation states
        self.running = True
        self.flash_warning = False

        # Critical Threshold values
        self.temp_threshold = 170
        self.humidity_threshold = 60
        self.pressure_threshold = 165

        # Warning Threshold values
        self.temp_warning = 150
        self.humidity_warning = 55
        self.pressure_warning = 150

        # UI state
        self.dark_mode = False
        self.selected_sensor = tk.StringVar(value = "temperature")

        # Building GUI
        self.create_ui()
        self.new_data = None
        self.start_timer()
        self.update_gui()

    def start_timer(self):
        """
        Runs on a background thread (using threading.timer), firing every 1 second.

        If the simulation is running, it calls the simulator to generate a new set of sensor readings and stores them in self.new_data.
        The main GUI thread picks up self.new_data inside update_gui() — this separation keeps tkinter (which is not thread-safe) from being affected directly from the background thread.

        Reschedules itself recursively so it keeps running indefinitely.
        """
        if self.running:
            self.new_data = self.simulator.generate_data()
        self.timer = threading.Timer(1.0, self.start_timer)
        self.timer.start()

    def create_ui(self):
        """
        Builds the entire GUI layout.

        Organized into five visual sections from top to bottom:
            1. Title          — application heading
            2. Sensor Frame   — live sensor value labels
            3. Control Frame  — buttons and threshold sliders
            4. Bottom Frame   — sensor history chart (left) and event log (right)
            5. Status Frame   — warning text and system status indicator
        """
        # Title
        title = tk.Label(self.root, text = "Pharmaceutical Steam Boiler Monitor", font = ("Arial", 28, "bold"))
        title.pack(pady = 20)

        # Sensor Frame
        # Displays the three live sensor readings side by side.
        # Each label is updated every second inside update_data().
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

        # Control frame
        # Includes the action buttons (Start/Stop, Export, Dark Mode) and the three threshold sliders.
        # All controls are arranged in a grid so they stay aligned regardless of window size.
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

        # Bottom frame
        # A horizontal container split into two side-by-side panels:
        #   Left: sensor history line chart
        #   Right: scrollable event log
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

        # System Status Frame
        # At the bottom of the window and gives the operator an at-a-glance view of the overall system health.
        status_frame = tk.Frame(self.root)
        status_frame.pack(pady = 5)

        self.warning_label = tk.Label(self.root, text = "", font = ("Arial", 16, "bold"), foreground = "red")
        self.warning_label.pack(pady = 5)

        tk.Label(status_frame, text = "System Status: ", font = ("Arial", 12, "bold")).grid(row = 0, column = 0)

        self.status_indicator = tk.Label(status_frame, text = "NORMAL", font = ("Arial", 12, "bold"), width = 15, background = "green", foreground = "white")
        self.status_indicator.grid(row = 0, column = 1)

    def update_data(self, data):
        """
        Processes a new sensor reading and refreshes all relevant GUI elements.
        Called every second by update_gui() when the simulation is running.

        Responsible for:
            - Update the three sensor value labels
            - Store the new reading in the data model for chart history
            - Check each value against its threshold and apply red text color
            - Build and display a warning message if any threshold is exceeded
            - Flash the warning label by toggling its colour each tick
            - Update the system status indicator (NORMAL / WARNING / CRITICAL)
            - Trigger a chart redraw

        Parameters:
            data (dict): Dictionary with keys "temperature", "humidity", "pressure" containing the latest float readings.
        """
        if self.running:
            temperature = data["temperature"]
            humidity = data["humidity"]
            pressure = data["pressure"]

            self.temp_label.config(text = f"Temperature: {temperature} °C")
            self.humidity_label.config(text = f"Humidity: {humidity} %")
            self.pressure_label.config(text = f"Pressure: {pressure} kPa")
            self.data_model.add_data(data)

            # Each sensor label turns red if its value exceeds the critical threshold, and reverts to black when it drops back below.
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

            # If any threshold is exceeded, display a combined warning message and make it flash by alternating its colour every second.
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

    def update_chart(self):
        """
        Clears and redraws the sensor history line chart.
        Reads which sensor is currently selected in the dropdown, fetches its stored history from the data model, and plots it.
        Called at the end of every update_data() call so the chart stays in sync with the live data.
        """
        sensor = self.selected_sensor.get()
        history = self.data_model.get_history(sensor)

        self.ax.clear()
        self.ax.plot(history, color = "blue")
        self.ax.set_title(f"{sensor.capitalize()} Over Time")
        self.ax.set_xlabel("Time")
        self.ax.set_ylabel(sensor.capitalize())
        self.ax.grid(True)
        self.canvas.draw()

    def toggle_simulation(self):
        """
        Pauses or resumes the simulation.
        Flips self.running, updates the status label, and logs the event.
        The background timer (start_timer) still fires every second while paused (it simply skips generating new data when self.running is False).
        """
        self.running = not self.running
        if self.running:
            self.status_label.config(text = "Status: RUNNING")
            self.log("Simulation resumed", "info")
        else:
            self.status_label.config(text = "Status: STOPPED")
            self.log("Simulation stopped", "info")

    def update_temp_threshold(self, value):
        """
        Updates the critical temperature threshold from the slider.

        Parameters:
            value (str): New slider value passed in as a string by tkinter.
        """
        self.temp_threshold = float(value)

    def update_humidity_threshold(self, value):
        """
       Updates the critical humidity threshold from the slider.

       Parameters:
           value (str): New slider value passed in as a string by tkinter.
       """
        self.humidity_threshold = float(value)

    def update_pressure_threshold(self, value):
        """
        Updates the critical pressure threshold from the slider.

        Parameters:
            value (str): New slider value passed in as a string by tkinter.
        """
        self.pressure_threshold = float(value)

    def export_data(self):
        """
        Exports the current sensor history to a CSV file via the data model, then logs the action to the event log.
        """
        self.data_model.export_data_csv()
        self.log("Data exported to sensor_data.csv", "info")

    def toggle_dark_mode(self):
        """
        Switches the application between light and dark colour schemes.
        Iterates over every direct child widget of the root window and attempts to set its background and foreground.
        The try/except is necessary because some widgets (e.g. ttk.Combobox) do not support direct colour configuration and would otherwise raise an error.
        """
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

    def update_gui(self):
        """
        Main GUI refresh loop, scheduled to run every 1000 ms via tkinter's after() timer.
        Checks whether new sensor data has arrived from the background timer and, if the simulation is running, passes it to update_data() for processing.
        Using after() instead of a loop keeps everything on the main thread so tkinter remains stable.
        """
        if self.new_data and self.running:
            self.update_data(self.new_data)

        self.root.after(1000, self.update_gui)

    def log(self, message, type):
        """
        Appends a timestamped entry to the event log text widget.
        The log box is kept in a disabled (read-only) state at all times except during the brief insert operation, which prevents the user from editing it.

        Parameters:
            message (str): The text to display in the log entry.
            type    (str): Tag name that controls the text colour.
                           "warnings" → blue
                           "info"     → gray
        """
        timestamp = datetime.now().strftime("%H: %M: %S")
        self.log_box.config(state = "normal")
        self.log_box.insert("end", f"[{timestamp}] {message}\n", type)
        self.log_box.see("end")
        self.log_box.config(state = "disabled")

# Entry point
if __name__ == "__main__":
    root = tk.Tk()
    monitor = DeviceMonitor(root)
    root.mainloop()