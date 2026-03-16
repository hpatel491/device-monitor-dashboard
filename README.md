# 🌡️ Pharmaceutical Steam Boiler Monitor

## Why this project?
Steam boilers are a very important component in pharmaceutical manufacturing. They provide the sterilized steam used to clean equipment, maintain sterile environments and drive important production processes. 
In a regulated industry like pharma, a boiler that runs too hot, too pressurized, or is at a wrong humidity level could become a compliance and safety risk.

I chose to simulate a pharmaceutical steam boiler because it gave the 3 sensors (temperature, humidity, pressure) a meaningful and real-world context.
Being able to give context behind what the user is interacting with would have meaningful impact rather than arbitrary sensor values on the dashboard.

## Why option A?
- ### Language (Python): Python 3
Python was the natural choice because it is the language I am most comfortable with and have the most experience in.
For a project that prioritizes clean structure, readable code, and rapid iteration, Python's straightforward syntax allowed me to focus on architecture and design decisions rather than focusing on learning the language itself.
Python also has a massive standard library (threading, csv, math, random, and datetime are all used in this project) and required practically no additional installation.
- ### GUI Framework (tkinter):
I chose Tkinter over PyQt6 and PySide6 because it is included with standard Python installations. There is nothing to install, nothing to license, and no compatibility issues across platforms.
For a dashboard that needs to run reliably on any machine with Python installed, Tkinter eliminates any possible setup problems.
While PyQt6 has more polished widgets and more styling flexibility, Tkinter is well-organized reduces the dependency footprint of this project.
Apart from that, having no experience in GUI frameworks for Python, tkinter was the most welcoming and easy to grasp in a short amount of time.
- ### Graphing (matplotlib):
Matplotlib is the most widely used plotting library in Python and the one I have the most experience with.
It integrates directly into Tkinter via FigureCanvasTkAgg, which embeds a fully interactive matplotlib figure as a Tkinter widget (no separate window).

- ### Data simulation (threading.timer): 
Python's threading.Timer starts a callback on a background thread at a set interval, which matches the requirement of generating new sensor values every 1 second.
I kept the timer on a background thread and used self.new_data as a shared variable so that the main thread reads via root.after(). This avoids calling tkinter from a non-main thread, which can cause crashes.

## How the simulation works:
One of the goals of this project was to make the simulated data feel as close to real life as possible, rather than just generating random numbers.
This is why each sensor is modelled as a sin function with random noise:
```  
value = baseline + amplitude * sin(time / period) + random noise
```
This formula gives a smoother periodic variation (simulating the gradual rise and fall you would actually see in a boiler as it heats up/stabilizes/cools) while the random noise adds on the minor fluctuations that real hardware sensors might produce.

### Sensor ranges:
| Sensor      | Equation                            | Range     | Unit | Industry standards | Warning Threshold | Critical Threshold |
|-------------|-------------------------------------|-----------|------|--------------------|---|---|
| Temperature | 120 + 40 * sin(t/8) + noise(+/- 2)  | 80 - 160  | °C   | 120 - 145          | 150 | 170|
| Humidity    | 45 + 20 * sin(t/10) + noise(+/- 2)  | 25 - 65   | %    | 40 - 50            | 55 | 60 |
| Pressure    | 145 + 35 * sin(t/12) + noise(+/- 3) | 110 - 180 | kPa  | 100 - 150         | 150 | 165 |

Each sensor has different periods so the 3 values never peak at the same time.

## How to Build and Run
### Prerequisites
Make sure you have Python 3.8 or higher installed. This can be checked by running:
```bash
python --version
```
### Step 1: Clone the repository
```bash
git clone <https://github.com/hpatel491/device-monitor-dashboard.git>
cd device-monitor-dashboard
```
### Step 2 (Recommended): Create a virtual environment
```bash
python -m venv venv
```
Activate it:
- **Windows:**
  ```bash
  venv\Scripts\activate
  ```
- **Mac / Linux:**
  ```bash
  source venv/bin/activate
  ```
### Step 3: Install dependencies
```bash
pip install matplotlib
```
tkinter comes bundled with Python so that does not require any installations.

### Step 4: Run the application
```bash
python __main__.py
```
The dashboard window will open and begin displaying live sensor data.

## How to use:
- **Start/Stop button:** Pauses or resumes the simulation
- **Temperature slide:** Sets the critical alert threshold for temperature (initially set to 170)
- **Humidity slider:** Sets the critical alert threshold for humidity (initially set to 60)
- **Pressure slider:** Sets the critical alert threshold for pressure (initially set at 165)
- **Sensor dropdown:** Switches which sensor is displayed on the graph
- **Export CSV button:** Saves the current history of all data points with timestamps to 'sensor_data.csv'
- **Dark Mode button:** Toggles between light and dark theme

