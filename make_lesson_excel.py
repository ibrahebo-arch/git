# Builds an illustrated, professional Excel report for the Steam Network project.
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.drawing.image import Image as XLImage

PROJECT_DIR = r"d:\Project x"
IMG_DIR = os.path.join(PROJECT_DIR, "lesson_images")
os.makedirs(IMG_DIR, exist_ok=True)

# ---------------- styles ----------------
TITLE = Font(name="Calibri", size=20, bold=True, color="FFFFFF")
H1 = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
H2 = Font(name="Calibri", size=12, bold=True, color="1F4E78")
BODY = Font(name="Calibri", size=11)
BODY_BOLD = Font(name="Calibri", size=11, bold=True)
MONO = Font(name="Consolas", size=11)

FILL_TITLE = PatternFill("solid", fgColor="0B2D4B")
FILL_H1 = PatternFill("solid", fgColor="2E75B6")
FILL_H2 = PatternFill("solid", fgColor="DEEBF7")
FILL_ALT = PatternFill("solid", fgColor="F2F2F2")
FILL_BAD = PatternFill("solid", fgColor="FCE4D6")

WRAP = Alignment(wrap_text=True, vertical="center", horizontal="left")
CENTER = Alignment(wrap_text=True, vertical="center", horizontal="center")

thin = Side(border_style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def set_cols(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def title_row(ws, text, span):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=span)
    c = ws.cell(row=1, column=1, value=text)
    c.font = TITLE
    c.fill = FILL_TITLE
    c.alignment = CENTER
    ws.row_dimensions[1].height = 38


def section(ws, row, text, span, fill=FILL_H1):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=span)
    c = ws.cell(row=row, column=1, value=text)
    c.font = H1
    c.fill = fill
    c.alignment = WRAP
    ws.row_dimensions[row].height = 26
    return row + 1


def kv_row(ws, row, key, value, span=2, alt=False, key_font=BODY_BOLD, val_font=BODY,
           val_fill=None, row_height=28):
    ws.cell(row=row, column=1, value=key).font = key_font
    ws.cell(row=row, column=2, value=value).font = val_font
    if span > 2:
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=span)
    for col in range(1, span + 1):
        cell = ws.cell(row=row, column=col)
        cell.alignment = WRAP
        cell.border = BORDER
        if alt:
            cell.fill = FILL_ALT
        if val_fill and col >= 2:
            cell.fill = val_fill
    ws.row_dimensions[row].height = row_height
    return row + 1


def table_header(ws, row, headers):
    for i, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=i, value=h)
        c.font = H2
        c.fill = FILL_H2
        c.alignment = CENTER
        c.border = BORDER
    return row + 1


def table_row(ws, row, values, alt=False, fonts=None, aligns=None, height=26):
    for i, v in enumerate(values, start=1):
        c = ws.cell(row=row, column=i, value=v)
        c.font = (fonts[i - 1] if fonts else BODY)
        c.alignment = (aligns[i - 1] if aligns else WRAP)
        c.border = BORDER
        if alt:
            c.fill = FILL_ALT
    ws.row_dimensions[row].height = height
    return row + 1


# =====================================================
# Network data (mirrors smartlogic.py)
# =====================================================
blocks = {
    'Boiler A': (4, 2),
    'Bldg 1':   (0, 2),
    'Bldg 2':   (2, 2),
    'Bldg 3':   (0, 1),
    'Bldg 4':   (2, 1),
    'Bldg 5':   (4, 1),
    'Boiler B': (0, 0),
    'Bldg 6':   (2, 0),
    'Bldg 7':   (4, 0),
}

pipes_full = [
    ('Boiler A', 'Bldg 2', 4000),
    ('Boiler A', 'Bldg 5', 3000),
    ('Bldg 2',   'Bldg 1', 9000),
    ('Bldg 1',   'Bldg 3', 4000),
    ('Bldg 2',   'Bldg 4', 3500),
    ('Bldg 4',   'Bldg 5', 8000),
    ('Bldg 4',   'Bldg 6', 3500),
    ('Bldg 6',   'Bldg 7', 7000),
    ('Bldg 3',   'Bldg 4', 5000),
    ('Boiler B', 'Bldg 3', 3000),
    ('Boiler B', 'Bldg 6', 6000),
    ('Bldg 5',   'Bldg 7', 4000),
]


