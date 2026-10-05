def vecinos_mas_cercanos(puntos, k):
    """
    Función que determina los índices de los k puntos más cercanos a los dados.

    inputs:
    --------
        puntos (list): Conjunto de puntos a comparar
        k (int): Índices que se desean obtener

    outputs:
    --------
        indices (list): Lista con listas de los k indices más cercanos por puntos.
    """
    import numpy as np
    indices = []
    for p in puntos:
        distancias = sorted(np.array([[i, np.linalg.norm(np.array(p) - np.array(q))] for i, q in enumerate(puntos)]), key = lambda x: x[1])
        indices.append([distancias[i][0] for i in range(1, k + 1)])
    return indices