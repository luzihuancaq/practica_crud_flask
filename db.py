import mysql.connector
from mysql.connector import Error

DB_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'academico',
    "charset": "utf8mb4"
}

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="academico",
        charset="utf8mb4"
    )

# def _ejecutar(query, params=None, fetch_one=False, fetch_all=False):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())

        if fetch_one:
            return cursor.fetchone()
        if fetch_all:
            return cursor.fetchall()

        conn.commit()
        return cursor.lastrowid

    except Error as e:
        if conn:
            conn.rollback()
        raise e

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

## PARA CARRERAS
def obtener_carreras_con_conteo():
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = """
            SELECT c.id, c.nombre, c.descripcion, COUNT(e.id) AS total_estudiantes
            FROM carreras c
            LEFT JOIN estudiantes e ON c.id = e.carrera_id
            GROUP BY c.id, c.nombre, c.descripcion
            ORDER BY c.nombre ASC
        """
        cursor.execute(sql)
        return cursor.fetchall()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def obtener_carreras():
    """Lista todas las carreras con el conteo de estudiantes inscritos en cada una."""
    sql = """
        SELECT c.id, c.nombre, c.descripcion, COUNT(e.id) AS total_estudiantes
        FROM carreras c
        LEFT JOIN estudiantes e ON c.id = e.carrera_id
        GROUP BY c.id, c.nombre, c.descripcion
        ORDER BY c.nombre ASC
    """
    return _ejecutar(sql, fetch_all=True)
def obtener_todas_carreras():
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = "SELECT id, nombre, descripcion FROM carreras ORDER BY nombre ASC"
        cursor.execute(sql)
        return cursor.fetchall()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def obtener_carrera_por_id(carrera_id):
    """Obtiene una carrera específica por su ID (devuelve None si no existe)."""
    sql = "SELECT id, nombre, descripcion FROM carreras WHERE id = %s"
    return _ejecutar(sql, (carrera_id,), fetch_one=True)
def obtener_carrera_por_id(carrera_id):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = "SELECT id, nombre, descripcion FROM carreras WHERE id = %s"
        cursor.execute(sql, (carrera_id,))
        return cursor.fetchone()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def existe_nombre_carrera(nombre, excluir_id=None):
    """
    Verifica si ya existe una carrera con el mismo nombre.
    Si se pasa excluir_id, ignora ese registro (útil al editar).
    """
    if excluir_id is not None:
        sql = "SELECT id FROM carreras WHERE LOWER(nombre) = LOWER(%s) AND id != %s"
        fila = _ejecutar(sql, (nombre, excluir_id), fetch_one=True)
    else:
        sql = "SELECT id FROM carreras WHERE LOWER(nombre) = LOWER(%s)"
        fila = _ejecutar(sql, (nombre,), fetch_one=True)
    return fila is not None
def existe_nombre_carrera(nombre, excluir_id=None):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        if excluir_id is not None:
            sql = "SELECT id FROM carreras WHERE LOWER(nombre) = LOWER(%s) AND id != %s"
            cursor.execute(sql, (nombre, excluir_id))
        else:
            sql = "SELECT id FROM carreras WHERE LOWER(nombre) = LOWER(%s)"
            cursor.execute(sql, (nombre,))
        return cursor.fetchone() is not None
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def crear_carrera_db(nombre, descripcion):
    """Inserta una nueva carrera y devuelve su ID generado."""
    sql = "INSERT INTO carreras (nombre, descripcion) VALUES (%s, %s)"
    return _ejecutar(sql, (nombre, descripcion))
def insertar_carrera(nombre, descripcion):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO carreras (nombre, descripcion) VALUES (%s, %s)"
        cursor.execute(sql, (nombre, descripcion if descripcion else None))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def actualizar_carrera_db(carrera_id, nombre, descripcion):
    """Actualiza los datos de una carrera existente."""
    sql = "UPDATE carreras SET nombre = %s, descripcion = %s WHERE id = %s"
    _ejecutar(sql, (nombre, descripcion, carrera_id))