# =====================================================
# Illustration helpers (matplotlib -> PNG)
# =====================================================
def draw_network(filename, title, down=None, out_pipes=None):
    out_pipes = set(tuple(sorted(p)) for p in (out_pipes or []))
    fig, ax = plt.subplots(figsize=(9, 5.5), dpi=140)
    ax.set_title(title, fontsize=14, fontweight="bold")
    for a, b, L in pipes_full:
        k = tuple(sorted((a, b)))
        x1, y1 = blocks[a]
        x2, y2 = blocks[b]
        inactive = (down in (a, b)) or (k in out_pipes)
        color = "#C00000" if inactive else "#2E75B6"
        style = "--" if inactive else "-"
        ax.plot([x1, x2], [y1, y2], color=color, linestyle=style, linewidth=3, zorder=1)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my + 0.06, f"{L} ft", fontsize=7, ha="center",
                color="#555555", zorder=4,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))
    for name, (x, y) in blocks.items():
        is_boiler = name.startswith("Boiler")
        is_down = (name == down)
        if is_down:
            color = "#C00000"
        elif is_boiler:
            color = "#548235"
        else:
            color = "#1F4E78"
        ax.scatter([x], [y], s=900 if is_boiler else 600,
                   c=color, edgecolors="black", linewidths=1.2, zorder=3)
        ax.text(x, y, name.replace("Boiler ", "B-").replace("Bldg ", ""),
                color="white", ha="center", va="center",
                fontsize=9, fontweight="bold", zorder=4)
        ax.text(x, y - 0.22, name, ha="center", va="top", fontsize=8, zorder=4)

    ax.plot([], [], color="#2E75B6", linewidth=3, label="Active pipe")
    ax.plot([], [], color="#C00000", linewidth=3, linestyle="--", label="Inactive pipe")
    ax.scatter([], [], s=200, c="#548235", label="Boiler (online)")
    ax.scatter([], [], s=200, c="#C00000", label="Boiler (offline)")
    ax.scatter([], [], s=120, c="#1F4E78", label="Building")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02),
              ncol=5, fontsize=8, frameon=False)

    ax.set_xlim(-0.8, 4.8)
    ax.set_ylim(-0.8, 2.6)
    ax.axis("off")
    fig.tight_layout()
    path = os.path.join(IMG_DIR, filename)
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return path


def draw_flowchart(filename):
    steps = [
        "Read inputs\n(pressures, flows, lengths)",
        "Lookup steam properties\nT, rho, mu (PDF/Excel)\nwith cache",
        "Build active graph\n(remove offline boiler\nand out-of-service pipes)",
        "Route loads + aggregate\nmass flow per pipe (BFS)",
        "Thermal expansion\ndelta_L = alpha*(T-60)*L",
        "Select expansion loops\nand pipe nominal/schedule",
        "Equivalent length\nL_eq = L + fittings*D",
        "Hydraulics\nRe -> Churchill f -> dP",
        "Diameter decision\n18 -> 20 -> 24 in",
        "Export Excel + PNG\n(per case + summary)",
    ]
    fig, ax = plt.subplots(figsize=(11, 6.5), dpi=140)
    ax.set_title("Solver Pipeline (smartlogic.run_all_cases)", fontsize=14, fontweight="bold")
    n = len(steps)
    cols = 5
    w, h = 1.7, 1.1
    positions = []
    for i in range(n):
        r = i // cols
        c = i % cols
        if r == 1:
            c = cols - 1 - c
        x = c * (w + 0.5)
        y = -r * (h + 0.7)
        positions.append((x, y))
        box = FancyBboxPatch((x, y), w, h,
                             boxstyle="round,pad=0.05,rounding_size=0.15",
                             linewidth=1.5, edgecolor="#1F4E78",
                             facecolor="#DEEBF7")
        ax.add_patch(box)
        ax.text(x + w / 2, y + h / 2, f"{i+1}. {steps[i]}",
                ha="center", va="center", fontsize=8.5)
    for i in range(n - 1):
        x1, y1 = positions[i]
        x2, y2 = positions[i + 1]
        if y1 == y2 and x2 > x1:
            start = (x1 + w, y1 + h / 2); end = (x2, y2 + h / 2)
        elif y1 == y2 and x2 < x1:
            start = (x1, y1 + h / 2); end = (x2 + w, y2 + h / 2)
        else:
            start = (x1 + w / 2, y1); end = (x2 + w / 2, y2 + h)
        arr = FancyArrowPatch(start, end,
                              arrowstyle="-|>", mutation_scale=14,
                              color="#1F4E78", linewidth=1.5)
        ax.add_patch(arr)
    xs = [p[0] for p in positions]
    ys = [p[1] for p in positions]
    ax.set_xlim(min(xs) - 0.5, max(xs) + w + 0.5)
    ax.set_ylim(min(ys) - 0.5, max(ys) + h + 0.5)
    ax.axis("off")
    fig.tight_layout()
    path = os.path.join(IMG_DIR, filename)
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return path


def draw_equations(filename):
    fig, ax = plt.subplots(figsize=(10, 7.5), dpi=160)
    ax.axis("off")
    ax.set_title("Core Equations Used in the Solver", fontsize=14, fontweight="bold", pad=20)
    eqs = [
        ("Cross-section area:", r"$A=\dfrac{\pi D^{2}}{4}$"),
        ("Velocity:", r"$v=\dfrac{\dot{m}}{\rho A}$"),
        ("Reynolds number:", r"$Re=\dfrac{\rho v D}{\mu}$"),
        ("Churchill A:", r"$A=\left[2.457\ln\dfrac{1}{(7/Re)^{0.9}+0.27(\epsilon/D)}\right]^{16}$"),
        ("Churchill B:", r"$B=\left(\dfrac{37530}{Re}\right)^{16}$"),
        ("Friction factor:", r"$f=2\left[\left(\dfrac{8}{Re}\right)^{12}+\dfrac{1}{(A+B)^{1.5}}\right]^{1/12}$"),
        ("Pressure drop:", r"$\Delta P=\dfrac{2 f L\,\rho v^{2}}{144\,D}\ \ \text{[psi]}$"),
        ("Outlet pressure:", r"$P_{out}=P_{in}-\Delta P$"),
        ("Thermal expansion:", r"$\Delta L=\alpha\,(T-60)\,L$"),
        ("Equivalent length:", r"$L_{eq}=L+(2K_{gate}+n_{el}K_{el}+2H\, n_{loop})\,D$"),
        ("Two-phase specific volume:", r"$v=v_f+x(v_g-v_f),\ \ \rho=1/v$"),
    ]
    y = 0.95
    dy = 0.085
    for label, eq in eqs:
        ax.text(0.02, y, label, fontsize=11, fontweight="bold", va="top")
        ax.text(0.40, y, eq, fontsize=13, va="top")
        y -= dy
    path = os.path.join(IMG_DIR, filename)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return path


