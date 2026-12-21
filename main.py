from datetime import date


def main():
    nombre = "José"
    hoy = date.today().strftime("%d/%m/%Y")
    print(f"Buenas, {nombre}. Hoy es {hoy}.")


if __name__ == "__main__":
    main()
