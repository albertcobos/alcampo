class Calculadora:
    def __init__(self):
        self.operadores_validos = ['+', '-', '*', '/']
    
    def calcular(self, num1, num2, operador):
        """Realiza el cálculo matemático entre dos números"""
        # Validar operador
        if operador not in self.operadores_validos:
            raise ValueError(f"Operador '{operador}' no válido. Use: +, -, *, /")
        
        # Realizar la operación
        if operador == '+':
            return num1 + num2
        elif operador == '-':
            return num1 - num2
        elif operador == '*':
            return num1 * num2
        elif operador == '/':
            if num2 == 0:
                raise ZeroDivisionError("No se puede dividir por cero")
            return num1 / num2

    def obtener_numero(self, mensaje):
        """Solicita un número al usuario con validación"""
        while True:
            try:
                entrada = input(mensaje)
                numero = float(entrada)
                return numero
            except ValueError:
                print("Error: Por favor ingrese un número válido.")

    def obtener_operador(self):
        """Solicita un operador válido al usuario"""
        while True:
            operador = input("Ingrese el operador (+, -, *, /): ").strip()
            if operador in self.operadores_validos:
                return operador
            else:
                print("Error: Operador no válido. Use: +, -, *, /")

    def confirmar_continuacion(self):
        """Pregunta al usuario si desea continuar"""
        while True:
            respuesta = input("\n¿Desea realizar otra operación? (s/n): ").strip().lower()
            if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
                return True
            elif respuesta in ['n', 'no']:
                return False
            else:
                print("Por favor responda 's' para sí o 'n' para no.")

    def ejecutar(self):
        """Método principal que ejecuta la calculadora"""
        print("=== CALCULADORA BÁSICA ARITMÉTICA ===")
        print("Operaciones disponibles: suma (+), resta (-), multiplicación (*), división (/)")
        
        while True:
            try:
                print("\n--- Nueva Operación ---")
                
                # Obtener datos del usuario
                num1 = self.obtener_numero("Ingrese el primer número: ")
                num2 = self.obtener_numero("Ingrese el segundo número: ")
                operador = self.obtener_operador()
                
                # Realizar el cálculo
                resultado = self.calcular(num1, num2, operador)
                
                # Mostrar el resultado
                print(f"\nResultado: {num1} {operador} {num2} = {resultado}")
                
                # Preguntar si desea continuar
                if not self.confirmar_continuacion():
                    break
                    
            except ValueError as e:
                print(f"Error de validación: {e}")
            except ZeroDivisionError as e:
                print(f"Error matemático: {e}")
            except KeyboardInterrupt:
                print("\n\nPrograma interrumpido por el usuario.")
                break
            except Exception as e:
                print(f"Error inesperado: {e}")
        
        print("\n¡Gracias por usar la calculadora!")



calculadora = Calculadora()
calculadora.ejecutar()