img_overall = draw_network("network_overall.png", "Steam Network - All Pipes Active")
img_caseA = draw_network("network_caseA.png",
                         "Case A: Boiler B offline, pipe Bldg6-Bldg7 out",
                         down="Boiler B", out_pipes=[("Bldg 6", "Bldg 7")])
img_caseB = draw_network("network_caseB.png",
                         "Case B: Boiler A offline, pipe Bldg5-Bldg7 out",
                         down="Boiler A", out_pipes=[("Bldg 5", "Bldg 7")])
img_caseC = draw_network("network_caseC.png",
                         "Case C: Boiler B offline, pipe Bldg5-Bldg7 out",
                         down="Boiler B", out_pipes=[("Bldg 5", "Bldg 7")])
img_flow = draw_flowchart("flowchart.png")
img_eq = draw_equations("equations.png")


# =====================================================
# Build the workbook
# =====================================================
wb = Workbook()

# Cover
ws = wb.active
ws.title = "Cover"
set_cols(ws, [22, 90])
title_row(ws, "Steam Network Reliability Analysis - Illustrated Report", 2)

r = 3
r = section(ws, r, "Document purpose", 2)
r = kv_row(ws, r, "Subject",
           "A Python engineering decision-support tool that simulates a campus steam "
           "distribution network under multiple boiler/pipe outage scenarios.", row_height=48)
r = kv_row(ws, r, "Audience", "Engineers, project reviewers, and technical stakeholders.", alt=True)
r = kv_row(ws, r, "Scope",
           "Hydraulic analysis, thermal expansion sizing, equivalent length, "
           "diameter selection, and exported results.", row_height=40)
r = kv_row(ws, r, "Source files", "smartlogic.py (solver), steam_gui.py (PyQt5 desktop UI)",
           alt=True, val_font=MONO)
r = kv_row(ws, r, "Output bundle",
           "Per-case Excel + PNG map, plus a combined All_Cases_Summary.xlsx", row_height=32)

r += 1
r = section(ws, r, "Sheet index", 2)
index_items = [
    ("1. Executive Summary",    "One-page overview of the problem, approach, and outcomes."),
    ("2. Network Topology",     "Diagram and tables of nodes and pipes."),
    ("3. Operating Cases",      "Definition and diagram for Case A, B, C."),
    ("4. Solver Pipeline",      "Illustrated flowchart of the algorithm."),
    ("5. Equations",            "All engineering equations used by the solver."),
    ("6. Worked Example",       "Step-by-step numeric walkthrough for one pipe."),
    ("7. Inputs Reference",     "All inputs, units, and where they live in code."),
    ("8. Results Reference",    "Every column produced for each pipe and what it means."),
    ("9. Modules & Functions",  "File-by-file map of code and responsibilities."),
    ("10. Limitations & Roadmap","Known issues and path to a stronger AI system."),
]
r = table_header(ws, r, ["Sheet", "Contents"])
for i, (s, c) in enumerate(index_items):
    r = table_row(ws, r, [s, c], alt=(i % 2 == 1), fonts=[BODY_BOLD, BODY])


# 1. Executive Summary
ws = wb.create_sheet("1. Executive Summary")
set_cols(ws, [26, 84])
title_row(ws, "Executive Summary", 2)

r = 3
r = section(ws, r, "Problem", 2)
r = kv_row(ws, r, "System",
           "A campus served by two boilers (A, B) supplying steam to seven buildings via a "
           "looped pipe network with elbows, gate valves, and expansion loops.", row_height=48)
r = kv_row(ws, r, "Question",
           "If a boiler or critical pipe is taken out of service, can the remaining network "
           "still deliver steam to every building above its minimum pressure?", alt=True, row_height=48)

r = section(ws, r, "Approach", 2)
approach = [
    ("Property lookup", "Saturated-water tables (T, density) extracted from PDFs via OCR; viscosity from a separate property table."),
    ("Caching", "OCR results stored in final_results_cache.json to avoid repeated scans."),
    ("Graph model", "Network represented as nodes (boilers/buildings) and edges (pipes). Outages disable nodes/edges per case."),
    ("Flow routing", "BFS from the live boiler aggregates each building's demand onto pipes along its path."),
    ("Hydraulics", "Churchill correlation friction factor, Darcy-Weisbach pressure drop, English units."),
    ("Sizing logic", "For each segment, try nominal 18 -> 20 -> 24 in and pick the smallest that keeps P_out above the minimum."),
    ("Reporting", "Per-case Excel with Expansion_Leq and Hydraulics sheets, plus a network map PNG."),
]
r = table_header(ws, r, ["Element", "Description"])
for i, (a, b) in enumerate(approach):
    r = table_row(ws, r, [a, b], alt=(i % 2 == 1), fonts=[BODY_BOLD, BODY], height=34)

