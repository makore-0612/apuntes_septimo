def ingreso_por_region(df):
    """ 
    Función que calcula la el ingreso por región donde se vendieron más de 20 unidades.

    inputs:
    --------    
        df - pd.DataFrame: Registros con información de ventas y regiones

    outputs:
    -------- 
        pd.DataFrame: Ingresos agrupados por region y ordenados.
    """
    df['cantidad'] = df['cantidad'].fillna(df.groupby('region')['cantidad'].transform('median'))
    df['precio_unitario'] = df['precio_unitario'].fillna(df.groupby('region')['precio_unitario'].transform('median'))
    df['ingreso'] = df['cantidad'] * df['precio_unitario']
    Registros = df[df['cantidad'] > 20]
    total_region = Registros.groupby('region')['ingreso'].sum()
    return total_region.reset_index().sort_values(by = 'ingreso', ascending = False)
    # La que genera mas es occidente