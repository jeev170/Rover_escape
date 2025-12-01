# 🚀 Rover Escape – Mesa Agent-Based Simulation

Rover Escape is an **agent-based simulation** built using the **Mesa** Python framework.
A rover navigates a grid world to **collect tools**, **avoid hazards**, and **deliver tools back to a base station** using simple perception logic and **A* pathfinding**.

The mission completes when **all tools have been collected and delivered**.

---

## 🧩 Features

### 🛰 Rover Agent

* Perceives what is on its current cell (tool/base/hazard).
* Uses **A* search** to navigate toward the nearest tool or return to base.
* Avoids hazards by stepping into adjacent safe cells.
* Collects tools and accumulates score.
* Ends simulation when all tools are collected.

### 🔧 Tools

* Randomly placed on the grid.
* Rover collects them and delivers them to the base.

### ⚠ Hazards

* Static dangers on the map.
* Rover avoids stepping on them.

### 🏠 Base

* Central location where the rover delivers collected tools.
* Each delivered tool increases the score.

---

## 🗺 Grid World

* A **10×10 grid** (default), visualized using **CanvasGrid**.
* Each agent is represented as:

  * **Rover:** Blue circle with count of tools held
  * **Tool:** Green circle
  * **Hazard:** Red circle
  * **Base:** Yellow block

---

## 📈 Scoring System

| Event             | Points           |
| ----------------- | ---------------- |
| Delivering a tool | +10              |
| Mission complete  | Simulation stops |

The top panel displays:

```
Score: <value> | Tools Remaining: <count> | Mission Status
```

---

## 🧠 Rover Logic Overview

The Rover follows this priority system:

1. **If standing on a hazard → Move to a safe adjacent cell**
2. **If standing on a tool → Pick it up**
3. **If standing on base with tools → Deliver tools & update score**
4. **Otherwise → Navigate using A***

   * If holding 0 tools → Move to nearest tool
   * If holding 1+ tools → Return to base

A* pathfinding avoids hazard cells whenever possible.

---

## 🎛 User Controls (Sliders)

The simulation lets you choose:

* **Number of Tools** (1–15)
* **Number of Hazards** (1–10)

These values update the grid at launch.

---

## ▶️ Running the Simulation

### **1. Install dependencies**

```bash
pip install mesa
```

### **2. Run the server**

```bash
python <filename>.py
```

### **3. Open the browser**

Go to:

```
http://127.0.0.1:8521
```

---

## 📂 Project Structure

```
.
├── RoverAgent          # Main agent with pathfinding & decision logic
├── ToolAgent           # Collectible objects
├── HazardAgent         # Dangerous cells
├── BaseAgent           # Delivery location
├── RoverEscapeModel    # Mesa model and environment setup
├── Visualization       # Grid + Score display
└── server.launch()     # Opens interactive simulation
```

---

## 🎨 Visualization

* Uses **CanvasGrid** for displaying agents
* Uses **TextElement** for scoring and mission status
* Unique colors to differentiate agent types

---

## 🏁 Mission Completion

Mission ends when:

* All tools have been collected
* Rover delivers the last set to the base

Message shown:

```
✅ Mission Complete!
```

The Mesa server stops automatically.

---

## 📜 License

Free for academic projects, assignments, and learning purposes.