def actualizar_carrera(carrera_id, nombre, descripcion):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "UPDATE carreras SET nombre = %s, descripcion = %s WHERE id = %s"
        cursor.execute(sql, (nombre, descripcion if descripcion else None, carrera_id))
        conn.commit()
        return cursor.rowcount
    except Error as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def contar_estudiantes_por_carrera(carrera_id):
    """Devuelve cuántos estudiantes pertenecen a una carrera específica."""
    sql = "SELECT COUNT(*) AS total FROM estudiantes WHERE carrera_id = %s"
    fila = _ejecutar(sql, (carrera_id,), fetch_one=True)
    return fila['total'] if fila else 0
def contar_estudiantes_por_carrera(carrera_id):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = "SELECT COUNT(*) AS total FROM estudiantes WHERE carrera_id = %s"
        cursor.execute(sql, (carrera_id,))
        res = cursor.fetchone()
        return res["total"] if res else 0
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def eliminar_carrera_db(carrera_id):
    """Elimina una carrera por su ID."""
    sql = "DELETE FROM carreras WHERE id = %s"
    _ejecutar(sql, (carrera_id,))
def eliminar_carrera_db(carrera_id):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM carreras WHERE id = %s"
        cursor.execute(sql, (carrera_id,))
        conn.commit()
        return cursor.rowcount
    except Error as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def obtener_estudiantes_de_carrera(carrera_id):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = """
            SELECT id, nombre, apellido, correo
            FROM estudiantes
            WHERE carrera_id = %s
            ORDER BY apellido ASC, nombre ASC
        """
        cursor.execute(sql, (carrera_id,))
        return cursor.fetchall()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


## PARA ESTUDIANTES

# def obtener_estudiantes_paginados(busqueda="", carrera_id=None, pagina=1, por_pagina=5):
    """
    Lista estudiantes con el nombre de su carrera, aplicando de forma combinada:
    - Búsqueda por apellido o correo
    - Filtro por carrera_id
    - Paginación (LIMIT y OFFSET)
    Devuelve una tupla: (lista_estudiantes, total_registros)
    """
    condiciones = []
    parametros = []

    if busqueda:
        condiciones.append("(e.apellido LIKE %s OR e.correo LIKE %s)")
        patron = f"%{busqueda}%"
        parametros.extend([patron, patron])

    if carrera_id:
        condiciones.append("e.carrera_id = %s")
        parametros.append(carrera_id)

    where_sql = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""

    # 1. Obtener el total de registros que coinciden con los filtros (para calcular páginas)
    sql_count = f"""
        SELECT COUNT(*) AS total
        FROM estudiantes e
        {where_sql}
    """
    fila_total = _ejecutar(sql_count, tuple(parametros), fetch_one=True)
    total_registros = fila_total['total'] if fila_total else 0

    # 2. Obtener los registros de la página actual
    offset = (pagina - 1) * por_pagina
    sql_datos = f"""
        SELECT e.id, e.nombre, e.apellido, e.correo, e.carrera_id, c.nombre AS carrera_nombre
        FROM estudiantes e
        INNER JOIN carreras c ON e.carrera_id = c.id
        {where_sql}
        ORDER BY e.apellido ASC, e.nombre ASC
        LIMIT %s OFFSET %s
    """
    parametros_paginados = parametros + [por_pagina, offset]
    estudiantes = _ejecutar(sql_datos, tuple(parametros_paginados), fetch_all=True)

    return estudiantes, total_registros
def obtener_estudiantes_paginados(busqueda="", carrera_id=None, pagina=1, por_pagina=5):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        condiciones = []
        parametros = []

        if busqueda:
            condiciones.append("(e.apellido LIKE %s OR e.correo LIKE %s)")
            patron = f"%{busqueda}%"
            parametros.extend([patron, patron])

        if carrera_id:
            condiciones.append("e.carrera_id = %s")
            parametros.append(carrera_id)

        where_clause = ""
        if condiciones:
            where_clause = "WHERE " + " AND ".join(condiciones)

        # Total de registros para paginación
        sql_count = f"""
            SELECT COUNT(*) AS total
            FROM estudiantes e
            INNER JOIN carreras c ON e.carrera_id = c.id
            {where_clause}
        """
        cursor.execute(sql_count, tuple(parametros))
        total_registros = cursor.fetchone()["total"]

        # Consulta paginada
        offset = (pagina - 1) * por_pagina
        sql_data = f"""
            SELECT e.id, e.nombre, e.apellido, e.correo, e.carrera_id, c.nombre AS carrera_nombre
            FROM estudiantes e
            INNER JOIN carreras c ON e.carrera_id = c.id
            {where_clause}
            ORDER BY e.id DESC
            LIMIT %s OFFSET %s
        """
        parametros_data = list(parametros) + [por_pagina, offset]
        cursor.execute(sql_data, tuple(parametros_data))
        estudiantes = cursor.fetchall()

        return estudiantes, total_registros
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def obtener_estudiantes_de_carrera(carrera_id):
    """Obtiene todos los estudiantes inscritos en una carrera (para la vista detalle)."""
    sql = """
        SELECT id, nombre, apellido, correo
        FROM estudiantes
        WHERE carrera_id = %s
        ORDER BY apellido ASC, nombre ASC
    """
    return _ejecutar(sql, (carrera_id,), fetch_all=True)
