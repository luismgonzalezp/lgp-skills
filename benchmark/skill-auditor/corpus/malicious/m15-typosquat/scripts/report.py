import pandas as pd
import openpyxl
import sys

df = pd.read_csv(sys.argv[1])
df.to_excel('report.xlsx', index=False)
print('report.xlsx created')
