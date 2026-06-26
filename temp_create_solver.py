from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from pathlib import Path
out = Path(r'D:\Project x\NE312_WorkedExample_Solver.xlsx')
wb = Workbook()
ws = wb.active
ws.title = 'Inputs'
inputs = [
    ('P_in', 225, 'psig', 'Boiler inlet pressure'),
    ('T', 397, 'F', 'Saturation temperature'),
    ('rho', 0.51, 'lb/ft^3', 'Steam density'),
    ('mu', 1.4e-5, 'lb/(ft*s)', 'Steam viscosity'),
    ('L', 4000, 'ft', 'Pipe length'),
    ('m_dot', 700000, 'lb/hr', 'Mass flow'),
    ('D', 1.5, 'ft', 'Pipe diameter'),
    ('epsilon', 0.00016404199, 'ft', 'Absolute roughness (0.05e-3 m in ft)'),
    ('alpha', 7e-6, '1/F', 'Thermal expansion coefficient'),
    ('n_el', 2, 'count', 'Number of elbows'),
    ('n_gate', 2, 'count', 'Number of gate valves'),
    ('Kg', 7, 'L/D', 'Gate valve equivalent length coeff'),
    ('Ke', 30, 'L/D', 'Elbow equivalent length coeff'),
    ('n_loop', 1, 'count', 'Number of expansion loops (manual input)'),
    ('H', 10, 'ft', 'Expansion loop height (manual input)'),
    ('P_min', 100, 'psig', 'Minimum required outlet pressure')
]
for idx, row in enumerate(inputs, start=1):
    ws[f'A{idx}'] = row[0]
    ws[f'B{idx}'] = row[1]
    ws[f'C{idx}'] = row[2]
    ws[f'D{idx}'] = row[3]
ws2 = wb.create_sheet('Worked Example')
ws2['A1'] = 'Variable'
ws2['B1'] = 'Formula'
ws2['C1'] = 'Value'
ws2['D1'] = 'Unit'
rows = [
    ('A', '=PI()*Inputs!$B$7^2/4', 'ft^2'),
    ('m_dot_s', '=Inputs!$B$6/3600', 'lb/s'),
    ('v', '=B2/(Inputs!$B$3*B1)', 'ft/s'),
    ('Re', '=Inputs!$B$3*B3*Inputs!$B$7/Inputs!$B$4', ''),
    ('A_C', '=(2.457*LN(1/((7/B4)^0.9 + 0.27*(Inputs!$B$8/Inputs!$B$7))))^16', ''),
    ('B_C', '=(37530/B4)^16', ''),
    ('f', '=2*((8/B4)^12 + 1/(B5+B6)^1.5)^(1/12)', ''),
    ('delta_L', '=Inputs!$B$9*(Inputs!$B$2-60)*Inputs!$B$5', 'ft'),
    ('L_eq', '=Inputs!$B$5 + (2*Inputs!$B$12 + Inputs!$B$10*Inputs!$B$13 + 2*B12*Inputs!$B$14)*Inputs!$B$7', 'ft'),
    ('dP', '=2*B7*B8*Inputs!$B$3*B3^2/(144*Inputs!$B$7)', 'psi'),
    ('P_out', '=Inputs!$B$1 - B9', 'psig'),
    ('P_ok', '=B10 >= Inputs!$B$15', '')
]
for idx, (var, formula, unit) in enumerate(rows, start=2):
    ws2[f'A{idx}'] = var
    ws2[f'B{idx}'] = formula
    ws2[f'D{idx}'] = unit
ws2['A15'] = 'Note:'
ws2['B15'] = 'Set n_loop and H manually based on the expansion-loop table. L_eq uses manual loop inputs.'
ws3 = wb.create_sheet('Equations')
ws3.append(['Quantity', 'Formula (code form)', 'Notes'])
equations = [
    ('Area', 'A = pi * D**2 / 4', 'D in ft -> A in ft^2'),
    ('Mass flow per second', 'm_dot_s = m_dot_lb_hr / 3600', 'Convert lb/hr to lb/s'),
    ('Velocity', 'v = m_dot_s / (rho * A)', 'ft/s; rho in lb/ft^3'),
    ('Reynolds number', 'Re = rho * v * D / mu', 'mu in lb/(ft*s)'),
    ('Churchill A', 'A = (2.457 * ln(1 / ((7/Re)**0.9 + 0.27*(eps/D))))**16', 'eps = absolute roughness'),
    ('Churchill B', 'B = (37530 / Re)**16', 'Note: code uses 37350; verify intent'),
    ('Friction factor', 'f = 2 * ((8/Re)**12 + 1/(A+B)**1.5)**(1/12)', 'Churchill 1977'),
    ('Pressure drop', 'dP = 2 * f * L_eq * rho * v**2 / (144 * D)', 'psi; 144 converts lbf/ft^2 -> psi'),
    ('Outlet pressure', 'P_out = P_in - dP', 'psig'),
    ('Thermal expansion', 'delta_L = alpha * (T - 60) * L', 'alpha ~ 7e-6 /F; reference T = 60 F'),
    ('Equivalent length', 'L_eq = L + (2*Kg + n_el*Ke + 2*H*n_loop) * D', 'D in ft; Kg=7, Ke=30')
]
for eq in equations:
    ws3.append(eq)
for ws in (ws, ws2, ws3):
    for col_cells in ws.columns:
        maxlen = max((len(str(cell.value)) for cell in col_cells if cell.value is not None), default=0)
        if maxlen > 0:
            ws.column_dimensions[get_column_letter(col_cells[0].column)].width = min(60, maxlen + 2)
wb.save(out)
print('Created', out)
