def max_producto(nums: list) -> int:
    """  
    Función que calcula el máximo producto posible de las sublistas de un arreglo.

    inputs:
    --------    
        nums - list: Array inicial del que se desea extraer el subproducto más grande

    outputs:
    --------
        mult_max - int: Suproducto máximo

    ejemplo:
    --------
        max_producto([2, 3, -2, 4]) ->  6, resultado de [2, 3]
    """
    mult_max = min(nums)
    for i in range(len(nums)):
        mult = nums[i]
        if mult > mult_max:
            mult_max = mult
        for j in nums[i+1:]:
            mult *= j
            if mult > mult_max:
                mult_max = mult
    return mult_max