## Code Architecture:
The project is split into 3 files, each with its on responsibility:
```
device-monitor-dashboard/
|
|-- main.py                 # UI layer (GUI, controls, live updates)
|-- sensor_simulator.py     # Logic Layer (generated simulated sensor data)
|-- data_model.py           # Data Layer (stores data, exports to CSV as needed)
|-- sensor_data.csv         # Generated on export
```

### Classes
#### SensorSimulator (`sensor_simulator.py`)
Generates simulated sensor readings using sine waves and random noise.  
Takes no external dependencies (just math and random from the standard library).

This independence means it could be swapped out for a real hardware driver without touching any other part of the application.

#### DataModel (`data_model.py`)
Manages a rolling window of the last 25 sensor readings per sensor and provides history to the chart and handles CSV export.

Could be unit tested independently.

#### DeviceMonitor (`main.py`)
The main controller class. 
Owns the tkinter root window, creates the UI, runs the update loop, and wires together the simulator and data model.

This is the only class that knows about the other two classes.

## Design Patterns Used
**MVC (Model-View-Controller)**
The most significant design pattern in this project. 
- `DataModel` is the Model (data storage)
- `DeviceMonitor`'s tkinter widgets are the View (display)
- `DeviceMonitor`'s methods are the Controller (logic that connects the two).

This separation means the data layer can be tested without ever opening a window.

**Observer (for the update loop)**
- `update_gui()` runs every 1 second
- tkinter's `after()` mechanism polls `self.new_data` for changes and pushing updates to the UI when new data arrives

This is a similar version of the Observer design pattern since the UI "looks" for new data and reacts when it appears.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────┐
│                   __main__.py                       │
│                  DeviceMonitor                      │
│                                                     │
│  ┌──────────────┐          ┌──────────────────────┐ │
│  │  tkinter UI  │          │   Background Timer   │ │
│  │              │          │  (threading.Timer)   │ │
│  │  - Labels    │          │                      │ │
│  │  - Buttons   │◄─────────│  calls generate_data │ │
│  │  - Sliders   │          │  every 1 second      │ │
│  │  - Chart     │          └──────────┬───────────┘ │
│  │  - Event Log │                     │             │
│  └──────────────┘                     │             │
│         ▲                             ▼             │
│         │                  ┌──────────────────────┐ │
│         │     update_gui() │   self.new_data       │ │
│         └──────────────────│   (shared state)      │ │
│                            └──────────────────────┘ │
└──────────────┬──────────────────────┬───────────────┘
               │                      │
               ▼                      ▼
┌──────────────────────┐  ┌───────────────────────────┐
│  sensor_simulator.py │  │      data_model.py        │
│   SensorSimulator    │  │        DataModel          │
│                      │  │                           │
│  generate_data()     │  │  add_data(data)           │
│                      │  │  get_history(sensor)      │
│  Returns a dict of   │  │  export_data_csv()        │
│  temperature,        │  │                           │
│  humidity, pressure  │  │  Stores rolling window    │
│  each sec            │  │  of last 25 readings      │
└──────────────────────┘  └───────────────────────────┘
```

1. Every second, the background timer calls `SensorSimulator.generate_data()` and stores the result in `self.new_data`
2. Every second, `update_gui()` on the main thread picks up `self.new_data` and passes it to `update_data()`
3. `update_data()` updates the labels, checks thresholds, logs warnings, and calls `DataModel.add_data()` to store the reading
4. The chart is redrawn from `DataModel.get_history()` at the end of each update cycle

## Known Issues

- **Dark mode:**
The dark mode toggle changes the background and foreground of top-level widgets but does not reach into nested frames or ttk widgets like the dropdown. Improving it would require either rebuilding the UI on toggle or using tkinter's ttk to apply a theme globally.

- **Warning log can grow very large:**
If a sensor stays above its threshold for a long time, the event log appends a new warning entry every single second. This could be improved by only logging when the status *changes* (e.g. transitions from NORMAL to WARNING) rather than logging every tick while in a warning state.

## What I Would Improve With More Time
- **More dynamic sensor profiles:** a settings file or dialog where the user could define their own baseline, amplitude, and period values without editing the source code
- **Full dark mode:** make every widget including the chart and dropdown switches theme consistently
- **Alert enhancement:** have a system to take in user's contact (e.g. email) and then send alerts to their inbox as needed



