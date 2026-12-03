"""
CISC 106 Final Project: 2D Force Vector Calculator
Author: Alex Irizarry
Description: A Drafter web application that helps engineering students break down
             2D force vectors into x/y components and calculate overall magnitude
             and direction angle, complete with live SVG vector artwork.
"""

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
    route, Page, Text, Button, TextBox, Row, SVG,
    start_server, set_site_information, set_website_title,
    set_website_theme, add_website_css
)
from bakery import assert_equal


# =============================================================================
# SITE CONFIGURATION & BUILT-IN THEME (Runs at module level before build)
# =============================================================================

set_website_title("2D Force Vector Calculator")
set_website_theme("dark")  # Official Drafter bundled theme: "default", "dark", or "none"

add_website_css(
    "body",
    "font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6;"
)
add_website_css(
    "button",
    "border-radius: 6px; font-weight: 600; margin: 4px; padding: 8px 14px;"
)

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
# HELPER / MATH & ARTWORK FUNCTIONS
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


def build_vector_diagram(forces: list[Force], res_mag: float, res_ang: float) -> SVG:
    """Generates live SVG vector artwork plotting all active forces and the resultant."""
    cx, cy = 140, 140
    max_radius = 100.0
    max_force = max([f.magnitude for f in forces] + [res_mag, 1.0])
    scale = max_radius / max_force

    # Draw individual applied forces in cyan
    force_lines = ""
    for f in forces:
        rad = math.radians(f.angle)
        end_x = round(cx + (f.magnitude * scale) * math.cos(rad), 1)
        end_y = round(cy - (f.magnitude * scale) * math.sin(rad), 1)
        force_lines += (
            f'<line x1="{cx}" y1="{cy}" x2="{end_x}" y2="{end_y}" '
            f'stroke="#38bdf8" stroke-width="2.5" stroke-dasharray="4,2" />'
            f'<circle cx="{end_x}" cy="{end_y}" r="3.5" fill="#38bdf8" />'
        )

    # Draw net resultant vector in bright amber/gold
    resultant_svg = ""
    if res_mag > 0:
        res_rad = math.radians(res_ang)
        rx = round(cx + (res_mag * scale) * math.cos(res_rad), 1)
        ry = round(cy - (res_mag * scale) * math.sin(res_rad), 1)
        resultant_svg = (
            f'<line x1="{cx}" y1="{cy}" x2="{rx}" y2="{ry}" '
            f'stroke="#f59e0b" stroke-width="4" />'
            f'<circle cx="{rx}" cy="{ry}" r="5" fill="#f59e0b" />'
            f'<text x="{rx + 6}" y="{ry - 6}" fill="#fbbf24" font-size="11" '
            f'font-weight="bold">FR ({res_mag} N)</text>'
        )

    svg_markup = f"""
    <svg width="280" height="280" viewBox="0 0 280 280"
         style="background:#0f172a; border:1px solid #334155; border-radius:10px; margin:8px 0;">
        <!-- Subtle coordinate grid circles -->
        <circle cx="{cx}" cy="{cy}" r="50" fill="none" stroke="#1e293b" stroke-width="1" />
        <circle cx="{cx}" cy="{cy}" r="100" fill="none" stroke="#1e293b" stroke-width="1" />
        <!-- X and Y axes -->
        <line x1="20" y1="{cy}" x2="260" y2="{cy}" stroke="#475569" stroke-width="1.5" />
        <line x1="{cx}" y1="20" x2="{cx}" y2="260" stroke="#475569" stroke-width="1.5" />
        <!-- Axis Labels -->
        <text x="245" y="{cy - 6}" fill="#94a3b8" font-size="11">+x</text>
        <text x="{cx + 6}" y="32" fill="#94a3b8" font-size="11">+y</text>
        {force_lines}
        {resultant_svg}
        <!-- Origin Pin -->
        <circle cx="{cx}" cy="{cy}" r="4" fill="#f8fafc" />
    </svg>
    """
    return SVG(svg_markup)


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
    """Route 1 / Page 1: Renders the main dashboard with active forces, SVG plot, and results."""
    force_rows = []
    for idx, f in enumerate(state.forces, start=1):
        force_rows.append(
            Text(
                f"  [{idx}] {f.name}  │  {f.magnitude} N @ {f.angle}°  "
                f"→  Fx = {f.fx} N, Fy = {f.fy} N"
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

    diagram = build_vector_diagram(
        state.forces,
        state.resultant_magnitude,
        state.resultant_angle
    )

    header = [
        Text("2D ENGINEERING STATICS — FORCE VECTOR SOLVER", bold=True),
        Text(f"Status: {state.status_message}"),
        Text("──────────────────────────────────────────────────────"),
        Text("LIVE FREE-BODY VECTOR DIAGRAM (Cyan = Applied | Gold = Resultant)", bold=True),
        diagram,
        Text("──────────────────────────────────────────────────────"),
        Text(f"ACTIVE FORCE SYSTEM ({len(state.forces)} Vector(s))", bold=True),
    ]

    footer = [
        Text("──────────────────────────────────────────────────────"),
        Text("NET RESULTANT VECTOR", bold=True),
        Text(f"   • Resultant Magnitude (FR):  {state.resultant_magnitude} N"),
        Text(f"   • Direction Angle (θ):       {state.resultant_angle}°"),
        Text(f"   • Vector Orientation:        {quadrant_info}"),
        Text("──────────────────────────────────────────────────────"),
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
            Text("ADD NEW 2D FORCE VECTOR", bold=True),
            Text("Enter the vector label, magnitude in Newtons, and standard angle:"),
            Text("──────────────────────────────────────────────────────"),
            Text("1. Force Label (e.g., Cable Tension A, Applied Load):"),
            TextBox("force_name", "Cable Tension A"),
            Text("2. Force Magnitude in Newtons (must be >= 0):"),
            TextBox("magnitude", "100"),
            Text("3. Direction Angle in Degrees (counterclockwise from +x axis):"),
            TextBox("angle", "45"),
            Text("──────────────────────────────────────────────────────"),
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
        Text("RECTANGULAR COMPONENT BREAKDOWN (Fx & Fy)", bold=True),
        Text("──────────────────────────────────────────────────────"),
    ]
    total_x = 0.0
    total_y = 0.0

    if not state.forces:
        summary_lines.append(Text("  No forces available to break down."))
    else:
        for f in state.forces:
            summary_lines.append(
                Text(
                    f"  • {f.name} ({f.magnitude} N @ {f.angle}°)  →  "
                    f"Fx = {f.fx} N  |  Fy = {f.fy} N"
                )
            )
            total_x += f.fx
            total_y += f.fy

    summary_lines.extend([
        Text("──────────────────────────────────────────────────────"),
        Text("EQUILIBRIUM COMPONENT SUMS", bold=True),
        Text(f"   • Sum of Horizontal Forces (ΣFx):  {round(total_x, 2)} N"),
        Text(f"   • Sum of Vertical Forces (ΣFy):    {round(total_y, 2)} N"),
        Text(f"   • Net Resultant Magnitude (FR):    {state.resultant_magnitude} N"),
        Text(f"   • Net Resultant Angle (θ):         {state.resultant_angle}°"),
        Text("──────────────────────────────────────────────────────"),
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
    diagram_ref = SVG("""
    <svg width="260" height="160" viewBox="0 0 260 160"
         style="background:#0f172a; border:1px solid #334155; border-radius:10px; margin:8px 0;">
        <line x1="40" y1="130" x2="220" y2="130" stroke="#38bdf8" stroke-width="3" />
        <line x1="220" y1="130" x2="220" y2="30" stroke="#34d399" stroke-width="3" stroke-dasharray="4,2" />
        <line x1="40" y1="130" x2="220" y2="30" stroke="#f59e0b" stroke-width="3.5" />
        <text x="115" y="148" fill="#38bdf8" font-size="12" font-weight="bold">Fx = F·cos(θ)</text>
        <text x="155" y="80" fill="#34d399" font-size="12" font-weight="bold">Fy = F·sin(θ)</text>
        <text x="95" y="65" fill="#fbbf24" font-size="12" font-weight="bold">F (Magnitude)</text>
        <text x="72" y="122" fill="#f8fafc" font-size="11">θ</text>
    </svg>
    """)

    return Page(
        state,
        [
            Text("ENGINEERING STATICS — VECTOR FORMULA REFERENCE", bold=True),
            diagram_ref,
            Text("1. Horizontal Component:   Fx = F · cos(θ)"),
            Text("2. Vertical Component:     Fy = F · sin(θ)"),
            Text("3. Resultant Magnitude:    FR = √( (∑Fx)² + (∑Fy)² )"),
            Text("4. Resultant Direction:    θ  = atan2( ∑Fy, ∑Fx )"),
            Text("──────────────────────────────────────────────────────"),
            Text("Standard Angle Conventions:", bold=True),
            Text("   • 0°   = +x axis (Right / East)"),
            Text("   • 90°  = +y axis (Up / North)"),
            Text("   • 180° = -x axis (Left / West)"),
            Text("   • 270° = -y axis (Down / South)"),
            Text("──────────────────────────────────────────────────────"),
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
