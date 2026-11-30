import math
import re
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from mysql.connector import Error
import db

app = Flask(__name__)
app.secret_key = "clave_secreta_practica_crud_inf133"

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


@app.errorhandler(404)
def pagina_no_encontrada(error):
    return render_template("404.html"), 404


@app.route("/")
def index():
    return redirect(url_for("listar_carreras"))



# RUTAS DE CARRERAS


@app.route("/carreras", methods=["GET"])
def listar_carreras():
    try:
        carreras = db.obtener_carreras_con_conteo()
    except Error as e:
        flash(f"Error al cargar las carreras: {e}", "danger")
        carreras = []
    return render_template("carreras/lista.html", carreras=carreras)


@app.route("/carreras/nueva", methods=["GET", "POST"])
def crear_carrera():
    carrera = {"nombre": "", "descripcion": ""}

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        carrera = {"nombre": nombre, "descripcion": descripcion}

        errores = []
        if not nombre:
            errores.append("El nombre de la carrera es obligatorio.")
        elif len(nombre) > 100:
            errores.append("El nombre de la carrera no debe superar los 100 caracteres.")

        if len(descripcion) > 255:
            errores.append("La descripción no debe superar los 255 caracteres.")

        if not errores:
            try:
                if db.existe_nombre_carrera(nombre):
                    errores.append(f"Ya existe una carrera registrada con el nombre '{nombre}'.")
            except Error as e:
                errores.append(f"Error al verificar duplicados: {e}")

        if errores:
            for err in errores:
                flash(err, "danger")
            return render_template("carreras/form.html", carrera=carrera, accion="Nueva")

        try:
            db.insertar_carrera(nombre, descripcion)
            flash("Carrera creada correctamente.", "success")
            return redirect(url_for("listar_carreras"))
        except Error as e:
            flash(f"No se pudo guardar la carrera: {e}", "danger")

    return render_template("carreras/form.html", carrera=carrera, accion="Nueva")


@app.route("/carreras/<int:id>/editar", methods=["GET", "POST"])
def editar_carrera(id):
    try:
        carrera_actual = db.obtener_carrera_por_id(id)
    except Error as e:
        flash(f"Error de base de datos: {e}", "danger")
        return redirect(url_for("listar_carreras"))

    if not carrera_actual:
        abort(404)

    carrera = {
        "id": carrera_actual["id"],
        "nombre": carrera_actual["nombre"],
        "descripcion": carrera_actual["descripcion"] or ""
    }

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        carrera["nombre"] = nombre
        carrera["descripcion"] = descripcion

        errores = []
        if not nombre:
            errores.append("El nombre de la carrera es obligatorio.")
        elif len(nombre) > 100:
            errores.append("El nombre de la carrera no debe superar los 100 caracteres.")

        if len(descripcion) > 255:
            errores.append("La descripción no debe superar los 255 caracteres.")

        if not errores:
            try:
                if db.existe_nombre_carrera(nombre, excluir_id=id):
                    errores.append(f"Ya existe otra carrera con el nombre '{nombre}'.")
            except Error as e:
                errores.append(f"Error al verificar duplicados: {e}")

        if errores:
            for err in errores:
                flash(err, "danger")
            return render_template("carreras/form.html", carrera=carrera, accion="Editar")

        try:
            db.actualizar_carrera(id, nombre, descripcion)
            flash("Carrera actualizada correctamente.", "success")
            return redirect(url_for("listar_carreras"))
        except Error as e:
            flash(f"No se pudo actualizar la carrera: {e}", "danger")

    return render_template("carreras/form.html", carrera=carrera, accion="Editar")


@app.route("/carreras/<int:id>/eliminar", methods=["POST"])
def eliminar_carrera(id):
    try:
        carrera = db.obtener_carrera_por_id(id)
        if not carrera:
            abort(404)

        total_estudiantes = db.contar_estudiantes_por_carrera(id)
        if total_estudiantes > 0:
            flash(
                f"Advertencia: No se puede eliminar la carrera '{carrera['nombre']}' porque tiene {total_estudiantes} estudiante(s) asignado(s).",
                "warning"
            )
            return redirect(url_for("listar_carreras"))

        db.eliminar_carrera_db(id)
        flash("Carrera eliminada correctamente.", "success")
    except Error as e:
        flash(f"Error al intentar eliminar la carrera: {e}", "danger")

    return redirect(url_for("listar_carreras"))


