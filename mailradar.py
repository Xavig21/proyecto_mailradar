# MailRadar - Gratzer
# Ordena correos de clientes en bandejas usando la API de Gemini,
# con un menú interactivo en consola mediante flechas y colores.
# Librerías: google-genai, questionary, colorama (ver requirements.txt).
# Ejecución: python -m pip install -r requirements.txt  y luego  python mailradar.py

# Importación de librerías necesarias
from google import genai
import time
import questionary
from colorama import init, Fore

# Inicializar los colores para la terminal en Windows
init(autoreset=True)

# Configuración de la API Key y creación del cliente oficial de Gemini
# IMPORTANTE: reemplaza el texto de abajo por tu propia API key de Gemini
# (se obtiene gratis en https://aistudio.google.com/apikey). No la subas a GitHub.
API_KEY = "AQUI_VA_TU_API_KEY"
cliente = genai.Client(api_key=API_KEY)

# Aviso si todavia no se ha puesto una clave real
if API_KEY == "AQUI_VA_TU_API_KEY":
    print(Fore.RED + "AVISO: falta poner tu API key en la variable API_KEY (ver activar_programa.txt).")
    print(Fore.RED + "Podras usar el menu, pero 'Clasificar correos' no funcionara hasta que la pongas.\n")

# Lista inicial de correos pendientes por clasificar
correos = [
    "La página de pagos me da error y no puedo cobrarle a ningún cliente.",
    "Quisiera una cotización para 10 equipos con el plan empresarial.",
    "En mi última factura aparece un monto mayor al que contraté.",
    "Olvidé mi contraseña y el correo de recuperación no me llega.",
]

# Listas (bandejas) vacías para almacenar los correos clasificados
ventas = []
soporte = []
facturacion = []
revisar = []

# Variable de control para el bucle del menú principal
opcion = ""

# Bucle while para mantener el programa abierto hasta que el usuario decida salir
while opcion != "Salir":
    
    # Menú interactivo con flechas usando la librería 'questionary'
    opcion = questionary.select(
        "===== MAILRADAR (Usa las flechas y presiona Enter) =====",
        choices=[
            "Agregar correo",
            "Clasificar correos",
            "Ver bandejas",
            "Salir"
        ],
        style=questionary.Style([
            ('pointer', 'fg:cyan bold'),       # Color de la flecha que señala
            ('highlighted', 'fg:yellow bold'), # Color de la opción seleccionada
            ('answer', 'fg:green bold'),
        ])
    ).ask()

    # Condición de seguridad si se cierra la terminal o se elige Salir
    if opcion is None or opcion == "Salir":
        print(Fore.RED + "\n¡Chau!")
        break

    # Opción 1: Agregar un nuevo correo manualmente a la lista
    if opcion == "Agregar correo":
        print(Fore.GREEN + "\n--- Agregar correo ---")
        nuevo = input("Escribe el correo: ")
        correos.append(nuevo)
        print(Fore.GREEN + "Correo agregado con éxito.")

    # Opción 2: Procesar y clasificar los correos usando la Inteligencia Artificial (Gemini)
    elif opcion == "Clasificar correos":
        print(Fore.YELLOW + "\n--- Clasificando con Gemini ---")
        
        # Bucle for para recorrer cada correo pendiente en la lista
        for correo in correos:
            # Construcción del prompt que se le enviará a la IA con las instrucciones
            texto = "Lee este correo de un cliente y dime a que area va (VENTAS, SOPORTE o FACTURACION) y su urgencia (ALTA, MEDIA o BAJA). Responde asi: AREA - URGENCIA. Correo: " + correo

            # Variable temporal de control en caso de fallo
            r = "ERROR"
            
            # Bucle de reintentos (máximo 3 veces) por si la API o la red fallan
            for i in range(3):
                try:
                    # Llamada a la API de Gemini usando el modelo ligero y rápido
                    r = cliente.models.generate_content(model="gemini-3.5-flash-lite", contents=texto).text.upper().strip()
                    break # Si la llamada es exitosa, rompemos el bucle de reintentos
                except Exception:
                    # Manejo de excepciones: si falla, avisa, espera 5 segundos y vuelve a intentar
                    print(Fore.RED + "gemini ocupado, reintentando...")
                    time.sleep(5)

            # Muestra en consola el resultado obtenido para cada correo
            print(correo, "->", r)

            # Estructuras condicionales (if/elif/else) para enrutar el correo a su bandeja correspondiente
            if "VENTAS" in r:
                ventas.append(correo + " [" + r + "]")
            elif "SOPORTE" in r:
                soporte.append(correo + " [" + r + "]")
            elif "FACTURA" in r:
                facturacion.append(correo + " [" + r + "]")
            else:
                # Si la IA no clasifica en ninguna de las 3 áreas, se manda a revisión manual
                revisar.append(correo)

        # Una vez clasificados todos, se vacía la bandeja de pendientes
        correos = []
        print(Fore.GREEN + "listo, ya se clasificaron")

    # Opción 3: Mostrar el contenido de todas las bandejas organizadas
    elif opcion == "Ver bandejas":
        print(Fore.CYAN + "\n--- VENTAS ---")
        for c in ventas:
            print(" -", c)
            
        print(Fore.CYAN + "\n--- SOPORTE TECNICO ---")
        for c in soporte:
            print(" -", c)
            
        print(Fore.CYAN + "\n--- FACTURACION ---")
        for c in facturacion:
            print(" -", c)
            
        print(Fore.CYAN + "\n--- REVISAR A MANO ---")
        for c in revisar:
            print(" -", c)