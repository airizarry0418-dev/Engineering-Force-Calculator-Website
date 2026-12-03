"""
CISC 106 Final Project: 2D Force Vector Calculator
Author: Alex Irizarry
Description: A Drafter web application that helps engineering students break down
             2D force vectors into x/y components and calculate overall magnitude
             and direction angle.
"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Drafter Theme Example</title>
  <script src="https://tailwindcss.com"></script>

  <!-- 1. CSS Theme Variables -->
  <style>
    :root {
      --bg-primary: #ffffff;
      --bg-card: #f3f4f6;
      --text-primary: #111827;
      --text-muted: #4b5563;
      --accent: #2563eb;
    }

    [data-theme="dark"] {
      --bg-primary: #0f172a;
      --bg-card: #1e293b;
      --text-primary: #f8fafc;
      --text-muted: #94a3b8;
      --accent: #60a5fa;
    }

    body {
      background-color: var(--bg-primary);
      color: var(--text-primary);
      transition: background-color 0.2s ease, color 0.2s ease;
    }
  </style>
</head>
<body class="min-h-screen p-8">

  <!-- 2. Header with Theme Toggle Button -->
  <header class="max-w-3xl mx-auto flex justify-between items-center mb-10">
    <h1 class="text-2xl font-bold">My Drafter Site</h1>
    <button
      id="theme-toggle"
      class="px-4 py-2 rounded-lg bg-[var(--accent)] text-white font-medium hover:opacity-90"
    >
      Switch Theme
    </button>
  </header>

  <!-- 3. Layout Card Using Theme Variables -->
  <main class="max-w-3xl mx-auto">
    <div class="bg-[var(--bg-card)] p-6 rounded-2xl shadow-sm">
      <h2 class="text-xl font-semibold mb-2">Bento Card Section</h2>
      <p class="text-[var(--text-muted)]">
        This card automatically changes its background and text colors when you click the button above.
      </p>
    </div>
  </main>

  <!-- 4. JavaScript to Switch & Save Theme -->
  <script>
    const toggle = document.getElementById('theme-toggle');
    const root = document.documentElement;

    if (localStorage.getItem('theme') === 'dark') {
      root.setAttribute('data-theme', 'dark');
    }

    toggle.addEventListener('click', () => {
      const isDark = root.getAttribute('data-theme') === 'dark';
      const nextTheme = isDark ? 'light' : 'dark';
      root.setAttribute('data-theme', nextTheme);
      localStorage.setItem('theme', nextTheme);
    });
  </script>

</body>
</html>

from dataclasses import dataclass
import math

# =============================================================================
# ENVIRONMENT COMPATIBILITY FIX FOR LOCAL PYTHON 3
# =============================================================================
try:
    import crypto_tools  # noqa: F401
except ImportError:
    import sys
    import types

    mock_crypto = types.ModuleType("crypto_tools")
    mock_crypto.decrypt_text = lambda text, key=None: text
    mock_crypto.encrypt_text = lambda text, key=None: text
    mock_crypto.hash_text = lambda text: text
    sys.modules["crypto_tools"] = mock_crypto

from drafter import (
    route, Page, Text, Button, TextBox, Row,
    start_server, set_site_information
)
from bakery import assert_equal


# =============================================================================
# SITE CONFIGURATION (Must be at module top-level for GitHub deployment)
# =============================================================================

set_site_information(
    author="Alex Irizarry",
    description="Statics vector component solver web application built with Drafter.",
    sources=["Python math module", "Drafter documentation"],
    planning="Design Document",
    links=["https://udel.edu"]
)


# =============================================================================
# DATACLASS DEFINITIONS
# =============================================================================

@dataclass
class Force:
    """Represents an individual 2D force vector with components."""
    name: str
    magnitude: float
    angle: float
    fx: float
    fy: float


@dataclass
class State:
    """Holds the complete application state across routes."""
    forces: list[Force]
    resultant_magnitude: float
    resultant_angle: float
    status_message: str


# =============================================================================
# HELPER / MATH FUNCTIONS
# =============================================================================

def calculate_fx(magnitude: float, angle_degrees: float) -> float:
    """Calculates the horizontal component (Fx) of a vector given degrees."""
    radians = math.radians(angle_degrees)
    return round(magnitude * math.cos(radians), 2)


def calculate_fy(magnitude: float, angle_degrees: float) -> float:
    """Calculates the vertical component (Fy) of a vector given degrees."""
    radians = math.radians(angle_degrees)
    return round(magnitude * math.sin(radians), 2)


def get_quadrant_label(angle_degrees: float) -> str:
    """Returns a readable coordinate direction label for a given angle."""
    normalized = angle_degrees % 360
    if normalized == 0:
        return "Due East (+x axis)"
    if normalized == 90:
        return "Due North (+y axis)"
    if normalized == 180:
        return "Due West (-x axis)"
    if normalized == 270:
        return "Due South (-y axis)"
    if 0 < normalized < 90:
        return "Quadrant I (+x, +y)"
    if 90 < normalized < 180:
        return "Quadrant II (-x, +y)"
    if 180 < normalized < 270:
        return "Quadrant III (-x, -y)"
    return "Quadrant IV (+x, -y)"


def compute_resultant(forces: list[Force]) -> tuple[float, float]:
    """
    Computes total magnitude and direction angle (degrees) from a list of Force items.
    Iterates over attributes of Force instances in the list.
    """
    if not forces:
        return 0.0, 0.0

    total_fx = 0.0
    total_fy = 0.0

    for f in forces:
        total_fx += f.fx
        total_fy += f.fy

    net_magnitude = round(math.sqrt(total_fx**2 + total_fy**2), 2)
    radians = math.atan2(total_fy, total_fx)
    net_angle = round(math.degrees(radians), 2)

    return net_magnitude, net_angle


def create_initial_state() -> State:
    """Creates a default state with no active forces."""
    return State(
        forces=[],
        resultant_magnitude=0.0,
        resultant_angle=0.0,
        status_message="Ready — add a force vector or load an engineering preset."
    )


# =============================================================================
# DRAFTER ROUTES & PAGES
# =============================================================================

@route
def index(state: State) -> Page:
    """Route 1 / Page 1: Renders the main dashboard with active forces and net results."""
    force_rows = []
    for idx, f in enumerate(state.forces, start=1):
        force_rows.append(
            Text(
                f"  [{idx}] {f.name}  |  {f.magnitude} N @ {f.angle}°  "
                f"->  Fx = {f.fx} N, Fy = {f.fy} N"
            )
        )

    if not force_rows:
        force_rows.append(
            Text("  (No active forces — click '+ Add New Force' or 'Load Presets' below)")
        )

    quadrant_info = (
        get_quadrant_label(state.resultant_angle)
        if state.resultant_magnitude > 0
        else "Static Equilibrium (0.0 N)"
    )

    header = [
        Text("======================================================"),
        Text("2D ENGINEERING STATICS — FORCE VECTOR SOLVER", bold=True),
        Text("======================================================"),
        Text(f"Status: {state.status_message}"),
        Text("------------------------------------------------------"),
        Text(f"ACTIVE FORCE SYSTEM ({len(state.forces)} Vector(s))", bold=True),
    ]

    footer = [
        Text("------------------------------------------------------"),
        Text("NET RESULTANT VECTOR", bold=True),
        Text(f"   * Resultant Magnitude (FR):  {state.resultant_magnitude} N"),
        Text(f"   * Direction Angle (theta):   {state.resultant_angle}°"),
        Text(f"   * Vector Orientation:        {quadrant_info}"),
        Text("======================================================"),
        Row([
            Button("+ Add New Force", show_add_force_page),
            Button("Component Breakdown", show_summary_page),
            Button("Load Presets", load_preset_vectors),
            Button("Clear All", clear_forces),
            Button("Formula Guide", show_help_page)
        ])
    ]

    return Page(state, header + force_rows + footer)


@route
def show_add_force_page(state: State) -> Page:
    """Route 2 / Page 2: Renders the input form page to accept a new force vector."""
    return Page(
        state,
        [
            Text("======================================================"),
            Text("ADD NEW 2D FORCE VECTOR", bold=True),
            Text("======================================================"),
            Text("Enter the vector label, magnitude in Newtons, and standard angle:"),
            Text("------------------------------------------------------"),
            Text("1. Force Label (e.g., Cable Tension A, Applied Load):"),
            TextBox("force_name", "Cable Tension A"),
            Text("2. Force Magnitude in Newtons (must be >= 0):"),
            TextBox("magnitude", "100"),
            Text("3. Direction Angle in Degrees (counterclockwise from +x axis):"),
            TextBox("angle", "45"),
            Text("------------------------------------------------------"),
            Row([
                Button("Submit Force", add_force),
                Button("Cancel", index)
            ])
        ]
    )


@route
def add_force(state: State, force_name: str, magnitude: str, angle: str) -> Page:
    """Route 3: Validates user input, constructs a Force, updates State, and returns Home."""
    if not force_name.strip():
        state.status_message = "Error: Force name cannot be empty."
        return index(state)

    try:
        mag_val = float(magnitude)
        ang_val = float(angle)
    except ValueError:
        state.status_message = "Error: Magnitude and Angle must be valid numbers."
        return index(state)

    if mag_val < 0:
        state.status_message = "Error: Force magnitude cannot be negative."
        return index(state)

    fx = calculate_fx(mag_val, ang_val)
    fy = calculate_fy(mag_val, ang_val)
    new_force = Force(force_name.strip(), mag_val, ang_val, fx, fy)

    state.forces.append(new_force)
    state.resultant_magnitude, state.resultant_angle = compute_resultant(state.forces)
    state.status_message = (
        f"Added '{new_force.name}' ({mag_val} N @ {ang_val}°) to force system."
    )

    return index(state)


@route
def show_summary_page(state: State) -> Page:
    """Route 4 / Page 3: Displays itemized breakdown of horizontal and vertical force components."""
    summary_lines = [
        Text("======================================================"),
        Text("RECTANGULAR COMPONENT BREAKDOWN (Fx & Fy)", bold=True),
        Text("======================================================"),
    ]
    total_x = 0.0
    total_y = 0.0

    if not state.forces:
        summary_lines.append(Text("  No forces available to break down."))
    else:
        for f in state.forces:
            summary_lines.append(
                Text(
                    f"  * {f.name} ({f.magnitude} N @ {f.angle}°)  ->  "
                    f"Fx = {f.fx} N  |  Fy = {f.fy} N"
                )
            )
            total_x += f.fx
            total_y += f.fy

    summary_lines.extend([
        Text("------------------------------------------------------"),
        Text("EQUILIBRIUM COMPONENT SUMS", bold=True),
        Text(f"   * Sum of Horizontal Forces (Sum Fx):  {round(total_x, 2)} N"),
        Text(f"   * Sum of Vertical Forces (Sum Fy):    {round(total_y, 2)} N"),
        Text(f"   * Net Resultant Magnitude (FR):       {state.resultant_magnitude} N"),
        Text(f"   * Net Resultant Angle (theta):        {state.resultant_angle}°"),
        Text("======================================================"),
        Button("Back to Dashboard", index)
    ])

    return Page(state, summary_lines)


@route
def load_preset_vectors(state: State) -> Page:
    """Route 5 / Page 4: Populates state with standard engineering statics example forces."""
    f1 = Force(
        "Suspended Load (Weight)", 100.0, 270.0,
        calculate_fx(100.0, 270.0), calculate_fy(100.0, 270.0)
    )
    f2 = Force(
        "Support Cable AB", 150.0, 45.0,
        calculate_fx(150.0, 45.0), calculate_fy(150.0, 45.0)
    )
    f3 = Force(
        "Anchor Strut AC", 80.0, 150.0,
        calculate_fx(80.0, 150.0), calculate_fy(80.0, 150.0)
    )

    state.forces = [f1, f2, f3]
    state.resultant_magnitude, state.resultant_angle = compute_resultant(state.forces)
    state.status_message = "Loaded 3-vector Crane & Cable Rigging preset."

    return index(state)


@route
def clear_forces(state: State) -> Page:
    """Route 6: Resets all forces and resultant calculations in the state."""
    if not state.forces:
        state.status_message = "Force system is already empty."
        return index(state)

    state.forces = []
    state.resultant_magnitude = 0.0
    state.resultant_angle = 0.0
    state.status_message = "Cleared all active forces."

    return index(state)


@route
def show_help_page(state: State) -> Page:
    """Route 7 / Page 5: Provides vector statics background and formula explanations."""
    return Page(
        state,
        [
            Text("======================================================"),
            Text("ENGINEERING STATICS — VECTOR FORMULA REFERENCE", bold=True),
            Text("======================================================"),
            Text("1. Horizontal Component:   Fx = F * cos(theta)"),
            Text("2. Vertical Component:     Fy = F * sin(theta)"),
            Text("3. Resultant Magnitude:    FR = sqrt( (Sum Fx)^2 + (Sum Fy)^2 )"),
            Text("4. Resultant Direction:    theta = atan2( Sum Fy, Sum Fx )"),
            Text("------------------------------------------------------"),
            Text("Standard Angle Conventions:", bold=True),
            Text("   * 0°   = +x axis (Right / East)"),
            Text("   * 90°  = +y axis (Up / North)"),
            Text("   * 180° = -x axis (Left / West)"),
            Text("   * 270° = -y axis (Down / South)"),
            Text("======================================================"),
            Button("Back to Dashboard", index)
        ]
    )


# =============================================================================
# UNIT TESTS
# =============================================================================

def test_calculate_fx():
    """Unit tests for calculate_fx helper."""
    assert_equal(calculate_fx(100.0, 0.0), 100.0)
    assert_equal(calculate_fx(100.0, 90.0), 0.0)
    assert_equal(calculate_fx(100.0, 180.0), -100.0)


def test_calculate_fy():
    """Unit tests for calculate_fy helper."""
    assert_equal(calculate_fy(100.0, 0.0), 0.0)
    assert_equal(calculate_fy(100.0, 90.0), 100.0)
    assert_equal(calculate_fy(100.0, 270.0), -100.0)


def test_get_quadrant_label():
    """Unit tests for directional quadrant helper."""
    assert_equal(get_quadrant_label(0.0), "Due East (+x axis)")
    assert_equal(get_quadrant_label(45.0), "Quadrant I (+x, +y)")
    assert_equal(get_quadrant_label(270.0), "Due South (-y axis)")


def test_compute_resultant():
    """Unit tests for resultant calculations."""
    f1 = Force("F1", 3.0, 0.0, 3.0, 0.0)
    f2 = Force("F2", 4.0, 90.0, 0.0, 4.0)
    mag, ang = compute_resultant([f1, f2])
    assert_equal(mag, 5.0)
    assert_equal(ang, 53.13)

    empty_mag, empty_ang = compute_resultant([])
    assert_equal(empty_mag, 0.0)
    assert_equal(empty_ang, 0.0)


def test_routes():
    """Unit tests verifying route state changes and page rendering."""
    st = create_initial_state()
    assert_equal(isinstance(index(st), Page), True)
    assert_equal(isinstance(show_add_force_page(st), Page), True)
    assert_equal(isinstance(show_help_page(st), Page), True)

    add_force(st, "Pull", "10", "0")
    assert_equal(len(st.forces), 1)
    assert_equal(st.resultant_magnitude, 10.0)
    assert_equal(st.resultant_angle, 0.0)
    assert_equal(isinstance(show_summary_page(st), Page), True)

    clear_forces(st)
    assert_equal(len(st.forces), 0)
    assert_equal(st.resultant_magnitude, 0.0)

    load_preset_vectors(st)
    assert_equal(len(st.forces), 3)


test_calculate_fx()
test_calculate_fy()
test_get_quadrant_label()
test_compute_resultant()
test_routes()


# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    start_server(create_initial_state())
