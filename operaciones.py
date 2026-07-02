import re

def pausa():
    input("\nPresiona ENTER para volver al menú principal...")


def listar_eventos(db):
    print("\n" + "=" * 60)
    print("LISTADO GENERAL DE EVENTOS")
    print("=" * 60)

    eventos = db["eventos"]
    resultados = eventos.find({}, {"_id": 0, "codigo": 1, "nombre": 1, "fecha": 1, "lugar": 1, "categoria": 1})

    cantidad = 0
    for evt in resultados:
        cantidad += 1
        print(f"\n - Código:    {evt.get('codigo')}")
        print(f"   Evento:    {evt.get('nombre')}")
        print(f"   Fecha:     {evt.get('fecha')}")
        print(f"   Lugar:     {evt.get('lugar')}")
        print(f"   Categoría: {evt.get('categoria')}")

    if cantidad == 0:
        print("No se encontraron eventos.")
    pausa()


# ---  Selección de filtros y condiciones ---

def criterio_filtros_exactos(db):
    print("\n--- Ingrese una opción ---")
    print("Ejemplo de estados válidos en tu BD: 'activo', 'bloqueado'")

    invitados = db["invitados"]
    estado_buscado = input("Ingresar el estado del invitado que deseas buscar: ").strip().lower()

    query = {"estado": estado_buscado}
    resultados = list(invitados.find(query))

    print(f"\n>> Se encontraron {len(resultados)} invitados con estado '{estado_buscado}'.")
    for inv in resultados:  
        print(f" - Nombre: {inv['nombre']} | RUT: {inv['rut']} | Empresa: {inv['empresa']}")

  
    pausa()


# ---  Uso de expresiones regulares (regex) ---

def criterio_expresiones_regulares(db):
    print("\n--- Uso de Expresiones Regulares ---")
    print("\n")
    print("1) Buscar por nombre parcial (ej. 'camila')")
    print("2) Buscar por dominio de correo (ej. 'empresa.cl', 'contratista.cl')")
    sub_opcion = input("Elige una opción (1-2): ").strip()

    invitados = db["invitados"]

    if sub_opcion == "1":
        nombre = input("Ingresa parte del nombre a buscar: ").strip()
        if not nombre:
            print("El término de búsqueda no puede estar vacío.")
            pausa()
            return

        # 're.escape' evita que caracteres especiales del texto ingresado (., *, etc.)
        # se interpreten como parte de la expresión regular (buena práctica de seguridad)
        query = {"nombre": {"$regex": re.escape(nombre), "$options": "i"}}
        resultados = list(invitados.find(query))
        print(f"\n>> Se encontraron {len(resultados)} invitados cuyo nombre contiene '{nombre}'.")
        for inv in resultados:
            print(f" - Nombre: {inv['nombre']} | Correo: {inv['correo']}")

    elif sub_opcion == "2":
        dominio = input("Ingresa el dominio a buscar: ").strip()
        if not dominio:
            print("El dominio no puede estar vacío.")
            pausa()
            return

        # El '$' asegura que el correo TERMINE con ese dominio exacto.
        # re.escape convierte el punto "." literal para que no signifique "cualquier carácter".
        query = {"correo": {"$regex": f"@{re.escape(dominio)}$", "$options": "i"}}
        resultados = list(invitados.find(query))
        print(f"\n>> Se encontraron {len(resultados)} invitados pertenecientes al dominio '@{dominio}'.")
        for inv in resultados:
            print(f" - Nombre: {inv['nombre']} | Correo: {inv['correo']}")

    else:
        print("\n[!] Opción no válida.")
        pausa()
        return

    
    pausa()


# ---  Búsqueda en subdocumentos con iteración simple (arreglos) ---

