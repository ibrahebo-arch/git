import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import pathlib
import math

# Load workbook
wb_path = pathlib.Path(r'd:\Project x\NE312_WorkedExample_Solver.xlsx')
wb = openpyxl.load_workbook(wb_path)

# Remove old solution sheets if they exist
for sheet_name in ['Part I - Best Diameter', 'Thermal Expansion', 'Equivalent Lengths']:
    if sheet_name in wb.sheetnames:
        del wb[sheet_name]

# ============================================================================
# SHEET 1: PART I - BEST PIPE DIAMETER
# ============================================================================
ws1 = wb.create_sheet('Part I - Best Diameter', 1)

# Header
ws1['A1'] = 'PART I: BEST PIPE DIAMETER (Schedule 40 Steel)'
ws1['A1'].font = Font(bold=True, size=12)
ws1.merge_cells('A1:G1')

# Column headers
headers = ['Scenario', 'Mass Flow (lb/hr)', 'Pressure (psig)', 'T_sat (°F)', 'rho (lb/ft³)', 'Test Diameter (in)', 'Recommended?']
for col, header in enumerate(headers, 1):
    cell = ws1.cell(row=3, column=col)
    cell.value = header
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")

# Data for Part I scenarios
scenarios = [
    ('a', 600000, 230),
    ('b', 600000, 180),
    ('c', 400000, 230),
    ('d', 400000, 180),
    ('e', 150000, 180),
    ('f', 150000, 130),
    ('g', 80000, 130)
]

# Approximate T_sat and rho values (from steam tables)
steam_data = {
    (230, 'psig'): (396, 0.52),
    (180, 'psig'): (373, 0.60),
    (130, 'psig'): (345, 0.73)
}

row = 4
for letter, m_dot, pressure in scenarios:
    ws1.cell(row=row, column=1).value = letter
    ws1.cell(row=row, column=2).value = m_dot
    ws1.cell(row=row, column=3).value = pressure
    
    # Lookup steam properties
    if (pressure, 'psig') in steam_data:
        t_sat, rho = steam_data[(pressure, 'psig')]
        ws1.cell(row=row, column=4).value = t_sat
        ws1.cell(row=row, column=5).value = rho
    
    ws1.cell(row=row, column=6).value = '--- Test diameters: 12", 14", 16", 18", 20", 24" ---'
    ws1.cell(row=row, column=7).value = '(See pressure drop calc)'
    
    row += 1

ws1.column_dimensions['A'].width = 12
ws1.column_dimensions['B'].width = 18
ws1.column_dimensions['C'].width = 15
ws1.column_dimensions['D'].width = 12
ws1.column_dimensions['E'].width = 14
ws1.column_dimensions['F'].width = 20
ws1.column_dimensions['G'].width = 15

ws1.append([])
ws1.append(['METHODOLOGY:', 'For each scenario, use the Worked Example sheet:'])
ws1.append(['1. Set P_in = given pressure (psig)'])
ws1.append(['2. Set m_dot = given mass flow rate (lb/hr)'])
ws1.append(['3. Test each diameter: 12", 14", 16", 18", 20", 24"'])
ws1.append(['4. Find which diameter gives P_out ≥ P_min'])
ws1.append(['5. Record the SMALLEST acceptable diameter'])

# ============================================================================
# SHEET 2: THERMAL EXPANSION
# ============================================================================
ws2 = wb.create_sheet('Thermal Expansion', 2)

# Header
ws2['A1'] = 'THERMAL EXPANSION CALCULATION (1000 ft of pipe, initial T = 40°F)'
ws2['A1'].font = Font(bold=True, size=12)
ws2.merge_cells('A1:G1')

# Column headers
headers2 = ['Scenario', 'Diameter (in)', 'Pressure (psig)', 'T_sat (°F)', 'ΔT = T_sat - 40', 'α (1/°F)', 'ΔL (inches)']
for col, header in enumerate(headers2, 1):
    cell = ws2.cell(row=3, column=col)
    cell.value = header
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")

# Thermal expansion scenarios
thermal_scenarios = [
    ('a', 12, 250),
    ('b', 12, 150),
    ('c', 24, 250),
    ('d', 24, 150)
]

# Thermal expansion coefficient: α = 7e-6 1/°F
# Pipe length: L = 1000 ft = 12000 inches
# Formula: ΔL_inches = α × ΔT × L_feet × 12

alpha = 7e-6  # 1/°F
L_pipe = 1000  # feet

steam_data_thermal = {
    (250, 'psig'): 406,
    (150, 'psig'): 356
}

row = 4
for letter, diameter, pressure in thermal_scenarios:
    ws2.cell(row=row, column=1).value = letter
    ws2.cell(row=row, column=2).value = diameter
    ws2.cell(row=row, column=3).value = pressure
    
    if (pressure, 'psig') in steam_data_thermal:
        t_sat = steam_data_thermal[(pressure, 'psig')]
        ws2.cell(row=row, column=4).value = t_sat
        
        delta_T = t_sat - 40
        ws2.cell(row=row, column=5).value = delta_T
        ws2.cell(row=row, column=6).value = alpha
        
        # Calculate thermal expansion in inches
        delta_L_ft = alpha * delta_T * L_pipe
        delta_L_inches = delta_L_ft * 12
        ws2.cell(row=row, column=7).value = round(delta_L_inches, 2)
    
    row += 1