r += 1
r = section(ws, r, "Outcomes the tool produces", 2)
outcomes = [
    ("Pipe-level results", "Velocity, Reynolds, friction factor, pressure drop, inlet/outlet pressure, chosen diameter."),
    ("Mechanical results", "Thermal elongation, number of expansion loops, loop H/W, equivalent length."),
    ("Network-level result", "Confirmation every building meets P_min, or an explicit alert if 24 in is still insufficient."),
    ("Visual deliverables", "PNG network map per case (active = blue, inactive = red dashed)."),
]
r = table_header(ws, r, ["Outcome", "Detail"])
for i, (a, b) in enumerate(outcomes):
    r = table_row(ws, r, [a, b], alt=(i % 2 == 1), fonts=[BODY_BOLD, BODY], height=34)


# 2. Network Topology
ws = wb.create_sheet("2. Network Topology")
set_cols(ws, [16, 16, 14, 60])
title_row(ws, "Network Topology", 4)

r = 3
img = XLImage(img_overall); img.width, img.height = 760, 470
ws.add_image(img, f"A{r}")
r += 26

r = section(ws, r, "Nodes", 4)
r = table_header(ws, r, ["Name", "Type", "Position (x,y)", "Role"])
node_rows = [
    ("Boiler A", "Boiler", "(4,2)", "Source. Pressure pressureA, flow massflowA."),
    ("Boiler B", "Boiler", "(0,0)", "Source. Pressure pressureB, flow massflowB."),
    ("Bldg 1", "Load", "(0,2)", "Demand m_dot, requires P_min."),
    ("Bldg 2", "Load", "(2,2)", "Demand m_dot, requires P_min."),
    ("Bldg 3", "Load", "(0,1)", "Demand m_dot, requires P_min."),
    ("Bldg 4", "Load", "(2,1)", "Demand m_dot, requires P_min."),
    ("Bldg 5", "Load", "(4,1)", "Demand m_dot, requires P_min."),
    ("Bldg 6", "Load", "(2,0)", "Demand m_dot, requires P_min."),
    ("Bldg 7", "Load", "(4,0)", "Demand m_dot, requires P_min."),
]
for i, row_vals in enumerate(node_rows):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[BODY_BOLD, BODY, MONO, BODY])

r += 1
r = section(ws, r, "Pipes", 4)
r = table_header(ws, r, ["From", "To", "Length (ft)", "Default elbows"])
for i, (a, b, L) in enumerate(pipes_full):
    r = table_row(ws, r, [a, b, L, 2], alt=(i % 2 == 1),
                  fonts=[BODY, BODY, BODY, BODY],
                  aligns=[WRAP, WRAP, CENTER, CENTER])


# 3. Operating Cases
ws = wb.create_sheet("3. Operating Cases")
set_cols(ws, [14, 18, 30, 50])
title_row(ws, "Operating Cases (Outage Scenarios)", 4)

r = 3
r = table_header(ws, r, ["Case", "Boiler down", "Pipe(s) out of service", "Live source"])
case_rows = [
    ("Case A", "Boiler B", "Bldg 6 -- Bldg 7", "Boiler A"),
    ("Case B", "Boiler A", "Bldg 5 -- Bldg 7", "Boiler B"),
    ("Case C", "Boiler B", "Bldg 5 -- Bldg 7", "Boiler A"),
]
for i, row_vals in enumerate(case_rows):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[BODY_BOLD, BODY, BODY, BODY], height=28)

r += 1
for label, img_path in [("Case A", img_caseA), ("Case B", img_caseB), ("Case C", img_caseC)]:
    r = section(ws, r, label, 4)
    img = XLImage(img_path); img.width, img.height = 760, 470
    ws.add_image(img, f"A{r}")
    r += 26


# 4. Solver Pipeline
ws = wb.create_sheet("4. Solver Pipeline")
set_cols(ws, [12, 90])
title_row(ws, "Solver Pipeline - Illustrated", 2)

r = 3
img = XLImage(img_flow); img.width, img.height = 900, 540
ws.add_image(img, f"A{r}")
r += 30