@app.route("/carreras/<int:id>", methods=["GET"])
def detalle_carrera(id):
    try:
        carrera = db.obtener_carrera_por_id(id)
        if not carrera:
            abort(404)
        estudiantes = db.obtener_estudiantes_de_carrera(id)
    except Error as e:
        flash(f"Error al obtener el detalle de la carrera: {e}", "danger")
        return redirect(url_for("listar_carreras"))

    return render_template("carreras/detalle.html", carrera=carrera, estudiantes=estudiantes)


# RUTAS DE ESTUDIANTES


@app.route("/estudiantes", methods=["GET"])
def listar_estudiantes():
    busqueda = request.args.get("q", "").strip()
    carrera_id_str = request.args.get("carrera_id", "").strip()
    pagina_str = request.args.get("pagina", "1").strip()

    carrera_id = int(carrera_id_str) if carrera_id_str.isdigit() else None
    pagina = int(pagina_str) if pagina_str.isdigit() and int(pagina_str) > 0 else 1
    por_pagina = 5

    try:
        carreras = db.obtener_todas_carreras()
        estudiantes, total_registros = db.obtener_estudiantes_paginados(
            busqueda=busqueda,
            carrera_id=carrera_id,
            pagina=pagina,
            por_pagina=por_pagina
        )
        total_paginas = max(1, math.ceil(total_registros / por_pagina))
        if pagina > total_paginas:
            pagina = total_paginas
            estudiantes, total_registros = db.obtener_estudiantes_paginados(
                busqueda=busqueda,
                carrera_id=carrera_id,
                pagina=pagina,
                por_pagina=por_pagina
            )
    except Error as e:
        flash(f"Error al listar estudiantes: {e}", "danger")
        carreras = []
        estudiantes = []
        total_registros = 0
        total_paginas = 1

    return render_template(
        "estudiantes/lista.html",
        estudiantes=estudiantes,
        carreras=carreras,
        busqueda=busqueda,
        carrera_id=carrera_id,
        pagina=pagina,
        total_paginas=total_paginas,
        total_registros=total_registros
    )


@app.route("/estudiantes/nuevo", methods=["GET", "POST"])
def crear_estudiante():
    try:
        carreras = db.obtener_todas_carreras()
    except Error as e:
        flash(f"Error al cargar las carreras disponibles: {e}", "danger")
        carreras = []

    estudiante = {"nombre": "", "apellido": "", "correo": "", "carrera_id": ""}

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        correo = request.form.get("correo", "").strip()
        carrera_id_str = request.form.get("carrera_id", "").strip()

        estudiante = {
            "nombre": nombre,
            "apellido": apellido,
            "correo": correo,
            "carrera_id": int(carrera_id_str) if carrera_id_str.isdigit() else ""
        }

        errores = []
        if not nombre:
            errores.append("El nombre del estudiante es obligatorio.")
        elif len(nombre) > 80:
            errores.append("El nombre no debe superar los 80 caracteres.")

        if not apellido:
            errores.append("El apellido del estudiante es obligatorio.")
        elif len(apellido) > 80:
            errores.append("El apellido no debe superar los 80 caracteres.")

        if not correo:
            errores.append("El correo electrónico es obligatorio.")
        elif len(correo) > 120:
            errores.append("El correo no debe superar los 120 caracteres.")
        elif not EMAIL_REGEX.match(correo):
            errores.append("El formato del correo electrónico no es válido.")

        carrera_valida = None
        if not carrera_id_str.isdigit():
            errores.append("Debe seleccionar una carrera válida.")
        else:
            try:
                carrera_valida = db.obtener_carrera_por_id(int(carrera_id_str))
                if not carrera_valida:
                    errores.append("La carrera seleccionada no existe.")
            except Error as e:
                errores.append(f"Error al validar la carrera: {e}")

        if not errores:
            try:
                if db.existe_correo_estudiante(correo):
                    errores.append(f"El correo '{correo}' ya está registrado por otro estudiante.")
            except Error as e:
                errores.append(f"Error al verificar correo duplicado: {e}")

        if errores:
            for err in errores:
                flash(err, "danger")
            return render_template(
                "estudiantes/form.html",
                estudiante=estudiante,
                carreras=carreras,
                accion="Nuevo"
            )

        try:
            db.insertar_estudiante(nombre, apellido, correo, int(carrera_id_str))
            flash("Estudiante registrado correctamente.", "success")
            return redirect(url_for("listar_estudiantes"))
        except Error as e:
            flash(f"No se pudo registrar al estudiante: {e}", "danger")

    return render_template(
        "estudiantes/form.html",
        estudiante=estudiante,
        carreras=carreras,
        accion="Nuevo"
    )


