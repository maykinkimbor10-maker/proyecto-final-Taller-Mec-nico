import tkinter as tk
from tkinter import ttk, messagebox, font
import mysql.connector
from mysql.connector import Error
from datetime import date
import math

class ConexionBD:
    def __init__(self, host="localhost", port=3306, user="root", password="", database="Taller_Mecanico"):
        self.config = {"host": host, "port": port, "user": user, "password": password, "database": database}
        self.conn = None
        self.cursor = None

    def conectar(self):
        try:
            self.conn = mysql.connector.connect(**self.config)
            self.cursor = self.conn.cursor(dictionary=True)
            return True
        except Error as e:
            messagebox.showerror("Error de conexión", f"No se pudo conectar:\n{e}")
            return False

    def cerrar(self):
        try:
            if self.cursor:
                self.cursor.close()
            if self.conn:
                self.conn.close()
        except:
            pass

    def ejecutar(self, sql, params=None):
        try:
            if not self.conn or not self.conn.is_connected():
                if not self.conectar():
                    return False
            self.cursor.execute(sql, params or ())
            self.conn.commit()
            return True
        except Error as e:
            messagebox.showerror("Error", str(e))
            return False

    def consultar(self, sql, params=None):
        try:
            if not self.conn or not self.conn.is_connected():
                if not self.conectar():
                    return []
            self.cursor.execute(sql, params or ())
            return self.cursor.fetchall()
        except Error as e:
            messagebox.showerror("Error", str(e))
            return []

