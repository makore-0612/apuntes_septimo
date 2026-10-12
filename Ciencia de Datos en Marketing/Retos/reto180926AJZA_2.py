def rotar(matriz):
    """ 
    Función que rota una matriz 90° en sentido horario

    inputs:
    --------
        matriz (list): Matriz a rotar
    
    outputs:
    --------
        list: Matriz rotada
    """
    return [[matriz[i][j] for i in range(len(matriz))][::-1] for j in range(len(matriz[0]))]