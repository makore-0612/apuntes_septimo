def territorio_por_tienda(clientes, tiendas):
    import numpy as np
    clientes = np.array(clientes)
    tiendas = np.array(tiendas)
    diferencias_lat = clientes[:, 0].reshape(-1, 1) - tiendas[:, 0]
    diferencias_lon = clientes[:, 1].reshape(-1, 1) - tiendas[:, 1]
    dist = np.sqrt(diferencias_lat**2 + diferencias_lon**2)
    return np.bincount(np.argmin(dist, axis=1), minlength=len(tiendas)).tolist()