from datetime import date


def main():
    nombre = "José"
    hoy = date.today().strftime("%d/%m/%Y")
    print(f"Hola, {nombre}, desde la rama saludo. Hoy es {hoy}.")


if __name__ == "__main__":
    main()
