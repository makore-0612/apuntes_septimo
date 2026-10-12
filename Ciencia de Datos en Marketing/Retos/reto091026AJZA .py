def mejor_combinacion(creativos, presupuesto):
    dp = [0] * (presupuesto + 1)    
    for costo, roi in creativos:
        for w in range(presupuesto, costo - 1, -1):
            print(dp)
            dp[w] = max(dp[w], dp[w - costo] + roi)
            
    return dp[presupuesto]