def criterio_busqueda_arreglos(db):
    print("\n--- Búsqueda en subdocumentos ---")
    print("Ejemplo de categorías: 'charla', 'workshop', 'meetup'")

    eventos = db["eventos"]
    categoria = input("Ingresa la categoría de evento que deseas buscar: ").strip().lower()

    query = {"categoria": categoria}
    resultados = list(eventos.find(query))

    print(f"\n>> Se encontraron {len(resultados)} eventos de la categoría '{categoria}'.")

    for evt in resultados:

        # Iteración simple (un for básico) sobre el arreglo/subdocumento "invitados"
        # de CADA evento encontrado, para contar cuántos están en cada estado.

        confirmados = 0
        pendientes = 0
        rechazados = 0
        for inv in evt.get("invitados", []):
            if inv["estado"] == "confirmado":
                confirmados += 1
            elif inv["estado"] == "pendiente":
                pendientes += 1
            elif inv["estado"] == "rechazado":
                rechazados += 1

        print(f"\n - Código: {evt['codigo']} | Evento: {evt['nombre']} | Lugar: {evt['lugar']}")
        print(f"   Invitados -> Confirmados: {confirmados} | Pendientes: {pendientes} | Rechazados: {rechazados}")

    pausa()


# --- Asociaciones lógicas en subdocumentos + requisitos de seguridad $lookup ---

def criterio_logica_compleja(db):
    print("\n--- Asociaciones lógicas y requisitos de seguridad ---")
    print("Validar si un invitado puede acceder a un evento, combinando ambas colecciones:")
    print(" 1) Debe estar 'confirmado' DENTRO del evento (asociación lógica en el subdocumento).")
    print("\n")
    print(" 2) Debe estar 'activo' en la colección 'invitados' (requisito de seguridad).")

    eventos = db["eventos"]
    rut_buscado = input("\nIngresa el RUT del invitado (ej. 11.118.512-6): ").strip()
    codigo_evento = input("Ingresa el código del evento (ej. EVT-2025-001): ").strip()

    if not rut_buscado or not codigo_evento:
        print("\n[!] Debes ingresar tanto el RUT como el código del evento.")
        pausa()
        return

    pipeline = [
        # 1. Filtramos primero por el evento (reduce la cantidad de documentos a procesar)
        {"$match": {"codigo": codigo_evento}},

        # 2. "Desarmamos" el arreglo de invitados para poder evaluar cada subdocumento
        {"$unwind": "$invitados"},

        # 3. Asociación lógica: mismo RUT Y estado "confirmado" DENTRO de este evento
        {"$match": {
            "invitados.rut": rut_buscado,
            "invitados.estado": "confirmado"
        }},

        # 4. $lookup: combinamos con la colección "invitados" para revisar su estado de seguridad
        {"$lookup": {
            "from": "invitados",
            "localField": "invitados.rut",
            "foreignField": "rut",
            "as": "datos_invitado"
        }},
        {"$unwind": "$datos_invitado"},

        # 5. Requisito de seguridad: en el sistema general, el invitado debe estar "activo"
        {"$match": {"datos_invitado.estado": "activo"}}
    ]

    resultado = list(eventos.aggregate(pipeline))

    if resultado:
        r = resultado[0]
        print(f"\n>> ACCESO PERMITIDO")
        print(f"   Invitado: {r['datos_invitado']['nombre']} (RUT: {rut_buscado})")
        print(f"   Empresa:  {r['datos_invitado']['empresa']}")
        print(f"   Evento:   {r['nombre']} | Lugar: {r['lugar']}")
    else:
        # El pipeline no devolvió nada. Hacemos 2 verificaciones extra
        # solo para poder entregar un mensaje más claro sobre el motivo.
        if not eventos.find_one({"codigo": codigo_evento}):
            print(f"\n>> ERROR: El código de evento '{codigo_evento}' no existe.")
        elif not db["invitados"].find_one({"rut": rut_buscado}):
            print(f"\n>> ERROR: El RUT '{rut_buscado}' no está registrado en la colección de invitados.")
        else:
            print(f"\n>> ACCESO DENEGADO")
            print("   El invitado no está 'confirmado' en este evento y/o no está 'activo' en el sistema.")

    pausa()


# --- Top 3 eventos con más invitados confirmados ---

