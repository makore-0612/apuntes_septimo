def un_paso_kmeans(puntos, centroides):
    """ 
    Función que ejecuta una iteración del algoritmo KMeans

    inputs:
    --------
        puntos (list): Lista de puntos en el espacio
        centroides (list): Lista de centroides iniciales

    outputs:
    --------
        new_centroides (list): Lista de centroides actualizados
    """
    indices = []
    new_centroides = []
    for p in puntos:
        dist_min = 100000000
        centroide_cercano = None
        for i, c in enumerate(centroides):
            dist_act = ((p[0]-c[0])**2 + (p[1]-c[1])**2)**(1/2)
            if dist_act < dist_min:
                dist_min = dist_act
                centroide_cercano = i
        indices.append(centroide_cercano)
    if len(puntos) == 1:
        centroides[indices[0]] = puntos[0]
        return centroides
    for j, c in enumerate(centroides):
        x = 0
        y = 0
        puntos_totales = 0
        for i, p in enumerate(puntos):
            if indices[i] == j:
                x += p[0]
                y += p[1]
                puntos_totales += 1
        x /= puntos_totales
        y /= puntos_totales
        new_centroides.append((x, y))
    return new_centroides   