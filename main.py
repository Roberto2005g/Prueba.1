import database
import operaciones

def menu():
    client, db = database.conectar_bd()

    while True:
        print("\n" + "=" * 60)
        print("BASES DE DATOS NO ESTRUCTURADAS".center(60))
        print("=" * 60)
        print("[1] Listado general de eventos")
        print("[2] Buscar invitados por estado exacto")
        print("[3] Buscar invitados por nombre o dominio correo")
        print("[4] Buscar eventos por categoría")
        print("[5] Validar acceso a evento")
        print("[6] Top 3 eventos con más invitados confirmados")
        print("[7] Consultar correos de invitados confirmados por evento")
        print("[8] Consultar categoría por nombre de evento")
        print("[9] Salir")
        print("=" * 60)

        opcion = input("Selecciona una opción (1-9): ").strip()

        if opcion == '1':
            operaciones.listar_eventos(db)
        elif opcion == '2':
            operaciones.criterio_filtros_exactos(db)
        elif opcion == '3':
            operaciones.criterio_expresiones_regulares(db)
        elif opcion == '4':
            operaciones.criterio_busqueda_arreglos(db)
        elif opcion == '5':
            operaciones.criterio_logica_compleja(db)
        elif opcion == '6':
            operaciones.top_eventos_confirmados(db)
        elif opcion == '7':
            operaciones.correos_confirmados_por_evento(db)
        elif opcion == '8':
            operaciones.categoria_por_evento(db)
        elif opcion == '9':
            print("\nCerrando la conexión a la base de datos...")
            database.cerrar_bd(client)
            break
        else:
            print("\n[!] Opción no válida. Por favor, ingresa un número del 1 al 9.")

if __name__ == "__main__":
    menu()