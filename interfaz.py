import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from Clases.usuario import Usuario
from Clases.cliente import Cliente
from almacenamiento import guardar_datos
from inventario import Inventario
from salas import Salas
from asesorias import Asesorias
from Clases.excepciones import ErrorSistema
from Clases.logs import registrar_advertencia, registrar_error

COLOR = "#1f3a5f"


def iniciar_interfaz(clientes):
    usuario_sistema = Usuario()
    inventario = Inventario()
    salas = Salas()
    asesorias = Asesorias()

    ventana = tk.Tk()
    ventana.title("Software FJ - Sistema de Reservas")
    ventana.geometry("1050x680")
    ventana.configure(bg="#f0f0f0")

    def boton(contenedor, texto, funcion, ancho=23):
        tk.Button(
            contenedor,
            text=texto,
            width=ancho,
            command=funcion,
            bg=COLOR,
            fg="white",
            font=("Arial", 9)
        ).pack(pady=6)

    def titulo(contenedor, texto, tamano=17):
        tk.Label(
            contenedor,
            text=texto,
            font=("Arial", tamano, "bold"),
            bg="white",
            fg=COLOR
        ).pack(pady=15)

    def ventana_formulario(nombre, tamano="450x400"):
        formulario = tk.Toplevel(ventana)
        formulario.title(nombre)
        formulario.geometry(tamano)
        formulario.configure(bg="white")
        formulario.transient(ventana)
        return formulario

    # INICIO DE SESIÓN
    def mostrar_login():
        login = tk.Frame(ventana, bg="white")
        login.pack(fill="both", expand=True)

        tk.Label(
            login,
            text="SOFTWARE FJ",
            font=("Arial", 26, "bold"),
            bg=COLOR,
            fg="white",
            pady=25
        ).pack(fill="x")

        titulo(login, "Inicio de sesión", 20)

        tk.Label(login, text="Usuario", bg="white").pack()
        usuario = tk.Entry(login, width=30)
        usuario.pack(pady=8)

        tk.Label(login, text="Contraseña", bg="white").pack()
        clave = tk.Entry(login, width=30, show="*")
        clave.pack(pady=8)

        mensaje = tk.Label(login, text="", bg="white", fg="red")
        mensaje.pack(pady=8)

        def validar():
            if usuario_sistema.validar(usuario.get(), clave.get()):
                login.destroy()
                mostrar_sistema()
            else:
                mensaje.config(text="Usuario o contraseña incorrectos")

        boton(login, "Iniciar sesión", validar)

    # VENTANA PRINCIPAL
    def mostrar_sistema():
        encabezado = tk.Frame(ventana, bg=COLOR, height=80)
        encabezado.pack(fill="x")

        tk.Label(
            encabezado,
            text="Software FJ - Sistema de Reservas",
            font=("Arial", 22, "bold"),
            bg=COLOR,
            fg="white"
        ).pack(pady=20)

        menu = tk.Frame(ventana, bg="#d9e2ec", width=215)
        menu.pack(side="left", fill="y")

        contenido = tk.Frame(ventana, bg="white")
        contenido.pack(side="right", fill="both", expand=True)

        def limpiar():
            for elemento in contenido.winfo_children():
                elemento.destroy()

        # TABLAS GENERALES
        def mostrar_tabla(nombre, columnas, filas):
            limpiar()
            titulo(contenido, nombre)

            tabla = ttk.Treeview(
                contenido,
                columns=columnas,
                show="headings"
            )
            tabla.pack(fill="both", expand=True, padx=15, pady=10)

            for columna in columnas:
                tabla.heading(columna, text=columna)
                tabla.column(columna, width=140, anchor="center")

            for fila in filas:
                tabla.insert("", "end", values=fila)

            if not filas:
                tk.Label(
                    contenido,
                    text="No hay registros disponibles",
                    bg="white"
                ).pack(pady=10)

        # CLIENTES
        def mostrar_clientes():
            filas = [
                (
                    c.nombres,
                    c.apellidos,
                    c.documento,
                    c.correo,
                    c.fecha_registro.strftime("%d/%m/%Y %H:%M")
                )
                for c in clientes.lista_clientes
            ]

            mostrar_tabla(
                "Clientes registrados",
                ("Nombres", "Apellidos", "Documento", "Correo", "Fecha de registro"),
                filas
            )

        # REGISTRO DE CLIENTES
        def registrar_cliente(documento, formulario_anterior=None):
            nuevo = ventana_formulario(
                "Registrar cliente",
                "400x370"
            )
            titulo(nuevo, "REGISTRO DE CLIENTE", 16)

            campos = {}

            for campo in ("Nombres", "Apellidos", "Correo"):
                tk.Label(
                    nuevo,
                    text=campo + ":",
                    bg="white"
                ).pack()

                campos[campo] = tk.Entry(nuevo, width=35)
                campos[campo].pack(pady=6)

            tk.Label(
                nuevo,
                text=f"Documento: {documento}",
                bg="white"
            ).pack(pady=5)

            aviso = tk.Label(
                nuevo,
                text="",
                bg="white",
                fg="red"
            )

            aviso.pack()

            def guardar():
                try:
                    cliente = Cliente(
                        campos["Nombres"].get().strip(),
                        campos["Apellidos"].get().strip(),
                        documento,
                        campos["Correo"].get().strip()
                    )

                    clientes.agregar_cliente(cliente)

                    nuevo.destroy()

                    if formulario_anterior:
                        formulario_anterior.destroy()

                    seleccionar_servicio(cliente)

                except (ValueError, ErrorSistema) as error:
                    registrar_advertencia(
                        f"Error en el formulario de cliente: {error}"
                    )
                    aviso.config(text=str(error))

            boton(nuevo, "Guardar y continuar", guardar)


        # REGISTRO DE SERVICIO
        def registrar_servicio():
            formulario = ventana_formulario(
                "Registro de servicio",
                "420x300"
            )
            titulo(formulario, "REGISTRO DE SERVICIO")

            tk.Label(
                formulario,
                text="Número de documento:",
                bg="white"
            ).pack(pady=5)

            entrada = tk.Entry(formulario, width=32)
            entrada.pack(pady=8)

            mensaje = tk.Label(
                formulario,
                text="",
                bg="white",
                fg="red"
            )
            mensaje.pack()

            def buscar_cliente():
                documento = entrada.get().strip()

                if not documento:
                    mensaje.config(text="Ingrese el documento")
                    return

                cliente = next(
                    (
                        c for c in clientes.lista_clientes
                        if c.documento == documento
                    ),
                    None
                )

                if cliente:
                    formulario.destroy()
                    seleccionar_servicio(cliente)
                else:
                    mensaje.config(text="Cliente no registrado")
                    registrar_cliente(documento, formulario)

            boton(formulario, "Buscar cliente", buscar_cliente)

        # SELECCIÓN DE SERVICIO
        def seleccionar_servicio(cliente):
            formulario = ventana_formulario(
                "Seleccionar servicio",
                "430x300"
            )
            titulo(formulario, "SELECCIÓN DE SERVICIO")

            tk.Label(
                formulario,
                text=f"Cliente: {cliente.nombre_completo}",
                bg="white"
            ).pack(pady=5)

            tipo = ttk.Combobox(
                formulario,
                values=[
                    "Alquiler de sala",
                    "Alquiler de equipo",
                    "Asesoría de software"
                ],
                state="readonly",
                width=32
            )
            tipo.pack(pady=15)
            tipo.current(0)

            def continuar():
                opcion = tipo.get()
                formulario.destroy()

                if opcion == "Alquiler de sala":
                    registrar_sala(cliente)

                elif opcion == "Alquiler de equipo":
                    registrar_alquiler_equipos(cliente)

                elif opcion == "Asesoría de software":
                    registrar_asesoria(cliente)

            boton(formulario, "Continuar", continuar)

        # -----------------------------------------
        # MÓDULO DE EQUIPOS
        # -----------------------------------------
        def registrar_alquiler_equipos(cliente):
            formulario = ventana_formulario(
                "Alquiler de equipos",
                "850x650"
            )
            titulo(formulario, "ALQUILER DE EQUIPOS")

            tk.Label(
                formulario,
                text=f"Cliente: {cliente.nombre_completo} | Documento: {cliente.documento}",
                bg="white"
            ).pack()

            busqueda = tk.Frame(formulario, bg="white")
            busqueda.pack(pady=10)

            tk.Label(
                busqueda,
                text="Buscar artículo:",
                bg="white"
            ).pack(side="left", padx=5)

            entrada = tk.Entry(busqueda, width=25)
            entrada.pack(side="left", padx=5)

            tabla = ttk.Treeview(
                formulario,
                columns=("Código", "Artículo", "Precio", "Disponibles"),
                show="headings",
                height=7
            )
            tabla.pack(fill="x", padx=15, pady=8)

            for col in ("Código", "Artículo", "Precio", "Disponibles"):
                tabla.heading(col, text=col)
                tabla.column(col, anchor="center", width=140)

            def buscar():
                tabla.delete(*tabla.get_children())
                texto = entrada.get().strip().lower()

                for a in inventario.articulos:
                    if (
                        texto in a["codigo"].lower()
                        or texto in a["nombre"].lower()
                    ):
                        tabla.insert(
                            "",
                            "end",
                            values=(
                                a["codigo"],
                                a["nombre"],
                                f"${a['precio']:,.0f}",
                                a["disponibles"]
                            )
                        )

            boton(busqueda, "Buscar", buscar, 10)

            tk.Label(
                formulario,
                text="Cantidad:",
                bg="white"
            ).pack()

            cantidad = tk.Entry(formulario, width=10)
            cantidad.insert(0, "1")
            cantidad.pack(pady=5)

            seleccionados = []

            carrito = ttk.Treeview(
                formulario,
                columns=("Código", "Artículo", "Cantidad", "Subtotal"),
                show="headings",
                height=5
            )
            carrito.pack(fill="x", padx=15, pady=8)

            for col in ("Código", "Artículo", "Cantidad", "Subtotal"):
                carrito.heading(col, text=col)
                carrito.column(col, anchor="center")

            total_label = tk.Label(
                formulario,
                text="Total por hora: $0",
                bg="white",
                fg=COLOR,
                font=("Arial", 13, "bold")
            )
            total_label.pack(pady=5)

            def actualizar_carrito():
                carrito.delete(*carrito.get_children())
                total = 0

                for p in seleccionados:
                    a = inventario.buscar_articulo(p["codigo"])
                    subtotal = a["precio"] * p["cantidad"]
                    total += subtotal

                    carrito.insert(
                        "",
                        "end",
                        values=(
                            a["codigo"],
                            a["nombre"],
                            p["cantidad"],
                            f"${subtotal:,.0f}"
                        )
                    )

                total_label.config(
                    text=f"Total por hora: ${total:,.0f}"
                )

            def agregar():
                elegido = tabla.selection()

                if not elegido:
                    messagebox.showwarning(
                        "Aviso",
                        "Seleccione un artículo"
                    )
                    return

                try:
                    unidades = int(cantidad.get())

                    if unidades <= 0:
                        raise ValueError

                    codigo = tabla.item(
                        elegido[0],
                        "values"
                    )[0]

                    articulo = inventario.buscar_articulo(codigo)

                    actual = sum(
                        p["cantidad"]
                        for p in seleccionados
                        if p["codigo"] == codigo
                    )

                    if actual + unidades > articulo["disponibles"]:
                        messagebox.showerror(
                            "Inventario",
                            "No hay suficientes unidades disponibles"
                        )
                        return

                    existente = next(
                        (
                            p for p in seleccionados
                            if p["codigo"] == codigo
                        ),
                        None
                    )

                    if existente:
                        existente["cantidad"] += unidades
                    else:
                        seleccionados.append({
                            "codigo": codigo,
                            "cantidad": unidades
                        })

                    actualizar_carrito()

                except (ValueError, ErrorSistema):
                    messagebox.showerror(
                        "Error",
                        "Ingrese una cantidad válida"
                    )

            def quitar():
                elegido = carrito.selection()

                if not elegido:
                    messagebox.showwarning(
                        "Aviso",
                        "Seleccione un artículo"
                    )
                    return

                codigo = carrito.item(
                    elegido[0],
                    "values"
                )[0]

                seleccionados[:] = [
                    p for p in seleccionados
                    if p["codigo"] != codigo
                ]

                actualizar_carrito()

            acciones = tk.Frame(formulario, bg="white")
            acciones.pack(pady=5)

            boton(acciones, "Agregar artículo", agregar, 18)
            boton(acciones, "Quitar artículo", quitar, 18)

            def confirmar():
                if not seleccionados:
                    messagebox.showwarning(
                        "Aviso",
                        "Agregue al menos un artículo"
                    )
                    return

                try:
                    alquiler = inventario.registrar_alquiler(
                        cliente.documento,
                        seleccionados
                    )

                    messagebox.showinfo(
                        "Alquiler registrado",
                        f"Número: {alquiler['numero']}\n"
                        "Equipos registrados correctamente."
                    )

                    formulario.destroy()

                except (ValueError, ErrorSistema) as error:
                    messagebox.showerror("Error", str(error))

            boton(formulario, "Registrar alquiler", confirmar)
            buscar()

        # CONSULTAR EQUIPOS ALQUILADOS
        def mostrar_alquileres_equipos():
            form = ventana_formulario(
                "Equipos alquilados",
                "1000x520"
            )
            titulo(form, "EQUIPOS ALQUILADOS")

            columnas = (
                "Número",
                "Documento",
                "Equipos",
                "Entrega",
                "Estado",
                "Horas",
                "Total"
            )

            tabla = ttk.Treeview(
                form,
                columns=columnas,
                show="headings",
                height=13
            )
            tabla.pack(fill="both", expand=True, padx=12, pady=10)

            for col in columnas:
                tabla.heading(col, text=col)
                tabla.column(col, width=125, anchor="center")

            def actualizar():
                tabla.delete(*tabla.get_children())

                for a in inventario.alquileres:
                    equipos = ", ".join(
                        f"{p['nombre']} x{p['cantidad']}"
                        for p in a["productos"]
                    )

                    entrega = datetime.fromisoformat(
                        a["fecha_entrega"]
                    ).strftime("%d/%m/%Y %H:%M")

                    tabla.insert(
                        "",
                        "end",
                        iid=str(a["numero"]),
                        values=(
                            a["numero"],
                            a["documento_cliente"],
                            equipos,
                            entrega,
                            a["estado"],
                            a["horas_cobradas"],
                            f"${a['total_pagar']:,.0f}"
                        )
                    )

            def devolver():
                elegido = tabla.selection()

                if not elegido:
                    messagebox.showwarning(
                        "Aviso",
                        "Seleccione un alquiler"
                    )
                    return

                numero = int(elegido[0])

                registro = next(
                    a for a in inventario.alquileres
                    if a["numero"] == numero
                )

                if registro["estado"] == "Devuelto":
                    messagebox.showinfo(
                        "Aviso",
                        "Este alquiler ya fue devuelto"
                    )
                    return

                devolucion = ventana_formulario(
                    "Registrar devolución",
                    "380x240"
                )
                titulo(devolucion, f"DEVOLUCIÓN N.º {numero}", 14)

                tk.Label(
                    devolucion,
                    text="Fecha y hora (DD/MM/AAAA HH:MM):",
                    bg="white"
                ).pack(pady=5)

                fecha = tk.Entry(devolucion, width=25)
                fecha.insert(
                    0,
                    datetime.now().strftime("%d/%m/%Y %H:%M")
                )
                fecha.pack(pady=8)

                def cobrar():
                    try:
                        alquiler = inventario.registrar_devolucion(
                            numero,
                            fecha.get().strip()
                        )

                        messagebox.showinfo(
                            "Devolución registrada",
                            f"Horas cobradas: {alquiler['horas_cobradas']}\n"
                            f"Total: ${alquiler['total_pagar']:,.0f}"
                        )

                        devolucion.destroy()
                        actualizar()

                    except (ValueError, ErrorSistema) as error:
                        messagebox.showerror("Error", str(error))

                boton(
                    devolucion,
                    "ACEPTAR DEVOLUCIÓN",
                    cobrar,
                    25
                )

            boton(
                form,
                "Registrar devolución / cobro",
                devolver,
                30
            )

            actualizar()

        # -----------------------------------------
        # MÓDULO DE SALAS
        # -----------------------------------------
        def registrar_sala(cliente):
            form = ventana_formulario(
                "Reservar sala",
                "480x590"
            )
            titulo(form, "RESERVA DE SALA")

            tk.Label(
                form,
                text=f"Cliente: {cliente.nombre_completo}",
                bg="white"
            ).pack(pady=4)

            tk.Label(
                form,
                text="Cantidad de personas:",
                bg="white"
            ).pack()

            personas = tk.Entry(form, width=20)
            personas.pack(pady=5)

            paquete_label = tk.Label(
                form,
                text="Paquete: sin seleccionar",
                bg="white",
                fg=COLOR
            )
            paquete_label.pack(pady=5)

            precio_label = tk.Label(
                form,
                text="Precio por hora: $0",
                bg="white",
                fg=COLOR
            )
            precio_label.pack(pady=5)

            def mostrar_paquete(event=None):
                try:
                    paquete = salas.obtener_paquete(
                        int(personas.get())
                    )

                    if paquete:
                        paquete_label.config(
                            text=f"Paquete: {paquete['nombre']} "
                                 f"({paquete['min']} a {paquete['max']} personas)"
                        )

                        precio_label.config(
                            text=f"Precio por hora: ${paquete['precio']:,.0f}"
                        )
                    else:
                        paquete_label.config(
                            text="Capacidad entre 1 y 200"
                        )

                        precio_label.config(
                            text="Precio por hora: $0"
                        )

                except (ValueError, ErrorSistema):
                    paquete_label.config(
                        text="Ingrese la cantidad de personas"
                    )

                    precio_label.config(
                        text="Precio por hora: $0"
                    )

            personas.bind("<KeyRelease>", mostrar_paquete)

            campos = {}

            for nombre in (
                "Fecha (DD/MM/AAAA)",
                "Hora inicio (HH:MM)",
                "Hora final (HH:MM)"
            ):
                tk.Label(
                    form,
                    text=nombre,
                    bg="white"
                ).pack(pady=3)

                campos[nombre] = tk.Entry(form, width=22)
                campos[nombre].pack(pady=4)

            total_label = tk.Label(
                form,
                text="Total a pagar: $0",
                bg="white",
                fg=COLOR,
                font=("Arial", 14, "bold")
            )
            total_label.pack(pady=10)

            def calcular():
                try:
                    cantidad = int(personas.get())
                    paquete = salas.obtener_paquete(cantidad)

                    if paquete is None:
                        raise ValueError(
                            "La capacidad debe estar entre 1 y 200"
                        )

                    fecha = campos[
                        "Fecha (DD/MM/AAAA)"
                    ].get().strip()

                    inicio = campos[
                        "Hora inicio (HH:MM)"
                    ].get().strip()

                    fin = campos[
                        "Hora final (HH:MM)"
                    ].get().strip()

                    inicio_dt = datetime.strptime(
                        f"{fecha} {inicio}",
                        "%d/%m/%Y %H:%M"
                    )

                    fin_dt = datetime.strptime(
                        f"{fecha} {fin}",
                        "%d/%m/%Y %H:%M"
                    )

                    if inicio_dt <= datetime.now():
                        raise ValueError(
                            "La reserva debe ser futura"
                        )

                    if fin_dt <= inicio_dt:
                        raise ValueError(
                            "La hora final debe ser posterior"
                        )

                    minutos = (
                        fin_dt - inicio_dt
                    ).total_seconds() / 60

                    if minutos % 60 != 0:
                        raise ValueError(
                            "La reserva debe ser por horas completas"
                        )

                    horas = int(minutos / 60)
                    total = paquete["precio"] * horas

                    total_label.config(
                        text=f"Total a pagar: ${total:,.0f}"
                    )

                    return fecha, inicio, fin, total

                except (ValueError, ErrorSistema) as error:
                    messagebox.showerror("Error", str(error))
                    return None

            def confirmar():
                datos = calcular()

                if not datos:
                    return

                if not messagebox.askyesno(
                    "Confirmar reserva",
                    f"Total de la reserva: ${datos[3]:,.0f}\n"
                    "¿Confirma que el cliente realizó el pago "
                    "y desea registrar la reserva?"
                ):
                    return

                try:
                    reserva = salas.registrar_reserva(
                        cliente,
                        personas.get(),
                        datos[0],
                        datos[1],
                        datos[2]
                    )

                    messagebox.showinfo(
                        "Reserva registrada",
                        f"Número: {reserva['numero']}\n"
                        f"Paquete: {reserva['paquete']}\n"
                        f"Total: ${reserva['total']:,.0f}\n"
                        f"Pago: {reserva['pago']}"
                    )

                    form.destroy()

                except (ValueError, ErrorSistema) as error:
                    messagebox.showerror("Error", str(error))

            boton(form, "Calcular valor", calcular)
            boton(form, "Confirmar reserva", confirmar)

        # CONSULTAR SALAS RESERVADAS
        def mostrar_salas():
            form = ventana_formulario(
                "Salas reservadas",
                "1100x550"
            )
            titulo(form, "SALAS RESERVADAS")

            columnas = (
                "Número",
                "Cliente",
                "Personas",
                "Paquete",
                "Fecha",
                "Inicio",
                "Fin",
                "Total",
                "Pago",
                "Estado"
            )

            tabla = ttk.Treeview(
                form,
                columns=columnas,
                show="headings",
                height=12
            )
            tabla.pack(fill="both", expand=True, padx=10, pady=10)

            for col in columnas:
                tabla.heading(col, text=col)
                tabla.column(col, width=100, anchor="center")

            def actualizar():
                tabla.delete(*tabla.get_children())

                for r in salas.reservas:
                    tabla.insert(
                        "",
                        "end",
                        iid=str(r["numero"]),
                        values=(
                            r["numero"],
                            r["cliente"],
                            r["personas"],
                            r["paquete"],
                            r["fecha"],
                            r["hora_inicio"],
                            r["hora_fin"],
                            f"${r['total']:,.0f}",
                            r["pago"],
                            r["estado"]
                        )
                    )

            def cancelar():
                elegido = tabla.selection()

                if not elegido:
                    messagebox.showwarning(
                        "Aviso",
                        "Seleccione una reserva"
                    )
                    return

                numero = int(elegido[0])

                if messagebox.askyesno(
                    "Cancelar reserva",
                    "¿Está seguro de cancelar esta reserva?"
                ):
                    try:
                        salas.cancelar_reserva(numero)
                        actualizar()

                        messagebox.showinfo(
                            "Reserva",
                            "Reserva cancelada correctamente"
                        )

                    except (ValueError, ErrorSistema) as error:
                        messagebox.showerror("Error", str(error))

            acciones = tk.Frame(form, bg="white")
            acciones.pack(pady=8)

            boton(
                acciones,
                "Cancelar reserva",
                cancelar,
                18
            )

            actualizar()

        # -----------------------------------------
        # MÓDULO DE ASESORÍAS
        # -----------------------------------------
        def registrar_asesoria(cliente):
            form = ventana_formulario(
                "Asesoría de software",
                "480x620"
            )
            titulo(form, "ASESORÍA DE SOFTWARE")

            tk.Label(
                form,
                text=f"Cliente: {cliente.nombre_completo}",
                bg="white"
            ).pack(pady=5)

            tk.Label(
                form,
                text="Tipo de servicio:",
                bg="white"
            ).pack()

            servicio = ttk.Combobox(
                form,
                values=list(asesorias.SERVICIOS.keys()),
                state="readonly",
                width=35
            )
            servicio.pack(pady=7)
            servicio.current(0)

            precio_label = tk.Label(
                form,
                text="",
                bg="white",
                fg=COLOR
            )
            precio_label.pack(pady=5)

            def mostrar_precio(event=None):
                nombre = servicio.get()

                if nombre:
                    precio_label.config(
                        text=f"Precio por hora: "
                             f"${asesorias.SERVICIOS[nombre]:,.0f}"
                    )

            servicio.bind(
                "<<ComboboxSelected>>",
                mostrar_precio
            )
            mostrar_precio()

            campos = {}

            for nombre in (
                "Fecha (DD/MM/AAAA)",
                "Hora inicio (HH:MM)",
                "Hora final (HH:MM)"
            ):
                tk.Label(
                    form,
                    text=nombre,
                    bg="white"
                ).pack(pady=3)

                campos[nombre] = tk.Entry(form, width=25)
                campos[nombre].pack(pady=4)

            tk.Label(
                form,
                text="Descripción del trabajo:",
                bg="white"
            ).pack(pady=3)

            descripcion = tk.Text(
                form,
                width=40,
                height=3
            )
            descripcion.pack(pady=5)

            total_label = tk.Label(
                form,
                text="Total a pagar: $0",
                bg="white",
                fg=COLOR,
                font=("Arial", 14, "bold")
            )
            total_label.pack(pady=8)

            def calcular():
                try:
                    datos = asesorias.calcular_total(
                        servicio.get(),
                        campos["Fecha (DD/MM/AAAA)"].get().strip(),
                        campos["Hora inicio (HH:MM)"].get().strip(),
                        campos["Hora final (HH:MM)"].get().strip()
                    )

                    horas, precio, total = datos

                    total_label.config(
                        text=f"{horas} hora(s) x ${precio:,.0f}\n"
                             f"Total a pagar: ${total:,.0f}"
                    )

                    return datos

                except (ValueError, ErrorSistema) as error:
                    messagebox.showerror("Error", str(error))
                    return None

            def confirmar_pago():
                datos = calcular()

                if not datos:
                    return

                horas, precio, total = datos

                if not messagebox.askyesno(
                    "Confirmar pago",
                    f"Servicio: {servicio.get()}\n"
                    f"Duración: {horas} hora(s)\n"
                    f"Total a pagar: ${total:,.0f}\n\n"
                    "¿Confirma que el cliente realizó el pago?"
                ):
                    return

                try:
                    registro = asesorias.registrar_asesoria(
                        cliente,
                        servicio.get(),
                        campos["Fecha (DD/MM/AAAA)"].get().strip(),
                        campos["Hora inicio (HH:MM)"].get().strip(),
                        campos["Hora final (HH:MM)"].get().strip(),
                        descripcion.get("1.0", "end").strip()
                    )

                    messagebox.showinfo(
                        "Asesoría programada",
                        f"Número: {registro['numero']}\n"
                        f"Total pagado: ${registro['total']:,.0f}\n"
                        "Asesoría programada correctamente."
                    )

                    form.destroy()

                except (ValueError, ErrorSistema) as error:
                    messagebox.showerror("Error", str(error))

            boton(form, "Calcular valor", calcular)

            boton(
                form,
                "Confirmar pago y programar",
                confirmar_pago
            )

        # CONSULTAR ASESORÍAS PROGRAMADAS
        def mostrar_asesorias():
            form = ventana_formulario(
                "Asesorías programadas",
                "1100x530"
            )
            titulo(form, "ASESORÍAS PROGRAMADAS")

            columnas = (
                "Número",
                "Cliente",
                "Documento",
                "Servicio",
                "Fecha",
                "Inicio",
                "Fin",
                "Horas",
                "Total",
                "Pago",
                "Estado"
            )

            tabla = ttk.Treeview(
                form,
                columns=columnas,
                show="headings",
                height=12
            )
            tabla.pack(fill="both", expand=True, padx=10, pady=10)

            for col in columnas:
                tabla.heading(col, text=col)
                tabla.column(col, width=105, anchor="center")

            def actualizar():
                tabla.delete(*tabla.get_children())

                for a in asesorias.registros:
                    tabla.insert(
                        "",
                        "end",
                        iid=str(a["numero"]),
                        values=(
                            a["numero"],
                            a["cliente"],
                            a["documento"],
                            a["servicio"],
                            a["fecha"],
                            a["hora_inicio"],
                            a["hora_fin"],
                            a["horas"],
                            f"${a['total']:,.0f}",
                            a["pago"],
                            a["estado"]
                        )
                    )

            def ver_detalle():
                elegido = tabla.selection()

                if not elegido:
                    messagebox.showwarning(
                        "Aviso",
                        "Seleccione una asesoría"
                    )
                    return

                registro = asesorias.buscar_asesoria(
                    int(elegido[0])
                )

                messagebox.showinfo(
                    "Detalle de asesoría",
                    f"Número: {registro['numero']}\n"
                    f"Cliente: {registro['cliente']}\n"
                    f"Servicio: {registro['servicio']}\n"
                    f"Descripción: {registro['descripcion']}\n"
                    f"Fecha: {registro['fecha']}\n"
                    f"Horario: {registro['hora_inicio']} - "
                    f"{registro['hora_fin']}\n"
                    f"Horas: {registro['horas']}\n"
                    f"Total pagado: ${registro['total']:,.0f}\n"
                    f"Estado: {registro['estado']}"
                )

            def cancelar():
                elegido = tabla.selection()

                if not elegido:
                    messagebox.showwarning(
                        "Aviso",
                        "Seleccione una asesoría"
                    )
                    return

                numero = int(elegido[0])
                registro = asesorias.buscar_asesoria(numero)

                if registro["estado"] == "Cancelada":
                    messagebox.showinfo(
                        "Aviso",
                        "Esta asesoría ya está cancelada"
                    )
                    return

                if messagebox.askyesno(
                    "Cancelar asesoría",
                    "¿Desea cancelar esta asesoría?"
                ):
                    try:
                        asesorias.cancelar_asesoria(numero)
                        actualizar()

                        messagebox.showinfo(
                            "Asesoría",
                            "Asesoría cancelada correctamente"
                        )

                    except (ValueError, ErrorSistema) as error:
                        messagebox.showerror("Error", str(error))

            acciones = tk.Frame(form, bg="white")
            acciones.pack(pady=8)

            boton(
                acciones,
                "Ver detalle",
                ver_detalle,
                18
            )

            boton(
                acciones,
                "Cancelar asesoría",
                cancelar,
                18
            )

            actualizar()

        # BOTONES DEL MENÚ PRINCIPAL
        opciones = [
            ("Registro de servicios", registrar_servicio),
            ("Equipos alquilados", mostrar_alquileres_equipos),
            ("Salas reservadas", mostrar_salas),
            ("Asesorías programadas", mostrar_asesorias),
            ("Clientes", mostrar_clientes)
        ]

        for texto, funcion in opciones:
            boton(menu, texto, funcion)

        tk.Button(
            menu,
            text="Salir",
            width=23,
            command=ventana.destroy
        ).pack(side="bottom", pady=15)

        mostrar_clientes()

    mostrar_login()
    ventana.mainloop()