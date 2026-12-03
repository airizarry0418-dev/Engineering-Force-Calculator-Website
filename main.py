from drafter import (
    route, Page, Header, Text, Button, Row, Table, Box,
    HorizontalRule, update_style, set_website_style
)

set_website_style("water")


@route
def index(state: State) -> Page:
    """Renders a styled dashboard with a force table and highlighted results."""
    status_text = Text(f"Status: {state.status_message}")
    if "Error" in state.status_message:
        update_style(status_text, "color", "#dc2626")
    else:
        update_style(status_text, "color", "#16a34a")

    if state.forces:
        rows = [["Force Name", "Magnitude (N)", "Angle (°)", "Fx (N)", "Fy (N)"]]
        for f in state.forces:
            rows.append([f.name, f.magnitude, f.angle, f.fx, f.fy])
        forces_display = Table(rows)
    else:
        forces_display = Text("No forces currently added. Click 'Add New Force' or 'Load Presets'.")

    result_card = Box([
        Text(f"Net Resultant Magnitude: {state.resultant_magnitude} N", bold=True),
        Text(f"Net Resultant Angle: {state.resultant_angle}°", bold=True)
    ])
    update_style(result_card, "padding", "12px")
    update_style(result_card, "border", "1px solid #cbd5e1")
    update_style(result_card, "border-radius", "8px")

    return Page(
        state,
        [
            Header("2D Force Vector Calculator"),
            status_text,
            HorizontalRule(),
            Header("Applied Forces"),
            forces_display,
            HorizontalRule(),
            Header("Resultant Output"),
            result_card,
            HorizontalRule(),
            Row([
                Button("Add New Force", show_add_force_page),
                Button("Component Breakdown", show_summary_page),
                Button("Load Presets", load_preset_vectors),
                Button("Clear Forces", clear_forces),
                Button("Formula Reference", show_help_page)
            ])
        ]
    )
