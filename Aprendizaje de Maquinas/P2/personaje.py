class Personaje:
    """ 
    Clase para personajes de un juego tipo RPG. Los personajes pueden mostrar su estado actual, curarse, atacar y subir de nivel.

    Creado por Ángel Javier Zamora Antiga conforme a las notas del curso de Aprendizaje de Máquinas de Grissel Rodriguez Roldan.
    """
    def __init__(self, nombre: str, vida_maxima: int, ataque: int):
        self.nombre = nombre
        self.vida_maxima = vida_maxima
        self.ataque = ataque
        self.nivel = 1
        self.vida_actual = vida_maxima
        self.esta_vivo = True

    def mostrar_estado(self) -> None:
        """ 
        Método que permite mostrar el estado actual del personaje.
        """
        print(f'[{self.nombre.upper()}] Lv. {self.nivel} | HP: {self.vida_actual}/{self.vida_maxima} | ATK: {self.ataque} | Estado: {'Vivo' if self.esta_vivo else 'Derrotado'}')
        pass

    def atacar(self, oponente: 'Personaje') -> None:
        """ 
        Método que permite atacar a otro personaje, siempre y cuando el atacante y el atacado estén vivos.
        """
        if not self.esta_vivo:
            print(f'[AVISO] {self.nombre} está derrotado y no puede atacar.') # Alguien muerto no ataca
            return
        elif not oponente.esta_vivo:
            print(f'[AVISO] {oponente.nombre} está derrotado y no puede ser atacado.') # Caso borde no contemplado en la práctica, de nada sirve atacar a alguien ya muerto
            return
        else:
            if oponente.vida_actual > self.ataque: # Si el ataque no alcanza a derrotar al enemigo
                oponente.vida_actual -= self.ataque
                print(f'[ATAQUE] {self.nombre} ataca a {oponente.nombre}, causando {self.ataque} de daño.')
                return
            else:
                oponente.vida_actual = 0 # Caso borde, así el derrotado no tiene vida negativa
                oponente.esta_vivo = False # Ya pasó a mejor vida
                print(f'[ATAQUE] {self.nombre} ataca a {oponente.nombre}, causando {self.ataque} de daño.')
                print(f'[DERROTA] {oponente.nombre} ha sido derrotado.')
                return

    def curar(self, cantidad: int) -> None:
        """ 
        Método que permite a un personaje curarse, siempre y cuando tenga HP restante.
        """
        if self.esta_vivo:
            if cantidad + self.vida_actual <= self.vida_maxima: # Caso borde, para evitar que la vida actual sobrepase a la máxima
                self.vida_actual += cantidad
            else:
                self.vida_actual = self.vida_maxima
            print(f'[CURACION] {self.nombre} se cura {cantidad} HP. Vida actual: {self.vida_actual}/{self.vida_maxima}')
            return
        else:
            print(f'[AVISO] {self.nombre} no puede curarse porque está derrotado.')
            return

    def subir_nivel(self) -> None:
        """ 
        Método que permite a un personaje subir de nivel, aumentando sus estadísticas en el proceso
        """
        if self.esta_vivo:
            self.nivel += 1
            self.vida_maxima += 20
            self.ataque += 5
            self.vida_actual = self.vida_maxima
            print(f'[NIVEL] ¡{self.nombre} ha subido al nivel {self.nivel}! (HP Máx: {self.vida_maxima - 20} -> {self.vida_maxima}, ATK: {self.ataque - 5} -> {self.ataque})')
            return
        else:
            print(f'[AVISO] {self.nombre} no puede subir de nivel porque está derrotado.')
            return

if __name__ == "__main__":
    print('=== Inicio de la simulación ===')
    sylas = Personaje('Sylas', 100, 30)
    jarvan = Personaje('Jarvan IV', 70, 15)

    sylas.mostrar_estado()
    jarvan.mostrar_estado()
    print('-'*15)

    sylas.atacar(jarvan)
    jarvan.atacar(sylas)
    sylas.mostrar_estado()
    jarvan.mostrar_estado()
    print('-'*15)

    sylas.curar(10)
    sylas.curar(50)
    print('-'*15)

    sylas.atacar(jarvan)
    sylas.atacar(jarvan)
    jarvan.atacar(sylas)
    jarvan.curar(20)
    jarvan.mostrar_estado()
    print('-'*15)

    sylas.subir_nivel()
    sylas.mostrar_estado()
    print('=== Fin de la Simulación ===')