ws2.column_dimensions['A'].width = 12
ws2.column_dimensions['B'].width = 14
ws2.column_dimensions['C'].width = 14
ws2.column_dimensions['D'].width = 12
ws2.column_dimensions['E'].width = 14
ws2.column_dimensions['F'].width = 12
ws2.column_dimensions['G'].width = 15

ws2.append([])
ws2.append(['FORMULA:', 'ΔL = α × (T_sat - 40°F) × L_pipe × 12'])
ws2.append(['WHERE:'])
ws2.append(['α = thermal expansion coefficient = 7e-6 1/°F'])
ws2.append(['T_sat = saturation temperature (from steam tables)'])
ws2.append(['L_pipe = 1000 ft = 12000 inches'])
ws2.append(['ΔL = thermal expansion in inches'])

# ============================================================================
# SHEET 3: EQUIVALENT LENGTHS
# ============================================================================
ws3 = wb.create_sheet('Equivalent Lengths', 3)

# Header
ws3['A1'] = 'EQUIVALENT LENGTH CALCULATION (Schedule 40 Steel)'
ws3['A1'].font = Font(bold=True, size=12)
ws3.merge_cells('A1:H1')

# Column headers
headers3 = ['Scenario', 'L_pipe (ft)', 'D (in)', 'D (ft)', 'Globe Valves', 'Gate Valves', 'Elbows (90°)', 'L_eq (ft)']
for col, header in enumerate(headers3, 1):
    cell = ws3.cell(row=3, column=col)
    cell.value = header
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")

# Equivalent length coefficients
K_globe = 340  # L/D for globe valve (fully open)
K_gate = 7     # L/D for gate valve (fully open)
K_elbow = 30   # L/D for 90-degree elbow

# Equivalent length scenarios
eq_scenarios = [
    ('a', 3000, 14, 2, 0, 28),   # 3000 ft, 14" pipe, 2 globe valves, 0 gate valves, 28 elbows
    ('b', 4000, 16, 0, 2, 28),   # 4000 ft, 16" pipe, 0 globe valves, 2 gate valves, 28 elbows
    ('c', 3500, 18, 0, 2, 40),   # 3500 ft, 18" pipe, 0 gate valves, 2 gate valves, 40 elbows
    ('d', 6000, 24, 0, 2, 50)    # 6000 ft, 24" pipe, 0 gate valves, 2 gate valves, 50 elbows
]

row = 4
for letter, L_pipe, D_in, n_globe, n_gate, n_elbow in eq_scenarios:
    D_ft = D_in / 12
    
    ws3.cell(row=row, column=1).value = letter
    ws3.cell(row=row, column=2).value = L_pipe
    ws3.cell(row=row, column=3).value = D_in
    ws3.cell(row=row, column=4).value = round(D_ft, 4)
    ws3.cell(row=row, column=5).value = n_globe
    ws3.cell(row=row, column=6).value = n_gate
    ws3.cell(row=row, column=7).value = n_elbow
    
    # Calculate equivalent length
    L_eq = L_pipe + (n_globe * K_globe * D_ft) + (n_gate * K_gate * D_ft) + (n_elbow * K_elbow * D_ft)
    ws3.cell(row=row, column=8).value = round(L_eq, 1)
    
    row += 1

ws3.column_dimensions['A'].width = 12
ws3.column_dimensions['B'].width = 12
ws3.column_dimensions['C'].width = 10
ws3.column_dimensions['D'].width = 10
ws3.column_dimensions['E'].width = 14
ws3.column_dimensions['F'].width = 14
ws3.column_dimensions['G'].width = 14
ws3.column_dimensions['H'].width = 12

ws3.append([])
ws3.append(['FORMULA:', 'L_eq = L_pipe + (n_globe × K_globe × D) + (n_gate × K_gate × D) + (n_elbow × K_elbow × D)'])
ws3.append(['WHERE:'])
ws3.append(['K_globe = 340 L/D (globe valve equivalent length coefficient)'])
ws3.append(['K_gate = 7 L/D (gate valve equivalent length coefficient)'])
ws3.append(['K_elbow = 30 L/D (90-degree elbow equivalent length coefficient)'])
ws3.append(['D = pipe diameter in feet'])
ws3.append(['L_eq = total equivalent length in feet'])

# Save workbook
wb.save(wb_path)
print(f"✓ Workbook updated successfully!")
print(f"✓ Added 3 new sheets:")
print(f"  1. 'Part I - Best Diameter' (7 scenarios)")
print(f"  2. 'Thermal Expansion' (4 scenarios with calculated values)")
print(f"  3. 'Equivalent Lengths' (4 scenarios with calculated values)")
print(f"\nWorkbook saved to: {wb_path}")