r = section(ws, r, "Pipeline steps in detail", 2)
r = table_header(ws, r, ["Step", "Description"])
detailed = [
    ("Read inputs", "Pull boiler pressures, building demands, pipe lengths, fitting L/D ratios, roughness, and thermal expansion coefficient from smartlogic.py."),
    ("Lookup properties", "For each pressure: get saturation temperature, density, viscosity. Two-phase mixing through quality x. Results cached."),
    ("Build active graph", "Remove the offline boiler and any out-of-service pipes for the case. Build an adjacency dictionary."),
    ("Aggregate flows", "For each load building, run BFS from the live boiler and add demand to every pipe on the path."),
    ("Thermal expansion", "delta_L = alpha * (T - 60) * L. Choose loop count by dividing delta_L into n parts that fit in the loop table."),
    ("Pipe selection", "Pick nominal diameter and schedule from PipeData.xlsx (restricted to 18, 20, 24 in)."),
    ("Equivalent length", "L_eq = L + (2*Kgate + n_el*Kel + 2*H*n_loop) * D, with D in ft."),
    ("Hydraulics", "Compute Re, Churchill A and B, friction factor f, pressure drop dP, and outlet pressure P_out."),
    ("Diameter decision", "ai_decision_agent tries 18 -> 20 -> 24 in. Smallest size meeting P_out >= P_min is selected. Otherwise raise an alert."),
    ("Export", "Per-case Excel sheets, PNG network map, and a concatenated summary workbook."),
]
for i, (a, b) in enumerate(detailed):
    r = table_row(ws, r, [a, b], alt=(i % 2 == 1), fonts=[BODY_BOLD, BODY], height=42)


# 5. Equations
ws = wb.create_sheet("5. Equations")
set_cols(ws, [24, 38, 50])
title_row(ws, "Engineering Equations", 3)

r = 3
img = XLImage(img_eq); img.width, img.height = 820, 620
ws.add_image(img, f"A{r}")
r += 34

r = section(ws, r, "Equation reference table", 3)
r = table_header(ws, r, ["Quantity", "Formula (code form)", "Notes"])
eq_rows = [
    ("Area", "A = pi * D**2 / 4", "D in ft -> A in ft^2"),
    ("Mass flow per second", "m_dot_s = m_dot_lb_hr / 3600", "Convert lb/hr to lb/s"),
    ("Velocity", "v = m_dot_s / (rho * A)", "ft/s; rho in lb/ft^3"),
    ("Reynolds number", "Re = rho * v * D / mu", "mu in lb/(ft*s)"),
    ("Churchill A", "A = (2.457 * ln(1 / ((7/Re)**0.9 + 0.27*(eps/D))))**16", "eps = absolute roughness"),
    ("Churchill B", "B = (37530 / Re)**16", "Note: code uses 37350; verify intent"),
    ("Friction factor", "f = 2 * ((8/Re)**12 + 1/(A+B)**1.5)**(1/12)", "Churchill 1977"),
    ("Pressure drop", "dP = 2 * f * L * rho * v**2 / (144 * D)", "psi; 144 converts lbf/ft^2 -> psi"),
    ("Outlet pressure", "P_out = P_in - dP", "psig"),
    ("Thermal expansion", "delta_L = alpha * (T - 60) * L", "alpha ~ 7e-6 /F; reference T = 60 F"),
    ("Equivalent length", "L_eq = L + (2*Kg + n_el*Ke + 2*H*n_loop) * D", "Kg=7, Ke=30 (L/D)"),
    ("Specific volume (two-phase)", "v = v_f + x * (v_g - v_f)", "x is steam quality"),
    ("Density", "rho = 1 / v", "Inverts specific volume"),
    ("Viscosity unit conversion", "mu_imp = mu_SI * 0.6719689", "kg/(m*s) -> lb/(ft*s)"),
]
for i, (a, b, c) in enumerate(eq_rows):
    r = table_row(ws, r, [a, b, c], alt=(i % 2 == 1),
                  fonts=[BODY_BOLD, MONO, BODY], height=32)


# 6. Worked Example
ws = wb.create_sheet("6. Worked Example")
set_cols(ws, [8, 26, 22, 30, 30])
title_row(ws, "Worked Example - Walkthrough (Boiler A -> Bldg 2)", 5)

r = 3
r = section(ws, r, "Illustrative inputs (verify against your actual run)", 5)
r = table_header(ws, r, ["#", "Quantity", "Symbol", "Value", "Unit"])
inputs_ex = [
    ("1", "Inlet pressure",   "P_in",     "225",            "psig"),
    ("2", "Saturation temp",  "T",        "397 (lookup)",   "F"),
    ("3", "Density",          "rho",      "0.51 (lookup)",  "lb/ft^3"),
    ("4", "Viscosity",        "mu",       "1.4e-5 (lookup)","lb/(ft*s)"),
    ("5", "Pipe length",      "L",        "4000",           "ft"),
    ("6", "Mass flow",        "m_dot",    "700000",         "lb/hr"),
    ("7", "Trial diameter",   "D",        "18 in = 1.5 ft", "ft"),
    ("8", "Roughness",        "epsilon",  "0.05e-3 m -> ft","ft"),
    ("9", "Elbows",           "n_el",     "2",              ""),
    ("10", "Gate valves",     "n_gate",   "2",              ""),
]
for i, row_vals in enumerate(inputs_ex):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[BODY_BOLD, BODY, MONO, BODY, BODY],
                  aligns=[CENTER, WRAP, WRAP, WRAP, CENTER], height=24)