@app.route("/estudiantes/<int:id>/editar", methods=["GET", "POST"])
def editar_estudiante(id):
    try:
        estudiante_actual = db.obtener_estudiante_por_id(id)
        carreras = db.obtener_todas_carreras()
    except Error as e:
        flash(f"Error de base de datos: {e}", "danger")
        return redirect(url_for("listar_estudiantes"))

    if not estudiante_actual:
        abort(404)

    estudiante = dict(estudiante_actual)

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        correo = request.form.get("correo", "").strip()
        carrera_id_str = request.form.get("carrera_id", "").strip()

        estudiante["nombre"] = nombre
        estudiante["apellido"] = apellido
        estudiante["correo"] = correo
        estudiante["carrera_id"] = int(carrera_id_str) if carrera_id_str.isdigit() else ""

        errores = []
        if not nombre:
            errores.append("El nombre del estudiante es obligatorio.")
        elif len(nombre) > 80:
            errores.append("El nombre no debe superar los 80 caracteres.")

        if not apellido:
            errores.append("El apellido del estudiante es obligatorio.")
        elif len(apellido) > 80:
            errores.append("El apellido no debe superar los 80 caracteres.")

        if not correo:
            errores.append("El correo electrónico es obligatorio.")
        elif len(correo) > 120:
            errores.append("El correo no debe superar los 120 caracteres.")
        elif not EMAIL_REGEX.match(correo):
            errores.append("El formato del correo electrónico no es válido.")

        if not carrera_id_str.isdigit():
            errores.append("Debe seleccionar una carrera válida.")
        else:
            try:
                carrera_valida = db.obtener_carrera_por_id(int(carrera_id_str))
                if not carrera_valida:
                    errores.append("La carrera seleccionada no existe.")
            except Error as e:
                errores.append(f"Error al validar la carrera: {e}")

        if not errores:
            try:
                if db.existe_correo_estudiante(correo, excluir_id=id):
                    errores.append(f"El correo '{correo}' ya pertenece a otro estudiante.")
            except Error as e:
                errores.append(f"Error al verificar correo duplicado: {e}")

        if errores:
            for err in errores:
                flash(err, "danger")
            return render_template(
                "estudiantes/form.html",
                estudiante=estudiante,
                carreras=carreras,
                accion="Editar"
            )

        try:
            db.actualizar_estudiante(id, nombre, apellido, correo, int(carrera_id_str))
            flash("Estudiante actualizado correctamente.", "success")
            return redirect(url_for("listar_estudiantes"))
        except Error as e:
            flash(f"No se pudo actualizar al estudiante: {e}", "danger")

    return render_template(
        "estudiantes/form.html",
        estudiante=estudiante,
        carreras=carreras,
        accion="Editar"
    )


@app.route("/estudiantes/<int:id>/eliminar", methods=["POST"])
def eliminar_estudiante(id):
    try:
        estudiante = db.obtener_estudiante_por_id(id)
        if not estudiante:
            abort(404)

        db.eliminar_estudiante_db(id)
        flash("Estudiante eliminado correctamente.", "success")
    except Error as e:
        flash(f"Error al intentar eliminar al estudiante: {e}", "danger")

    return redirect(url_for("listar_estudiantes"))


if __name__ == "__main__":
    app.run(debug=True)