def top_eventos_confirmados(db):
    print("\n--- Top 3 eventos con mayor número de invitados confirmados ---")

    eventos = db["eventos"]
    pipeline = [
        # 1. Desarmamos el arreglo de invitados de todos los eventos
        {"$unwind": "$invitados"},
        # 2. Nos quedamos solo con los subdocumentos "confirmado"
        {"$match": {"invitados.estado": "confirmado"}},
        # 3. Agrupamos por código de evento y contamos cuántos confirmados tiene cada uno
        {
            "$group": {
                "_id": "$codigo",
                "nombre_evento": {"$first": "$nombre"},
                "lugar": {"$first": "$lugar"},
                "total_confirmados": {"$sum": 1}
            }
        },
        # 4. Ordenamos de mayor a menor y nos quedamos con los 3 primeros
        {"$sort": {"total_confirmados": -1}},
        {"$limit": 3}
    ]

    try:
        resultados = list(eventos.aggregate(pipeline))
        if not resultados:
            print("No hay registros de invitados confirmados.")
        else:
            for puesto, res in enumerate(resultados, 1):
                print(f"\n Puesto #{puesto}")
                print(f"   Evento:      {res.get('nombre_evento')} (Código: {res.get('_id')})")
                print(f"   Lugar:       {res.get('lugar')}")
                print(f"   Confirmados: {res.get('total_confirmados')} personas")
    except Exception as e:
        print(f"Error al ejecutar la agregación: {e}")

    pausa()

    # --- 1. Consultar correos de invitados confirmados por evento ---

def correos_confirmados_por_evento(db):
    print("\n--- Correos de invitados confirmados por evento ---")
    nombre_evento = input("Ingresa el nombre del evento (o parte de él): ").strip()

    if not nombre_evento:
        print("\n[!] El nombre no puede estar vacío.")
        pausa()
        return

    eventos = db["eventos"]
    
    # Usamos un pipeline de agregación porque necesitamos hacer join ($lookup) 
    # con la colección de invitados para obtener los correos.
    pipeline = [
        # 1. Buscamos el evento usando regex para mayor flexibilidad
        {"$match": {"nombre": {"$regex": re.escape(nombre_evento), "$options": "i"}}},
        
        # 2. Desarmamos el arreglo de invitados del evento
        {"$unwind": "$invitados"},
        
        # 3. Filtramos solo los que están confirmados en este evento
        {"$match": {"invitados.estado": "confirmado"}},
        
        # 4. Hacemos lookup a la colección "invitados" para traer su correo
        {"$lookup": {
            "from": "invitados",
            "localField": "invitados.rut",
            "foreignField": "rut",
            "as": "datos_invitado"
        }},
        {"$unwind": "$datos_invitado"}
    ]

    resultados = list(eventos.aggregate(pipeline))

    if not resultados:
        print(f"\n>> No se encontraron eventos con el nombre '{nombre_evento}' o no hay invitados confirmados.")
    else:
        # Agrupamos la salida por evento por si el regex coincide con más de un evento
        eventos_encontrados = {}
        for res in resultados:
            evt_nombre = res["nombre"]
            correo = res["datos_invitado"].get("correo", "Sin correo registrado")
            nombre_inv = res["datos_invitado"].get("nombre", "Sin nombre")

            if evt_nombre not in eventos_encontrados:
                eventos_encontrados[evt_nombre] = []
            eventos_encontrados[evt_nombre].append(f"{nombre_inv} | {correo}")

        for evt, asistentes in eventos_encontrados.items():
            print(f"\nEvento encontrado: {evt}")
            print(f"Total confirmados: {len(asistentes)}")
            for asistente in asistentes:
                print(f" - {asistente}")

    pausa()


# --- 2. Consultar categoría por nombre de evento ---

def categoria_por_evento(db):
    print("\n--- Consultar categoría de un evento ---")
    nombre_evento = input("Ingresa el nombre del evento (o parte de él): ").strip()

    if not nombre_evento:
        print("\n[!] El nombre no puede estar vacío.")
        pausa()
        return

    eventos = db["eventos"]
    
    # Búsqueda simple usando regex (insensible a mayúsculas/minúsculas)
    query = {"nombre": {"$regex": re.escape(nombre_evento), "$options": "i"}}
    
    # Proyección: solo traemos el nombre y la categoría para optimizar
    resultados = list(eventos.find(query, {"_id": 0, "nombre": 1, "categoria": 1}))

    if not resultados:
        print(f"\n>> No se encontró ningún evento que coincida con '{nombre_evento}'.")
    else:
        print(f"\n>> Se encontraron {len(resultados)} evento(s):")
        for evt in resultados:
            print(f" - Evento: {evt.get('nombre')}")
            print(f"   Categoría: {evt.get('categoria', 'Sin categoría definida')}\n")

    pausa()