class TallerApp:
    def __init__(self, root, db):
        self.root = root
        self.db = db
        self.root.title("Taller mecánico")
        self.root.geometry("1200x760")
        self.root.minsize(1000, 650)
        self.green = "#2e8b57"
        self.light_green = "#3cb371"
        self.root.configure(bg=self.green)
        self.gear_angle = 0
        self.gear_running = False
        self._build_inicio()

    def _limpiar(self):
        for w in self.root.winfo_children():
            w.destroy()

    def _salir(self):
        try:
            self.db.cerrar()
        finally:
            self.root.destroy()

    def _build_inicio(self):
        self._limpiar()
        cont = tk.Frame(self.root, bg=self.green)
        cont.pack(expand=True, fill="both")
        cont.grid_rowconfigure(0, weight=1)
        cont.grid_rowconfigure(1, weight=1)
        cont.grid_rowconfigure(2, weight=1)
        cont.grid_columnconfigure(0, weight=1)

        fsmall = font.Font(family="Helvetica", size=14, weight="bold")
        flog = font.Font(family="Helvetica", size=32, weight="bold")

        lbl_uni = tk.Label(cont, text="UNIVERSIDAD AUTÓNOMA DE CHIAPAS\nFACULTAD DE CONTADURÍA Y ADMINISTRACIÓN C-1", bg=self.green, fg="white", font=fsmall, justify="center")
        lbl_uni.grid(row=0, column=0, sticky="n", pady=(34, 6))

        lbl_t = tk.Label(cont, text="TALLER MECÁNICO", bg=self.green, fg="white", font=flog, justify="center")
        lbl_t.grid(row=1, column=0, sticky="n", pady=(6, 6))

        cf = tk.Frame(cont, bg=self.green)
        cf.grid(row=2, column=0, sticky="n")

        self.canvas = tk.Canvas(cf, width=180, height=180, bg=self.green, highlightthickness=0)
        self.canvas.pack(side="left", padx=12, pady=12)
        self._dibujar_engranaje(90, 90, 60, 12)

        info = tk.Frame(cf, bg=self.green)
        info.pack(side="left", padx=6)

        lbl_info = tk.Label(info, text="Sistema de gestión\nTaller mecánico", bg=self.green, fg="white", font=fsmall, justify="left")
        lbl_info.pack(anchor="w", pady=(30, 6))

        btns = tk.Frame(info, bg=self.green)
        btns.pack(pady=8)

        b_start = tk.Button(btns, text="INICIAR", width=18, height=2, bg="white", fg=self.green, font=fsmall, command=self._animar_y_abrir)
        b_exit = tk.Button(btns, text="SALIR", width=12, height=2, bg="white", fg=self.green, font=fsmall, command=self._salir)
        b_start.pack(side="left", padx=8)
        b_exit.pack(side="left", padx=8)

    def _dibujar_engranaje(self, cx, cy, r, teeth):
        self.canvas.delete("all")
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=self.light_green, outline="white", width=2, tags="gear")
        for i in range(teeth):
            ang = 2 * math.pi * i / teeth
            x1 = cx + (r + 6) * math.cos(ang)
            y1 = cy + (r + 6) * math.sin(ang)
            x2 = cx + (r + 18) * math.cos(ang)
            y2 = cy + (r + 18) * math.sin(ang)
            self.canvas.create_line(x1, y1, x2, y2, fill="white", width=4, tags="gear")
        self.canvas.create_oval(cx - 10, cy - 10, cx + 10, cy + 10, fill="white", outline="white", tags="gear")

    def _paso_rotacion(self):
        cx, cy = 90, 90
        self.gear_angle = (self.gear_angle + 12) % 360
        a = math.radians(self.gear_angle)
        self.canvas.delete("gear")
        r = 60
        teeth = 12
        circ = []
        steps = 24
        for i in range(steps):
            ang = 2 * math.pi * i / steps + a
            circ.append(cx + r * math.cos(ang))
            circ.append(cy + r * math.sin(ang))
        self.canvas.create_polygon(circ, fill=self.light_green, outline="white", width=2, tags="gear")
        for i in range(teeth):
            ang = 2 * math.pi * i / teeth + a
            x1 = cx + (r + 6) * math.cos(ang)
            y1 = cy + (r + 6) * math.sin(ang)
            x2 = cx + (r + 18) * math.cos(ang)
            y2 = cy + (r + 18) * math.sin(ang)
            self.canvas.create_line(x1, y1, x2, y2, fill="white", width=4, tags="gear")
        self.canvas.create_oval(cx - 10, cy - 10, cx + 10, cy + 10, fill="white", outline="white", tags="gear")
        if self.gear_running:
            self.root.after(40, self._paso_rotacion)

    def _animar_y_abrir(self):
        if self.gear_running:
            return
        self.gear_running = True
        self._paso_rotacion()
        self.root.after(900, self._abrir_menu)

    def _abrir_menu(self):
        self.gear_running = False
        self._menu_principal()

    def _menu_principal(self):
        self._limpiar()
        frame = tk.Frame(self.root, bg=self.green)
        frame.pack(expand=True, fill="both")
        frame.grid_rowconfigure(0, weight=1)
        ftitle = font.Font(family="Helvetica", size=20, weight="bold")
        lbl = tk.Label(frame, text="MENÚ PRINCIPAL", bg=self.green, fg="white", font=ftitle)
        lbl.pack(pady=(30, 10))
        bf = tk.Frame(frame, bg=self.green)
        bf.pack(pady=20)
        def boton(text, cmd):
            return tk.Button(bf, text=text, width=18, height=2, bg="white", fg=self.green, command=cmd)
        boton("CLIENTES", lambda: self._seccion("clientes")).grid(row=0, column=0, padx=12, pady=8)
        boton("VEHÍCULOS", lambda: self._seccion("vehiculos")).grid(row=0, column=1, padx=12, pady=8)
        boton("EMPLEADOS", lambda: self._seccion("empleados")).grid(row=1, column=0, padx=12, pady=8)
        boton("SERVICIOS", lambda: self._seccion("servicios")).grid(row=1, column=1, padx=12, pady=8)
        boton("PARTES", lambda: self._seccion("partes")).grid(row=2, column=0, padx=12, pady=8)
        boton("PROVEEDORES", lambda: self._seccion("proveedores")).grid(row=2, column=1, padx=12, pady=8)
        boton("INVENTARIO", lambda: self._seccion("inventario")).grid(row=3, column=0, padx=12, pady=8)
        boton("ORDENES", lambda: self._seccion("ordenes")).grid(row=3, column=1, padx=12, pady=8)
        boton("FACTURAS", lambda: self._seccion("facturas")).grid(row=4, column=0, padx=12, pady=8)
        bback = tk.Button(frame, text="VOLVER AL INICIO", width=18, bg="red", fg="white", command=self._build_inicio)
        bback.pack(pady=20)

    def _seccion(self, name):
        self._limpiar()
        frame = tk.Frame(self.root, bg=self.green)
        frame.pack(expand=True, fill="both")
        frame.grid_columnconfigure(0, weight=0)
        frame.grid_columnconfigure(1, weight=1)
        left = tk.Frame(frame, bg=self.green, padx=12, pady=12)
        left.grid(row=0, column=0, sticky="ns")
        right = tk.Frame(frame, bg=self.green, padx=12, pady=12)
        right.grid(row=0, column=1, sticky="nsew")
        fh = font.Font(family="Helvetica", size=16, weight="bold")
        lbl = tk.Label(left, text=name.upper(), bg=self.green, fg="white", font=fh)
        lbl.pack(pady=(4, 12))
        entries = {}
        if name == "clientes":
            fields = ["Nombre", "Teléfono", "Correo", "Dirección"]
            table = "Clientes"
            cols = ("id", "nombre", "telefono", "correo", "direccion")
        elif name == "vehiculos":
            fields = ["ID Cliente", "Marca", "Modelo", "Año", "Matrícula", "No. Serie"]
            table = "Vehiculos"
            cols = ("id", "cliente_id", "marca", "modelo", "anio", "matricula", "numero_serie")
        elif name == "empleados":
            fields = ["Nombre", "Puesto", "Teléfono", "Correo"]
            table = "Empleados"
            cols = ("id", "nombre", "puesto", "telefono", "correo")
        elif name == "servicios":
            fields = ["Nombre servicio", "Descripción", "Costo"]
            table = "Servicios"
            cols = ("id", "nombre", "descripcion", "costo")
        elif name == "partes":
            fields = ["Nombre parte", "Descripción", "Precio"]
            table = "Partes"
            cols = ("id", "nombre_parte", "descripcion", "precio")
        elif name == "proveedores":
            fields = ["Nombre", "Teléfono", "Correo", "Dirección"]
            table = "Proveedores"
            cols = ("id", "nombre", "telefono", "correo", "direccion")
        elif name == "inventario":
            fields = ["Parte ID", "Proveedor ID", "Cantidad"]
            table = "Inventario"
            cols = ("id", "parte_id", "proveedor_id", "cantidad")
        elif name == "ordenes":
            fields = ["Vehículo ID", "Empleado ID", "Fecha (YYYY-MM-DD)", "Estado", "Total"]
            table = "Ordenes"
            cols = ("id", "vehiculo_id", "empleado_id", "fecha_orden", "estado", "total")
        else:
            fields = ["Orden ID", "Fecha factura (YYYY-MM-DD)", "Metodo pago", "Total"]
            table = "Facturas"
            cols = ("id", "orden_id", "fecha_factura", "metodo_pago", "total")
        for f in fields:
            l = tk.Label(left, text=f, bg=self.green, fg="white", anchor="w")
            l.pack(fill="x", pady=(6, 2))
            e = ttk.Entry(left)
            e.pack(fill="x", pady=(0, 4))
            entries[f.lower()] = e
        box = tk.Frame(left, bg=self.green)
        box.pack(pady=12, fill="x")
        badd = tk.Button(box, text="AGREGAR", bg="white", fg=self.green, width=14, command=lambda: self._add(name, entries, table, tree))
        bup = tk.Button(box, text="ACTUALIZAR", bg="white", fg=self.green, width=14, command=lambda: self._update(name, entries, table, tree))
        bdel = tk.Button(box, text="ELIMINAR", bg="white", fg=self.green, width=14, command=lambda: self._delete(name, table, tree))
        bshow = tk.Button(box, text="MOSTRAR REGISTROS", bg="white", fg=self.green, width=20, command=lambda: self._load(table, cols, tree))
        badd.grid(row=0, column=0, padx=6, pady=4)
        bup.grid(row=0, column=1, padx=6, pady=4)
        bdel.grid(row=1, column=0, padx=6, pady=4)
        bshow.grid(row=1, column=1, padx=6, pady=4)
        bback = tk.Button(left, text="REGRESAR", bg="red", fg="white", width=20, command=self._menu_principal)
        bback.pack(pady=(10, 0))
        if name == "ordenes":
            bgest = tk.Button(left, text="GESTIONAR ORDEN", bg="white", fg=self.green, width=20, command=lambda: self._gestionar_orden(entries, tree))
            bgest.pack(pady=(8, 2))
        tf = tk.Frame(right, bg=self.green)
        tf.pack(fill="both", expand=True)
        tree = ttk.Treeview(tf, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c.capitalize())
            tree.column(c, width=120 if c == "id" else 160, anchor="w")
        tree.pack(fill="both", expand=True, side="left")
        sb = ttk.Scrollbar(tf, orient="vertical", command=tree.yview)
        tree.configure(yscroll=sb.set)
        sb.pack(side="right", fill="y")
        tree.bind("<<TreeviewSelect>>", lambda e: self._rellenar(name, entries, tree))
        self._load(table, cols, tree)

    def _load(self, table, cols, tree):
        for i in tree.get_children():
            tree.delete(i)
        rows = self.db.consultar(self._sql(table))
        for r in rows:
            if table == "Clientes":
                vals = (r.get("cliente_id"), r.get("nombre"), r.get("telefono"), r.get("correo"), r.get("direccion"))
            elif table == "Vehiculos":
                vals = (r.get("vehiculo_id"), r.get("cliente_id"), r.get("marca"), r.get("modelo"), r.get("anio"), r.get("matricula"), r.get("numero_serie"))
            elif table == "Empleados":
                vals = (r.get("empleado_id"), r.get("nombre"), r.get("puesto"), r.get("telefono"), r.get("correo"))
            elif table == "Servicios":
                vals = (r.get("servicio_id"), r.get("nombre_servicio"), r.get("descripcion"), str(r.get("costo")))
            elif table == "Partes":
                vals = (r.get("parte_id"), r.get("nombre_parte"), r.get("descripcion"), str(r.get("precio")))
            elif table == "Proveedores":
                vals = (r.get("proveedor_id"), r.get("nombre"), r.get("telefono"), r.get("correo"), r.get("direccion"))
            elif table == "Inventario":
                vals = (r.get("inventario_id"), r.get("parte_id"), r.get("proveedor_id"), r.get("cantidad"))
            elif table == "Ordenes":
                vals = (r.get("orden_id"), r.get("vehiculo_id"), r.get("empleado_id"), str(r.get("fecha_orden")), r.get("estado"), str(r.get("total")))
            else:
                vals = (r.get("factura_id"), r.get("orden_id"), str(r.get("fecha_factura")), r.get("metodo_pago"), str(r.get("total")))
            tree.insert("", "end", values=vals)

    def _sql(self, table):
        if table == "Clientes":
            return "SELECT cliente_id, nombre, telefono, correo, direccion FROM Clientes"
        if table == "Vehiculos":
            return "SELECT vehiculo_id, cliente_id, marca, modelo, anio, matricula, numero_serie FROM Vehiculos"
        if table == "Empleados":
            return "SELECT empleado_id, nombre, puesto, telefono, correo FROM Empleados"
        if table == "Servicios":
            return "SELECT servicio_id, nombre_servicio, descripcion, costo FROM Servicios"
        if table == "Partes":
            return "SELECT parte_id, nombre_parte, descripcion, precio FROM Partes"
        if table == "Proveedores":
            return "SELECT proveedor_id, nombre, telefono, correo, direccion FROM Proveedores"
        if table == "Inventario":
            return "SELECT inventario_id, parte_id, proveedor_id, cantidad FROM Inventario"
        if table == "Ordenes":
            return "SELECT orden_id, vehiculo_id, empleado_id, fecha_orden, estado, total FROM Ordenes"
        return "SELECT factura_id, orden_id, fecha_factura, metodo_pago, total FROM Facturas"

    def _rellenar(self, name, entries, tree):
        sel = tree.selection()
        if not sel:
            return
        v = tree.item(sel[0])["values"]
        try:
            if name == "clientes":
                entries["nombre"].delete(0, "end"); entries["nombre"].insert(0, v[1] or "")
                entries["teléfono"].delete(0, "end"); entries["teléfono"].insert(0, v[2] or "")
                entries["correo"].delete(0, "end"); entries["correo"].insert(0, v[3] or "")
                entries["dirección"].delete(0, "end"); entries["dirección"].insert(0, v[4] or "")
            elif name == "vehiculos":
                entries["id cliente"].delete(0, "end"); entries["id cliente"].insert(0, v[1] or "")
                entries["marca"].delete(0, "end"); entries["marca"].insert(0, v[2] or "")
                entries["modelo"].delete(0, "end"); entries["modelo"].insert(0, v[3] or "")
                entries["año"].delete(0, "end"); entries["año"].insert(0, v[4] or "")
                entries["matrícula"].delete(0, "end"); entries["matrícula"].insert(0, v[5] or "")
                entries["no. serie"].delete(0, "end"); entries["no. serie"].insert(0, v[6] or "")
            elif name == "empleados":
                entries["nombre"].delete(0, "end"); entries["nombre"].insert(0, v[1] or "")
                entries["puesto"].delete(0, "end"); entries["puesto"].insert(0, v[2] or "")
                entries["teléfono"].delete(0, "end"); entries["teléfono"].insert(0, v[3] or "")
                entries["correo"].delete(0, "end"); entries["correo"].insert(0, v[4] or "")
            elif name == "servicios":
                entries["nombre servicio"].delete(0, "end"); entries["nombre servicio"].insert(0, v[1] or "")
                entries["descripción"].delete(0, "end"); entries["descripción"].insert(0, v[2] or "")
                entries["costo"].delete(0, "end"); entries["costo"].insert(0, v[3] or "")
            elif name == "partes":
                entries["nombre parte"].delete(0, "end"); entries["nombre parte"].insert(0, v[1] or "")
                entries["descripción"].delete(0, "end"); entries["descripción"].insert(0, v[2] or "")
                entries["precio"].delete(0, "end"); entries["precio"].insert(0, v[3] or "")
            elif name == "proveedores":
                entries["nombre"].delete(0, "end"); entries["nombre"].insert(0, v[1] or "")
                entries["teléfono"].delete(0, "end"); entries["teléfono"].insert(0, v[2] or "")
                entries["correo"].delete(0, "end"); entries["correo"].insert(0, v[3] or "")
                entries["dirección"].delete(0, "end"); entries["dirección"].insert(0, v[4] or "")
            elif name == "inventario":
                entries["parte id"].delete(0, "end"); entries["parte id"].insert(0, v[1] or "")
                entries["proveedor id"].delete(0, "end"); entries["proveedor id"].insert(0, v[2] or "")
                entries["cantidad"].delete(0, "end"); entries["cantidad"].insert(0, v[3] or "")
            elif name == "ordenes":
                entries["vehículo id"].delete(0, "end"); entries["vehículo id"].insert(0, v[1] or "")
                entries["empleado id"].delete(0, "end"); entries["empleado id"].insert(0, v[2] or "")
                entries["fecha (yyyy-mm-dd)"].delete(0, "end"); entries["fecha (yyyy-mm-dd)"].insert(0, v[3] or "")
                entries["estado"].delete(0, "end"); entries["estado"].insert(0, v[4] or "")
                entries["total"].delete(0, "end"); entries["total"].insert(0, v[5] or "")
            else:
                entries["orden id"].delete(0, "end"); entries["orden id"].insert(0, v[1] or "")
                entries["fecha factura (yyyy-mm-dd)"].delete(0, "end"); entries["fecha factura (yyyy-mm-dd)"].insert(0, v[2] or "")
                entries["metodo pago"].delete(0, "end"); entries["metodo pago"].insert(0, v[3] or "")
                entries["total"].delete(0, "end"); entries["total"].insert(0, v[4] or "")
        except Exception:
            pass

    def _add(self, name, entries, table, tree):
        try:
            if name == "clientes":
                n = entries["nombre"].get().strip()
                t = entries["teléfono"].get().strip()
                c = entries["correo"].get().strip()
                d = entries["dirección"].get().strip()
                if not n:
                    messagebox.showwarning("Validación", "Nombre requerido")
                    return
                self.db.ejecutar("INSERT INTO Clientes (nombre, telefono, correo, direccion) VALUES (%s,%s,%s,%s)", (n, t, c, d))
            elif name == "vehiculos":
                cid = entries["id cliente"].get().strip()
                m = entries["marca"].get().strip()
                mo = entries["modelo"].get().strip()
                a = entries["año"].get().strip() or None
                ma = entries["matrícula"].get().strip()
                s = entries["no. serie"].get().strip()
                if not cid or not m:
                    messagebox.showwarning("Validación", "Cliente y marca requeridos")
                    return
                self.db.ejecutar("INSERT INTO Vehiculos (cliente_id, marca, modelo, anio, matricula, numero_serie) VALUES (%s,%s,%s,%s,%s,%s)", (cid, m, mo, a, ma, s))
            elif name == "empleados":
                n = entries["nombre"].get().strip()
                p = entries["puesto"].get().strip()
                t = entries["teléfono"].get().strip()
                c = entries["correo"].get().strip()
                if not n:
                    messagebox.showwarning("Validación", "Nombre requerido")
                    return
                self.db.ejecutar("INSERT INTO Empleados (nombre, puesto, telefono, correo) VALUES (%s,%s,%s,%s)", (n, p, t, c))
            elif name == "servicios":
                n = entries["nombre servicio"].get().strip()
                d = entries["descripción"].get().strip()
                c = entries["costo"].get().strip() or "0"
                try:
                    cv = float(c)
                except:
                    messagebox.showwarning("Validación", "Costo inválido")
                    return
                if not n:
                    messagebox.showwarning("Validación", "Nombre requerido")
                    return
                self.db.ejecutar("INSERT INTO Servicios (nombre_servicio, descripcion, costo) VALUES (%s,%s,%s)", (n, d, cv))
            elif name == "partes":
                n = entries["nombre parte"].get().strip()
                d = entries["descripción"].get().strip()
                p = entries["precio"].get().strip() or "0"
                try:
                    pv = float(p)
                except:
                    messagebox.showwarning("Validación", "Precio inválido")
                    return
                if not n:
                    messagebox.showwarning("Validación", "Nombre requerido")
                    return
                self.db.ejecutar("INSERT INTO Partes (nombre_parte, descripcion, precio) VALUES (%s,%s,%s)", (n, d, pv))
            elif name == "proveedores":
                n = entries["nombre"].get().strip()
                t = entries["teléfono"].get().strip()
                c = entries["correo"].get().strip()
                d = entries["dirección"].get().strip()
                if not n:
                    messagebox.showwarning("Validación", "Nombre requerido")
                    return
                self.db.ejecutar("INSERT INTO Proveedores (nombre, telefono, correo, direccion) VALUES (%s,%s,%s,%s)", (n, t, c, d))
            elif name == "inventario":
                pid = entries["parte id"].get().strip()
                prov = entries["proveedor id"].get().strip() or None
                qty = entries["cantidad"].get().strip() or "0"
                try:
                    q = int(qty)
                except:
                    messagebox.showwarning("Validación", "Cantidad inválida")
                    return
                if not pid:
                    messagebox.showwarning("Validación", "Parte ID requerido")
                    return
                self.db.ejecutar("INSERT INTO Inventario (parte_id, proveedor_id, cantidad) VALUES (%s,%s,%s)", (pid, prov, q))
            elif name == "ordenes":
                vid = entries["vehículo id"].get().strip()
                eid = entries["empleado id"].get().strip()
                fecha = entries["fecha (yyyy-mm-dd)"].get().strip() or str(date.today())
                estado = entries["estado"].get().strip() or "Pendiente"
                total = entries["total"].get().strip() or "0"
                try:
                    tv = float(total)
                except:
                    messagebox.showwarning("Validación", "Total inválido")
                    return
                if not vid or not eid:
                    messagebox.showwarning("Validación", "Vehículo y empleado requeridos")
                    return
                self.db.ejecutar("INSERT INTO Ordenes (vehiculo_id, empleado_id, fecha_orden, estado, total) VALUES (%s,%s,%s,%s,%s)", (vid, eid, fecha, estado, tv))
            else:
                oid = entries["orden id"].get().strip()
                fecha = entries["fecha factura (yyyy-mm-dd)"].get().strip() or str(date.today())
                metodo = entries["metodo pago"].get().strip() or "Efectivo"
                total = entries["total"].get().strip() or "0"
                try:
                    tv = float(total)
                except:
                    messagebox.showwarning("Validación", "Total inválido")
                    return
                if not oid:
                    messagebox.showwarning("Validación", "Orden ID requerido")
                    return
                self.db.ejecutar("INSERT INTO Facturas (orden_id, fecha_factura, metodo_pago, total) VALUES (%s,%s,%s,%s)", (oid, fecha, metodo, tv))
            messagebox.showinfo("Éxito", "Registro agregado")
            self._load(table, tuple(), tree)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _update(self, name, entries, table, tree):
        try:
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Seleccionar", "Seleccione un registro")
                return
            v = tree.item(sel[0])["values"]
            rid = v[0]
            if name == "clientes":
                n = entries["nombre"].get().strip()
                t = entries["teléfono"].get().strip()
                c = entries["correo"].get().strip()
                d = entries["dirección"].get().strip()
                self.db.ejecutar("UPDATE Clientes SET nombre=%s, telefono=%s, correo=%s, direccion=%s WHERE cliente_id=%s", (n, t, c, d, rid))
            elif name == "vehiculos":
                cid = entries["id cliente"].get().strip()
                m = entries["marca"].get().strip()
                mo = entries["modelo"].get().strip()
                a = entries["año"].get().strip() or None
                ma = entries["matrícula"].get().strip()
                s = entries["no. serie"].get().strip()
                self.db.ejecutar("UPDATE Vehiculos SET cliente_id=%s, marca=%s, modelo=%s, anio=%s, matricula=%s, numero_serie=%s WHERE vehiculo_id=%s", (cid, m, mo, a, ma, s, rid))
            elif name == "empleados":
                n = entries["nombre"].get().strip()
                p = entries["puesto"].get().strip()
                t = entries["teléfono"].get().strip()
                c = entries["correo"].get().strip()
                self.db.ejecutar("UPDATE Empleados SET nombre=%s, puesto=%s, telefono=%s, correo=%s WHERE empleado_id=%s", (n, p, t, c, rid))
            elif name == "servicios":
                n = entries["nombre servicio"].get().strip()
                d = entries["descripción"].get().strip()
                c = entries["costo"].get().strip() or "0"
                try:
                    cv = float(c)
                except:
                    messagebox.showwarning("Validación", "Costo inválido")
                    return
                self.db.ejecutar("UPDATE Servicios SET nombre_servicio=%s, descripcion=%s, costo=%s WHERE servicio_id=%s", (n, d, cv, rid))
            elif name == "partes":
                n = entries["nombre parte"].get().strip()
                d = entries["descripción"].get().strip()
                p = entries["precio"].get().strip() or "0"
                try:
                    pv = float(p)
                except:
                    messagebox.showwarning("Validación", "Precio inválido")
                    return
                self.db.ejecutar("UPDATE Partes SET nombre_parte=%s, descripcion=%s, precio=%s WHERE parte_id=%s", (n, d, pv, rid))
            elif name == "proveedores":
                n = entries["nombre"].get().strip()
                t = entries["teléfono"].get().strip()
                c = entries["correo"].get().strip()
                d = entries["dirección"].get().strip()
                self.db.ejecutar("UPDATE Proveedores SET nombre=%s, telefono=%s, correo=%s, direccion=%s WHERE proveedor_id=%s", (n, t, c, d, rid))
            elif name == "inventario":
                pid = entries["parte id"].get().strip()
                prov = entries["proveedor id"].get().strip() or None
                qty = entries["cantidad"].get().strip() or "0"
                try:
                    q = int(qty)
                except:
                    messagebox.showwarning("Validación", "Cantidad inválida")
                    return
                self.db.ejecutar("UPDATE Inventario SET parte_id=%s, proveedor_id=%s, cantidad=%s WHERE inventario_id=%s", (pid, prov, q, rid))
            elif name == "ordenes":
                vid = entries["vehículo id"].get().strip()
                eid = entries["empleado id"].get().strip()
                fecha = entries["fecha (yyyy-mm-dd)"].get().strip() or str(date.today())
                estado = entries["estado"].get().strip() or "Pendiente"
                total = entries["total"].get().strip() or "0"
                try:
                    tv = float(total)
                except:
                    messagebox.showwarning("Validación", "Total inválido")
                    return
                self.db.ejecutar("UPDATE Ordenes SET vehiculo_id=%s, empleado_id=%s, fecha_orden=%s, estado=%s, total=%s WHERE orden_id=%s", (vid, eid, fecha, estado, tv, rid))
            else:
                oid = entries["orden id"].get().strip()
                fecha = entries["fecha factura (yyyy-mm-dd)"].get().strip() or str(date.today())
                metodo = entries["metodo pago"].get().strip() or "Efectivo"
                total = entries["total"].get().strip() or "0"
                try:
                    tv = float(total)
                except:
                    messagebox.showwarning("Validación", "Total inválido")
                    return
                self.db.ejecutar("UPDATE Facturas SET orden_id=%s, fecha_factura=%s, metodo_pago=%s, total=%s WHERE factura_id=%s", (oid, fecha, metodo, tv, rid))
            messagebox.showinfo("Éxito", "Registro actualizado")
            self._load(table, tuple(), tree)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _delete(self, name, table, tree):
        try:
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Seleccionar", "Seleccione un registro")
                return
            rid = tree.item(sel[0])["values"][0]
            if not messagebox.askyesno("Confirmar", "¿Eliminar registro?"):
                return
            if table == "Clientes":
                self.db.ejecutar("DELETE FROM Clientes WHERE cliente_id=%s", (rid,))
            elif table == "Vehiculos":
                self.db.ejecutar("DELETE FROM Vehiculos WHERE vehiculo_id=%s", (rid,))
            elif table == "Empleados":
                self.db.ejecutar("DELETE FROM Empleados WHERE empleado_id=%s", (rid,))
            elif table == "Servicios":
                self.db.ejecutar("DELETE FROM Servicios WHERE servicio_id=%s", (rid,))
            elif table == "Partes":
                self.db.ejecutar("DELETE FROM Partes WHERE parte_id=%s", (rid,))
            elif table == "Proveedores":
                self.db.ejecutar("DELETE FROM Proveedores WHERE proveedor_id=%s", (rid,))
            elif table == "Inventario":
                self.db.ejecutar("DELETE FROM Inventario WHERE inventario_id=%s", (rid,))
            elif table == "Ordenes":
                self.db.ejecutar("DELETE FROM Orden_Servicio WHERE orden_id=%s", (rid,))
                self.db.ejecutar("DELETE FROM Orden_Parte WHERE orden_id=%s", (rid,))
                self.db.ejecutar("DELETE FROM Facturas WHERE orden_id=%s", (rid,))
                self.db.ejecutar("DELETE FROM Ordenes WHERE orden_id=%s", (rid,))
            else:
                self.db.ejecutar("DELETE FROM Facturas WHERE factura_id=%s", (rid,))
            messagebox.showinfo("Éxito", "Registro eliminado")
            self._load(table, tuple(), tree)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _gestionar_orden(self, entries, tree):
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Seleccionar", "Seleccione una orden")
            return
        orden_id = tree.item(sel[0])["values"][0]
        top = tk.Toplevel(self.root)
        top.title(f"Orden #{orden_id}")
        top.geometry("900x520")
        top.configure(bg=self.green)
        left = tk.Frame(top, bg=self.green, padx=10, pady=10)
        left.pack(side="left", fill="y")
        right = tk.Frame(top, bg=self.green, padx=10, pady=10)
        right.pack(side="right", fill="both", expand=True)
        ttk.Label(left, text="Servicio (ID):").pack(pady=6)
        e_serv = ttk.Entry(left); e_serv.pack(pady=4)
        ttk.Label(left, text="Parte (ID):").pack(pady=6)
        e_part = ttk.Entry(left); e_part.pack(pady=4)
        ttk.Label(left, text="Cantidad:").pack(pady=6)
        e_qty = ttk.Entry(left); e_qty.insert(0, "1"); e_qty.pack(pady=4)
        def add_serv():
            sid = e_serv.get().strip()
            if not sid:
                messagebox.showwarning("Validación", "ID servicio requerido")
                return
            self.db.ejecutar("INSERT INTO Orden_Servicio (orden_id, servicio_id) VALUES (%s,%s)", (orden_id, sid))
            messagebox.showinfo("Listo", "Servicio añadido")
            cargar()
        def add_part():
            pid = e_part.get().strip()
            qty = e_qty.get().strip() or "1"
            try:
                q = int(qty)
            except:
                messagebox.showwarning("Validación", "Cantidad inválida")
                return
            if not pid:
                messagebox.showwarning("Validación", "ID parte requerido")
                return
            self.db.ejecutar("INSERT INTO Orden_Parte (orden_id, parte_id, cantidad) VALUES (%s,%s,%s)", (orden_id, pid, q))
            inv = self.db.consultar("SELECT inventario_id, cantidad FROM Inventario WHERE parte_id=%s", (pid,))
            if inv:
                inv_id = inv[0]["inventario_id"]
                inv_qty = inv[0]["cantidad"]
                new_q = max(0, inv_qty - q)
                self.db.ejecutar("UPDATE Inventario SET cantidad=%s WHERE inventario_id=%s", (new_q, inv_id))
            messagebox.showinfo("Listo", "Parte añadida")
            cargar()
        ttk.Button(left, text="Añadir servicio", command=add_serv).pack(pady=6)
        ttk.Button(left, text="Añadir parte", command=add_part).pack(pady=6)
        ttk.Button(left, text="Cerrar", command=top.destroy).pack(pady=20)
        ttk.Label(right, text="Servicios en la orden:").pack(anchor="w")
        tree_s = ttk.Treeview(right, columns=("id", "nombre", "costo"), show="headings", height=6)
        for c, h in zip(("id", "nombre", "costo"), ("ID", "Nombre", "Costo")):
            tree_s.heading(c, text=h); tree_s.column(c, width=120)
        tree_s.pack(fill="x", pady=6)
        ttk.Label(right, text="Partes en la orden:").pack(anchor="w", pady=(8, 0))
        tree_p = ttk.Treeview(right, columns=("id", "nombre", "cantidad", "precio"), show="headings", height=6)
        for c, h in zip(("id", "nombre", "cantidad", "precio"), ("ID", "Nombre", "Cantidad", "Precio")):
            tree_p.heading(c, text=h); tree_p.column(c, width=120)
        tree_p.pack(fill="x", pady=6)
        def cargar():
            for i in tree_s.get_children(): tree_s.delete(i)
            for i in tree_p.get_children(): tree_p.delete(i)
            servs = self.db.consultar("SELECT s.servicio_id, s.nombre_servicio, s.costo FROM Servicios s JOIN Orden_Servicio os ON s.servicio_id=os.servicio_id WHERE os.orden_id=%s", (orden_id,))
            for s in servs:
                tree_s.insert("", "end", values=(s["servicio_id"], s["nombre_servicio"], str(s["costo"])))
            parts = self.db.consultar("SELECT p.parte_id, p.nombre_parte, op.cantidad, p.precio FROM Partes p JOIN Orden_Parte op ON p.parte_id=op.parte_id WHERE op.orden_id=%s", (orden_id,))
            for p in parts:
                tree_p.insert("", "end", values=(p["parte_id"], p["nombre_parte"], p["cantidad"], str(p["precio"])))
            total = 0.0
            for s in servs:
                total += float(s["costo"])
            for p in parts:
                total += float(p["precio"]) * int(p["cantidad"])
            self.db.ejecutar("UPDATE Ordenes SET total=%s WHERE orden_id=%s", (total, orden_id))
        cargar()

if __name__ == "__main__":
    DB = {"host": "localhost", "port": 3306, "user": "root", "password": "12345", "database": "Taller_Mecanico"}
    db = ConexionBD(host=DB["host"], port=DB["port"], user=DB["user"], password=DB["password"], database=DB["database"])
    if not db.conectar():
        raise SystemExit(1)
    root = tk.Tk()
    app = TallerApp(root, db)
    def cerrar():
        db.cerrar()
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", cerrar)
    root.mainloop()