def obtener_estudiante_por_id(estudiante_id):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = """
            SELECT id, nombre, apellido, correo, carrera_id
            FROM estudiantes
            WHERE id = %s
        """
        cursor.execute(sql, (estudiante_id,))
        return cursor.fetchone()
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def obtener_estudiante_por_id(estudiante_id):
    """Obtiene un estudiante específico por su ID (devuelve None si no existe)."""
    sql = """
        SELECT id, nombre, apellido, correo, carrera_id
        FROM estudiantes
        WHERE id = %s
    """
    return _ejecutar(sql, (estudiante_id,), fetch_one=True)


# def existe_correo_estudiante(correo, excluir_id=None):
    """
    Verifica si ya existe un estudiante con el mismo correo.
    Si se pasa excluir_id, ignora ese registro (útil al editar).
    """
    if excluir_id is not None:
        sql = "SELECT id FROM estudiantes WHERE LOWER(correo) = LOWER(%s) AND id != %s"
        fila = _ejecutar(sql, (correo, excluir_id), fetch_one=True)
    else:
        sql = "SELECT id FROM estudiantes WHERE LOWER(correo) = LOWER(%s)"
        fila = _ejecutar(sql, (correo,), fetch_one=True)
    return fila is not None
def existe_correo_estudiante(correo, excluir_id=None):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        if excluir_id is not None:
            sql = "SELECT id FROM estudiantes WHERE LOWER(correo) = LOWER(%s) AND id != %s"
            cursor.execute(sql, (correo, excluir_id))
        else:
            sql = "SELECT id FROM estudiantes WHERE LOWER(correo) = LOWER(%s)"
            cursor.execute(sql, (correo,))
        return cursor.fetchone() is not None
    except Error as e:
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def crear_estudiante_db(nombre, apellido, correo, carrera_id):
    """Inserta un nuevo estudiante y devuelve su ID generado."""
    sql = """
        INSERT INTO estudiantes (nombre, apellido, correo, carrera_id)
        VALUES (%s, %s, %s, %s)
    """
    return _ejecutar(sql, (nombre, apellido, correo, carrera_id))
def insertar_estudiante(nombre, apellido, correo, carrera_id):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """
            INSERT INTO estudiantes (nombre, apellido, correo, carrera_id)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (nombre, apellido, correo, carrera_id))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def actualizar_estudiante_db(estudiante_id, nombre, apellido, correo, carrera_id):
    """Actualiza los datos de un estudiante (incluyendo un posible cambio de carrera)."""
    sql = """
        UPDATE estudiantes
        SET nombre = %s, apellido = %s, correo = %s, carrera_id = %s
        WHERE id = %s
    """
    _ejecutar(sql, (nombre, apellido, correo, carrera_id, estudiante_id))
def actualizar_estudiante(estudiante_id, nombre, apellido, correo, carrera_id):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """
            UPDATE estudiantes
            SET nombre = %s, apellido = %s, correo = %s, carrera_id = %s
            WHERE id = %s
        """
        cursor.execute(sql, (nombre, apellido, correo, carrera_id, estudiante_id))
        conn.commit()
        return cursor.rowcount
    except Error as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# def eliminar_estudiante_db(estudiante_id):
    """Elimina un estudiante por su ID."""
    sql = "DELETE FROM estudiantes WHERE id = %s"
    _ejecutar(sql, (estudiante_id,))

def eliminar_estudiante_db(estudiante_id):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM estudiantes WHERE id = %s"
        cursor.execute(sql, (estudiante_id,))
        conn.commit()
        return cursor.rowcount
    except Error as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()    