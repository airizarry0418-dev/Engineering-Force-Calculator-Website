# ENGINEERING FORCE CALCULATOR - DRAFTER APPLICATION
#2D Engineering Statics — Force Vector Solver

**Author:** Alex Irizarry (`irizarry@udel.edu`)  
**Course:** CISC 106 — General Computer Science for Engineers (University of Delaware)  
**Live Website:** [https://airizarry0418-dev.github.io/Engineering-Force-Calculator-Website/](https://airizarry0418-dev.github.io/Engineering-Force-Calculator-Website/)  
**Video Demonstration:** [Watch Full Website Walkthrough](https://drive.google.com/file/d/1KraS1a5tPe40YgCeDkqkHyh0NkVV0Uti/view?usp=sharing) 

---

##Overview

The **2D Engineering Statics — Force Vector Solver** is an interactive web application built with Python and the **Drafter** framework. Designed for engineering students studying statics, the application decomposes 2D force vectors into their rectangular horizontal ($F_x$) and vertical ($F_y$) components and computes the net resultant force magnitude ($F_R$), direction angle ($\theta$), and coordinate quadrant orientation in real time.

---

##Key Features

- **Real-Time Vector Decomposition:** Automatically resolves any applied force ($F$ in Newtons) and counterclockwise angle ($\theta$ in degrees from the $+x$ axis) into rectangular components:
  $$F_x = F \cdot \cos(\theta), \quad F_y = F \cdot \sin(\theta)$$
- **Net Resultant & Quadrant Solver:** Sums all active horizontal ($\sum F_x$) and vertical ($\sum F_y$) forces to calculate net magnitude ($F_R = \sqrt{(\sum F_x)^2 + (\sum F_y)^2}$), direction angle ($\theta = \text{atan2}(\sum F_y, \sum F_x)$), and coordinate orientation (Quadrants I–IV or cardinal axes).
- **Interactive Multi-Page Navigation (7 Routes / 5 Pages):**
  1. **Main Dashboard (`index`):** Displays live system status, active force vectors, net resultant metrics, and quick-action navigation buttons.
  2. **Add New Force (`show_add_force_page` & `add_force`):** Input form with built-in validation that prevents empty labels, non-numeric values, or negative magnitudes.
  3. **Rectangular Component Breakdown (`show_summary_page`):** Itemized breakdown of every vector's $F_x$ and $F_y$ contributions alongside equilibrium component sums.
  4. **Crane & Cable Rigging Preset (`load_preset_vectors`):** One-click preset loading a 3-vector statics problem (100 N suspended load at $270^\circ$, 150 N support cable at $45^\circ$, and 80 N anchor strut at $150^\circ$).
  5. **Clear System (`clear_forces`):** Resets all active vectors and returns the system to static equilibrium ($0.0\text{ N}$).
  6. **Formula Guide (`show_help_page`):** Built-in engineering reference detailing trigonometric formulas and standard angle conventions.
- **High-Contrast Dark UI:** Styled using Drafter's built-in `"dark"` theme and custom CSS cards (`#0f172a` slate background, `#1e293b` bordered cards, and bright white typography) for effortless readability.

---

## Technologies & Architecture

- **Language:** Python 3
- **Web Framework:** [Drafter](https://drafter-edu.github.io/drafter/) (static site generation & GitHub Pages deployment via GitHub Actions)
- **Testing:** `bakery` (`assert_equal` unit test suite covering trigonometric helpers, quadrant classification, resultant math, and route state transitions)
- **Data Structures:**
  - `Force` (`@dataclass`): Encapsulates `name`, `magnitude`, `angle`, `fx`, and `fy`.
  - `State` (`@dataclass`): Manages the active `list[Force]`, `resultant_magnitude`, `resultant_angle`, and live `status_message`.

---
