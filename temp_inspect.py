import pandas as pd
from openpyxl import load_workbook
wb = load_workbook('Project_Illustrated_Report.xlsx', data_only=False)
print('Sheets:', wb.sheetnames)
name = '6. Worked Example'
if name not in wb.sheetnames:
    raise SystemExit(f'Sheet not found: {name}')
sheet = wb[name]
for row in sheet.iter_rows(min_row=1, max_row=40, min_col=1, max_col=12):
    values=[]
    for cell in row:
        if cell.value is None:
            values.append('')
        elif cell.data_type == 'f':
            values.append(f'FORMULA:{cell.value}')
        else:
            values.append(str(cell.value))
    print('\t'.join(values))