r += 1
r = section(ws, r, "Step-by-step computation", 5)
r = table_header(ws, r, ["Step", "Computation", "Formula", "Meaning", "Result type"])
steps_ex = [
    ("1", "Area",                  "A = pi*D^2/4",                                "Cross-section of pipe",              "ft^2"),
    ("2", "Mass flow per second",  "m_dot_s = m_dot/3600",                        "Convert hourly to per-second",       "lb/s"),
    ("3", "Velocity",              "v = m_dot_s/(rho*A)",                         "Steam speed",                        "ft/s"),
    ("4", "Reynolds number",       "Re = rho*v*D/mu",                             "Flow regime indicator",              "-"),
    ("5", "Churchill A",           "A_C = (2.457*ln(...))^16",                    "Roughness-weighted term",            "-"),
    ("6", "Churchill B",           "B_C = (37530/Re)^16",                         "Re-based term",                      "-"),
    ("7", "Friction factor",       "f = 2*((8/Re)^12 + 1/(A_C+B_C)^1.5)^(1/12)",  "Wall resistance",                    "-"),
    ("8", "Thermal expansion",     "delta_L = alpha*(T-60)*L",                    "Pipe stretch from heat",             "ft"),
    ("9", "Loop selection",        "n_loop, H, W = table(delta_L)",               "Number and size of U-loops",         "table"),
    ("10","Equivalent length",     "L_eq = L + extras*D",                         "Effective length incl. fittings",    "ft"),
    ("11","Pressure drop",         "dP = 2*f*L_eq*rho*v^2/(144*D)",               "Push lost in this pipe",             "psi"),
    ("12","Outlet pressure",       "P_out = P_in - dP",                           "Push at receiving end",              "psig"),
    ("13","Constraint check",      "P_out >= P_min ?",                            "If false, retry with 20 in, then 24","Yes/No"),
    ("14","Decision",              "Pick smallest D satisfying check",            "Selected nominal diameter",          "in"),
]
for i, row_vals in enumerate(steps_ex):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[BODY_BOLD, BODY, MONO, BODY, BODY],
                  aligns=[CENTER, WRAP, WRAP, WRAP, CENTER], height=30)


# 7. Inputs Reference
ws = wb.create_sheet("7. Inputs Reference")
set_cols(ws, [26, 26, 14, 50])
title_row(ws, "Inputs Reference", 4)

r = 3
r = section(ws, r, "Boiler inputs", 4)
r = table_header(ws, r, ["Variable", "Default value", "Unit", "Meaning"])
boiler_in = [
    ("pressureA", 225, "psig", "Boiler A discharge pressure."),
    ("pressureB", 235, "psig", "Boiler B discharge pressure."),
    ("massflowA", 700000, "lb/hr", "Boiler A total flow capacity."),
    ("massflowB", 680000, "lb/hr", "Boiler B total flow capacity."),
]
for i, row_vals in enumerate(boiler_in):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[MONO, BODY, BODY, BODY])

r += 1
r = section(ws, r, "Building inputs", 4)
r = table_header(ws, r, ["Variable", "Default value", "Unit", "Meaning"])
bldg_in = [
    ("massflow1..7", "varies", "lb/hr", "Steam demand at each building."),
    ("pressure1..7", "varies", "psig",  "Minimum required pressure at each building."),
]
for i, row_vals in enumerate(bldg_in):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[MONO, BODY, BODY, BODY])

r += 1
r = section(ws, r, "Pipe geometry inputs", 4)
r = table_header(ws, r, ["Variable", "Default value", "Unit", "Meaning"])
pipe_in = [
    ("lengthAto5 / lengthAto2", "3000 / 4000", "ft", "Pipe runs from Boiler A."),
    ("lengthBto3 / lengthBto6", "3000 / 6000", "ft", "Pipe runs from Boiler B."),
    ("length2to1 / length2to4", "9000 / 3500", "ft", "Inter-building runs from Bldg 2."),
    ("length1to3 / length4to3", "4000 / 5000", "ft", "Inter-building runs to Bldg 3."),
    ("length4to6 / length4to5", "3500 / 8000", "ft", "Inter-building runs from Bldg 4."),
    ("length5to7 / length7to6", "4000 / 7000", "ft", "Loop-closing runs."),
]
for i, row_vals in enumerate(pipe_in):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[MONO, BODY, BODY, BODY])

r += 1
r = section(ws, r, "Fitting and material constants", 4)
r = table_header(ws, r, ["Variable", "Default value", "Unit", "Meaning"])
const_in = [
    ("gatevalve_ld", 7, "L/D", "Equivalent length ratio for gate valves."),
    ("elbow_ld", 30, "L/D", "Equivalent length ratio for elbows."),
    ("roughness", "0.05e-3", "m", "Absolute pipe roughness."),
    ("alpha", "7e-6", "1/F", "Thermal expansion coefficient (steel approx)."),
]
for i, row_vals in enumerate(const_in):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[MONO, BODY, BODY, BODY])

r += 1
r = section(ws, r, "External files", 4)
r = table_header(ws, r, ["Path variable", "Default file", "Format", "Used for"])
files_in = [
    ("path_temp",      "appendix2_englishunits_1.pdf", "PDF",  "Saturation T from saturated-water pressure table."),
    ("path_density",   "appendix2_englishunits_1.pdf", "PDF",  "Specific volumes v_f, v_g -> density."),
    ("path_viscosity", "htappendix01.pdf",             "PDF",  "SI viscosity table (page 14), converted to imperial."),
    ("path_loops",     "pipe extension.xlsx",          "XLSX", "Expansion-loop H, W ranges by nominal size."),
    ("path_sch",       "PipeData.xlsx",                "XLSX", "Nominal, schedule, and inner radius."),
]
for i, row_vals in enumerate(files_in):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[MONO, MONO, BODY, BODY], height=30)


