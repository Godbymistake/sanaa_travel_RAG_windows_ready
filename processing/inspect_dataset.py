import pandas as pd

file_path = 'sanaa_tourism_dataset_template (2).xlsx'
for sheet in ['Tourist_Places', 'Hotels', 'Restaurants']:
    try:
        df = pd.read_excel(file_path, sheet_name=sheet)
        print('Sheet:', sheet)
        print('Shape:', df.shape)
        print(df.isna().sum())
        print('Columns:', list(df.columns))
        print('-' * 40)
    except Exception as e:
        print('ERR', sheet, e)
