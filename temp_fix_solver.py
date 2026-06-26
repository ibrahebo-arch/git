from openpyxl import load_workbook
from pathlib import Path
path = Path(r'D:\Project x\NE312_WorkedExample_Solver.xlsx')
wb = load_workbook(path)
s = wb['Worked Example']
# Correct formula references
s['B4'] = '=B3/(Inputs!$B$3*B2)'
s['B5'] = '=Inputs!$B$3*B4*Inputs!$B$7/Inputs!$B$4'
s['B10'] = '=Inputs!$B$5 + (2*Inputs!$B$12 + Inputs!$B$10*Inputs!$B$13 + 2*Inputs!$B$15*Inputs!$B$14)*Inputs!$B$7'
s['B11'] = '=2*B8*B10*Inputs!$B$3*B4^2/(144*Inputs!$B$7)'
s['B12'] = '=Inputs!$B$1 - B11'
s['B13'] = '=B12 >= Inputs!$B$15'
wb.save(path)
print('Fixed formulas in', path)
