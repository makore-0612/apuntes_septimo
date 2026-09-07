def max_sin_repetidos(cadena):
    """ 
    Función que calcula la longitud de la subcadena más larga dentro de una cadena sin carácteres repetidos.

    inputs:
    --------
        cadena - str: Cadena en la que se desea buscar la subcadena más larga
    
    outputs:
    --------
        max - int: Longitud de la subcadena sin repetición más larga
    """
    evaluados = ""
    max = 0
    act = 0
    for i in cadena:
        if i in list(evaluados):
            evaluados = ""
            if act > max:
                max = act
            act = 0
        else:
            act += 1
        evaluados += i
    return max

max_sin_repetidos("pwwkew")