# 8. Results Reference
ws = wb.create_sheet("8. Results Reference")
set_cols(ws, [22, 14, 60])
title_row(ws, "Results Reference (Columns Produced)", 3)

r = 3
r = section(ws, r, "Expansion_Leq sheet", 3)
r = table_header(ws, r, ["Column", "Unit", "Meaning"])
exp_cols = [
    ("Case",      "",     "Operating case label."),
    ("From / To", "",     "Endpoints of the pipe segment."),
    ("Status",    "",     "ACTIVE or INACTIVE under this case."),
    ("L_ft",      "ft",   "Physical pipe length."),
    ("T_F",       "F",    "Steam temperature assumed in the segment."),
    ("DeltaL_ft", "ft",   "Thermal elongation."),
    ("Loops",     "-",    "Number of U-shaped expansion loops chosen."),
    ("H_ft / W_ft","ft",  "Loop dimensions from the expansion-loop table."),
    ("Nominal / Schedule", "in / -", "Selected pipe size and schedule."),
    ("D_in / D_ft", "in / ft", "Inner diameter from the catalog."),
    ("Leq_ft",    "ft",   "Equivalent length with fittings included."),
]
for i, row_vals in enumerate(exp_cols):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[BODY_BOLD, BODY, BODY])

r += 1
r = section(ws, r, "Hydraulics sheet", 3)
r = table_header(ws, r, ["Column", "Unit", "Meaning"])
hyd_cols = [
    ("Case",          "",        "Operating case label."),
    ("From / To",     "",        "Endpoints of the pipe segment."),
    ("Local_T_F",     "F",       "Steam temperature at pipe inlet."),
    ("m_dot_lb_hr",   "lb/hr",   "Aggregated mass flow through this pipe."),
    ("P_in_psig",     "psig",    "Inlet pressure (parent node)."),
    ("v_ft_s",        "ft/s",    "Steam velocity."),
    ("Re",            "-",       "Reynolds number."),
    ("A, B",          "-",       "Churchill intermediate terms."),
    ("f",             "-",       "Darcy friction factor."),
    ("dP_psi",        "psi",     "Pressure drop along the pipe."),
    ("P_out_psig",    "psig",    "Outlet pressure (P_in for downstream pipe)."),
    ("D_ft",          "ft",      "Selected diameter after the 18/20/24 logic."),
]
for i, row_vals in enumerate(hyd_cols):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[BODY_BOLD, BODY, BODY])

r += 1
r = section(ws, r, "Output files", 3)
r = table_header(ws, r, ["File", "Type", "Contents"])
out_files = [
    ("Case A_results.xlsx / B / C", "XLSX", "Two sheets: Expansion_Leq and Hydraulics for that case."),
    ("Case A_map.png / B / C",      "PNG",  "Network diagram colored by activity for that case."),
    ("All_Cases_Summary.xlsx",      "XLSX", "Concatenated Expansion_All and Hydraulics_All across all cases."),
    ("final_results_cache.json",    "JSON", "Cached steam property lookups keyed by pressure and quality."),
]
for i, row_vals in enumerate(out_files):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[MONO, BODY, BODY], height=30)


# 9. Modules & Functions
ws = wb.create_sheet("9. Modules & Functions")
set_cols(ws, [28, 22, 60])
title_row(ws, "Modules & Functions Map", 3)

r = 3
r = section(ws, r, "smartlogic.py", 3)
r = table_header(ws, r, ["Function", "Category", "Responsibility"])
funcs = [
    ("normalize_key",                 "Cache",         "Deterministic cache key from pressure (and quality)."),
    ("load_results / save_result",    "Cache",         "Read/write the JSON property cache."),
    ("finding_the_temp",              "Property",      "Saturation temperature from the PDF pressure table."),
    ("finding_the_density",           "Property",      "Specific volume / density with optional quality x."),
    ("finding_the_viscosity",         "Property",      "Viscosity from the SI table (page 14) with unit conversion."),
    ("finding_the_sch",               "Catalog",       "Schedule lookup by inner radius from PipeData.xlsx."),
    ("finding_expansion_loop",        "Catalog",       "H, W for expansion loops from pipe extension.xlsx."),
    ("get_fluid_props",               "Property",      "One-call wrapper returning (T, rho, mu) for a given pressure."),
    ("build_active_graph",            "Topology",      "Adjacency list of pipes active for the case."),
    ("find_path",                     "Graph",         "BFS pathfinder from boiler to a building."),
    ("compute_pipe_flows",            "Flow",          "Accumulates mass flow on every pipe along load paths."),
    ("pick_nominal_and_schedule",     "Sizing",        "Restricts nominal selection to 18, 20, 24 in."),
    ("choose_loop_for_deltaL",        "Sizing",        "Selects number of expansion loops and their H, W."),
    ("compute_expansion_for_pipe",    "Sizing",        "Combines thermal expansion, loop choice, and L_eq."),
    ("hydraulics_for_pipe",           "Hydraulics",    "Velocity, Re, Churchill A/B, f, dP, P_out."),
    ("ai_decision_agent",             "Decision",      "Tries 18 -> 20 -> 24 in until P_out >= P_min."),
    ("build_expansion_table_for_case","Reporting",     "Builds the Expansion_Leq DataFrame for one case."),
    ("build_hydraulics_table_for_case","Reporting",    "Builds the Hydraulics DataFrame for one case."),
    ("draw_case_map",                 "Visualization", "Renders the case PNG map."),
    ("run_all_cases",                 "Orchestration", "Runs all cases and writes per-case + summary outputs."),
]
for i, row_vals in enumerate(funcs):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[MONO, BODY_BOLD, BODY], height=24)

