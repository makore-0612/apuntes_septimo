def mas_frecuente(lista):
    """ 
    Función que, dada una lista de enteros, el elemento que aparece más veces. Si hay
    empate, devuelve el menor de los empatados.

    inputs:
    --------
        lista - list: Lista de enteros en la que se desea buscar.

    outputs:
    --------    
        int: Valor más frecuente acorde a las reglas.

    ejemplo:
    --------    
        mas_frecuente([4, 4, 2, 2, 3]) → 2 (empate 4 y 2, gana el menor)
    """
    lista = sorted(lista, reverse = True)
    frecuencias = {}
    for elemento in lista:
        if elemento not in frecuencias.keys():
            frecuencias[elemento] = 1
        else:
            frecuencias[elemento] += 1
    frecuencias_ordenadas = dict(sorted(frecuencias.items(), key = lambda frec: frec[1], reverse = True))
    if len(set(list(frecuencias_ordenadas.values()))) == 1:
        return list(frecuencias_ordenadas.keys())[-1]
    i = 0
    while list(frecuencias_ordenadas.values())[i] == list(frecuencias_ordenadas.values())[i+1]:
        i += 1
        if i == len(list(frecuencias_ordenadas.values())):
            break
    return list(frecuencias_ordenadas.keys())[i]