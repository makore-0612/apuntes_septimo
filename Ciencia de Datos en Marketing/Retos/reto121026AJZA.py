def distancia_tienda_mas_cercana(clientes, tiendas):
    """ 
    Función que calcula las distancias de un cliente a su tienda más cercana

    inputs:
    --------
        clientes (list): Latitud y longitud de cada cliente
        tiendas (list): Latitud y longitud de cada tienda

    outputs:
    --------
        np.array: Array de distancias de cada cliente a la más cercana

    example:
    --------
        distancia_tienda_mas_cercana([(0,1)], [(0,0), (0,10)]) → [111.2]
    """
    import numpy as np
    clientes_coord = np.array(clientes) * np.pi/180
    tiendas_coord = np.array(tiendas) * np.pi/180
    diferencias_lat = clientes_coord[:, 0].reshape(-1, 1) - tiendas_coord[:, 0]
    diferencias_lon = clientes_coord[:, 1].reshape(-1, 1) - tiendas_coord[:, 1]
    alpha = np.sin(diferencias_lat / 2)**2 + np.cos(clientes_coord[:, 0].reshape(-1,  1)) * np.cos(tiendas_coord[:, 0]) * np.sin(diferencias_lon / 2)**2
    c = 2 * np.arcsin(np.sqrt(alpha))
    d = 6371.0088 * c
    return np.min(d, axis = 1)

distancia_tienda_mas_cercana([(0,1), (0,9), (0,5)], [(0,0), (0,10)])