r += 1
r = section(ws, r, "steam_gui.py", 3)
r = table_header(ws, r, ["Class / method", "Category", "Responsibility"])
gui_funcs = [
    ("SolverThread",              "Thread", "Runs run_all_cases() off the UI thread."),
    ("MainWindow.__init__",       "UI",     "Builds the tabbed window and snapshots defaults."),
    ("_snapshot_globals",         "State",  "Captures editable globals from smartlogic for reset."),
    ("_restore_globals",          "State",  "Restores original globals on reset."),
    ("_build_buildings_tab",      "UI",     "Editable table of building flows and minimum pressures."),
    ("_build_pipes_tab",          "UI",     "Editable table of pipe lengths."),
    ("_build_boilers_tab",        "UI",     "Editable table of boiler pressures and flows."),
    ("_build_results_tab",        "UI",     "Status, log, progress bar, open-results-folder button."),
    ("run_simulation",            "Action", "Reads edits, writes to smartlogic globals, starts solver thread."),
    ("solver_done / solver_error","Action", "Handles solver completion or errors."),
    ("open_results_folder",       "Action", "Opens the results folder in Explorer."),
]
for i, row_vals in enumerate(gui_funcs):
    r = table_row(ws, r, row_vals, alt=(i % 2 == 1),
                  fonts=[MONO, BODY_BOLD, BODY], height=24)


# 10. Limitations & Roadmap
ws = wb.create_sheet("10. Limitations & Roadmap")
set_cols(ws, [30, 80])
title_row(ws, "Limitations and Roadmap", 2)

r = 3
r = section(ws, r, "Current limitations", 2)
limits = [
    ("Hardcoded absolute paths", "PDF/Excel inputs and the output folder are pinned to a single user path. Must be edited per machine."),
    ("Cache key mismatch risk",  "save_result and normalize_key use slightly different key formats. Some saves may not be reused as intended."),
    ("OCR fragility",            "PDF parsing depends on scan quality, page numbers, and table layout. Format drift can break extraction."),
    ("Rigid column indices",     "Excel parsers assume fixed column positions. Source-file changes can silently corrupt results."),
    ("Minimal validation",       "Inputs are converted to float but not range-checked. GUI does not yet enforce engineering bounds."),
    ("Local heuristic sizing",   "Diameter selection is greedy per segment, not a global optimization across the network."),
    ("Single-temperature assumption", "Each segment uses an upstream T; condensation, heat loss along the line, and reheat are not modeled."),
]
for i, (a, b) in enumerate(limits):
    r = kv_row(ws, r, a, b, alt=(i % 2 == 1),
               val_fill=FILL_BAD if i == 0 else None, row_height=38)

r += 1
r = section(ws, r, "Suggested engineering improvements", 2,
            fill=PatternFill("solid", fgColor="548235"))
improvements = [
    ("Config-driven paths",     "Move file paths and constants into a YAML/JSON config; allow relative paths from project root."),
    ("Requirements + setup",    "Add requirements.txt, README, and a check script verifying Tesseract and Poppler availability."),
    ("Unified cache API",       "Single normalize_key used by both load and save. Add unit tests for cache hits."),
    ("Structured logging",      "Replace prints with a logger including case, segment, and step context."),
    ("Engineering validations", "Range and unit checks for pressures, flows, dimensions; warnings for unrealistic combinations."),
    ("Automated tests",         "Unit tests for interpolation, Churchill friction, BFS, case activation, and end-to-end smoke tests."),
]
for i, (a, b) in enumerate(improvements):
    r = kv_row(ws, r, a, b, alt=(i % 2 == 1), row_height=36)

r += 1
r = section(ws, r, "Path to a stronger AI-grade system", 2,
            fill=PatternFill("solid", fgColor="1F4E78"))
ai_steps = [
    ("Data-driven correction",   "Train a residual model on measured vs predicted pressures to learn roughness/friction corrections automatically."),
    ("Global optimization",      "Replace the 18 -> 20 -> 24 try-loop with a true optimizer minimizing total cost under pressure constraints."),
    ("Anomaly detection",        "Flag implausible flow, pressure, or property values before they propagate into the solver."),
    ("Surrogate modeling",       "Train a regression/neural surrogate on solver outputs for near-instant what-if analyses."),
    ("Scenario reasoning agent", "LLM/agent layer over the solver to explain results, propose remediation, and run interactive what-ifs."),
]
for i, (a, b) in enumerate(ai_steps):
    r = kv_row(ws, r, a, b, alt=(i % 2 == 1), row_height=42)


# Save
out_path = os.path.join(PROJECT_DIR, "Project_Illustrated_Report.xlsx")
wb.save(out_path)
print("Saved:", out_path)
