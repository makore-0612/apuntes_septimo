def territorio_por_tienda(clientes, tiendas):
    import numpy as np
    clientes_coord = np.array(clientes) * np.pi/180
    tiendas_coord = np.array(tiendas) * np.pi/180
    diferencias_lat = clientes_coord[:, 0].reshape(-1, 1) - tiendas_coord[:, 0]
    diferencias_lon = clientes_coord[:, 1].reshape(-1, 1) - tiendas_coord[:, 1]
    alpha = np.sin(diferencias_lat / 2)**2 + np.cos(clientes_coord[:, 0].reshape(-1,  1)) * np.cos(tiendas_coord[:, 0]) * np.sin(diferencias_lon / 2)**2
    c = 2 * np.arcsin(np.sqrt(alpha))
    d = 6371.0088 * c
    return list(np.bincount(np.argmin(d, axis = 1)))
