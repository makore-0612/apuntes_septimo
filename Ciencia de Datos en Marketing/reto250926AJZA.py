def resumen_por_canal(df):
    df['impresiones'] = df['impresiones'].fillna(df.groupby('canal')['impresiones'].transform('median'))
    df['clics'] = df['clics'].fillna(df.groupby('canal')['clics'].transform('median'))
    df['costo'] = df['costo'].fillna(df.groupby('canal')['costo'].transform('median'))
    df['CTR'] = df['clics'] / df['impresiones']
    df['CPA'] = df['costo'] / df['conversiones']
    resumen = df.groupby('canal').agg({'CTR': 'mean', 'CPA': 'mean', 'costo': 'sum'})
    return resumen