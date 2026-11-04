def punto_dentro(punto, poligono):
    """
    Dice si un punto esta dentro de un poligono usando el metodo del rayo
    (se lanza un rayo horizontal a la derecha y se cuentan los cruces).

    inputs:
    ----------
        punto (tuple): coordenadas (x, y) del punto
        poligono (list): lista de vertices (x, y) del poligono en orden

    outputs:
    ----------
        dentro (bool): True si el punto esta dentro, False si no
    """
    x = punto[0]
    y = punto[1]
    n = len(poligono)
    cruces = 0
    # recorremos cada lado del poligono
    for i in range(n):
        x1 = poligono[i][0]
        y1 = poligono[i][1]
        # el siguiente vertice, si es el ultimo se regresa al primero
        if i == n - 1:
            x2 = poligono[0][0]
            y2 = poligono[0][1]
        else:
            x2 = poligono[i + 1][0]
            y2 = poligono[i + 1][1]
        # revisamos si el lado pasa por la altura del punto (un vertice arriba y el otro abajo)
        if (y1 > y) != (y2 > y):
            x_cruce = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            # si el cruce esta a la derecha del punto, cuenta
            if x < x_cruce:
                cruces = cruces + 1
    # si los cruces son impares esta adentro
    if cruces % 2 == 1:
        dentro = True
    else:
        dentro = False
    return dentro


