import tkinter as tk
from tkinter import ttk, messagebox, font
import mysql.connector
from mysql.connector import Error
from datetime import date, datetime
import math
import hashlib
import re
import os

try:
    from PIL import Image, ImageDraw, ImageFont, ImageTk
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

class RoundedButton(tk.Canvas):
    def __init__(self, master, text, command=None, width=160, height=42, radius=12, bg="#2aa878", fg="white", hover_bg=None, font_=("Helvetica", 10, "bold")):
        try:
            master_bg = master.cget("bg")
        except:
            master_bg = "#ffffff"
        super().__init__(master, width=width, height=height, bg=master_bg, highlightthickness=0)
        self._width_val = width
        self._height_val = height
        self._radius_val = radius
        self._text = text
        self._cmd = command
        self._bg = bg
        self._fg = fg
        self._hover_bg = hover_bg or self._shade_color(bg, -12)
        self._font = font_
        self._locked = False
        self._draw(normal=True)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.tag_bind("txt", "<Button-1>", self._on_click)
        self.tag_bind("rect", "<Button-1>", self._on_click)

    def _draw(self, normal=True):
        self.delete("all")
        bg = self._bg if normal else self._hover_bg
        w, h, r = self._width_val, self._height_val, self._radius_val
        self.create_arc((0, 0, r*2, r*2), start=90, extent=90, fill=bg, outline=bg, tags=("rect",))
        self.create_arc((w-r*2, 0, w, r*2), start=0, extent=90, fill=bg, outline=bg, tags=("rect",))
        self.create_arc((0, h-r*2, r*2, h), start=180, extent=90, fill=bg, outline=bg, tags=("rect",))
        self.create_arc((w-r*2, h-r*2, w, h), start=270, extent=90, fill=bg, outline=bg, tags=("rect",))
        self.create_rectangle((r, 0, w-r, h), fill=bg, outline=bg, tags=("rect",))
        self.create_rectangle((0, r, w, h-r), fill=bg, outline=bg, tags=("rect",))
        self.create_text(w/2, h/2, text=self._text, fill=self._fg, font=self._font, tags=("txt",))

    def _on_enter(self, _ev=None):
        self._draw(normal=False)

    def _on_leave(self, _ev=None):
        self._draw(normal=True)

    def _on_click(self, _ev=None):
        if self._locked:
            return
        self._locked = True
        try:
            if callable(self._cmd):
                try:
                    self._cmd()
                except Exception as e:
                    messagebox.showerror("Error", str(e))
        finally:
            self.after(80, self._unlock)

    def _unlock(self):
        self._locked = False

    @staticmethod
    def _shade_color(hex_color, percent):
        hex_color = hex_color.lstrip("#")
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        def clamp(v): return max(0, min(255, int(v)))
        r = clamp(r + r * percent // 100)
        g = clamp(g + g * percent // 100)
        b = clamp(b + b * percent // 100)
        return f"#{r:02x}{g:02x}{b:02x}"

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
        self.root.title("Taller Mecánico — Sistema")
        self.root.geometry("1200x760")
        self.root.minsize(1000, 650)
        self.bg = "#f4f6f8"
        self.card = "#ffffff"
        self.primary = "#136f63"
        self.accent = "#2aa878"
        self.muted = "#6b7280"
        self.root.configure(bg=self.bg)
        self.font_title = ("Helvetica", 18, "bold")
        self.font_normal = ("Helvetica", 11)
        self.font_btn = ("Helvetica", 10, "bold")
        self.gear_angle = 0
        self.gear_running = False
        self.table_panel_visible = False
        self.table_widgets = {}
        self.email_re = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w+$")
        self._build_welcome_screen()

    def _is_valid_email(self, s):
        return bool(self.email_re.match(s or ""))
    def _is_digits(self, s, exact_len=None, min_len=1, max_len=None):
        if not s:
            return False
        if not s.isdigit(): return False
        if exact_len and len(s) != exact_len: return False
        if min_len and len(s) < min_len: return False
        if max_len and len(s) > max_len: return False
        return True
    def _is_float(self, s):
        try:
            float(s)
            return True
        except:
            return False
    def _is_valid_date(self, s):
        try:
            datetime.strptime(s, "%Y-%m-%d")
            return True
        except:
            return False

    def _clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def _build_welcome_screen(self):
        self._clear()
        container = tk.Frame(self.root, bg=self.bg)
        container.pack(fill="both", expand=True, padx=28, pady=28)
        card = tk.Frame(container, bg=self.card, bd=0)
        card.place(relx=0.5, rely=0.5, anchor="center", width=820, height=460)
        left = tk.Frame(card, bg=self.card)
        left.place(x=20, y=20, width=420, height=420)
        self._welcome_canvas = tk.Canvas(left, width=220, height=220, bg=self.card, highlightthickness=0)
        self._welcome_canvas.pack(pady=(8,16))
        self._draw_gear_on_canvas(self._welcome_canvas, 110, 110, 80, 12)
        tk.Label(left, text="Taller Mecánico — Sistema", bg=self.card, fg=self.primary, font=self.font_title).pack(anchor="w", padx=6)
        tk.Label(left, text="Gestión de clientes, órdenes, inventario y facturas", bg=self.card, fg=self.muted, font=self.font_normal, wraplength=380, justify="left").pack(anchor="w", padx=6, pady=(6,12))
        right = tk.Frame(card, bg=self.card)
        right.place(x=460, y=20, width=340, height=420)
        tk.Label(right, text="Bienvenido", bg=self.card, fg="#222", font=("Helvetica", 16, "bold")).pack(anchor="w", pady=(6,4), padx=8)
        tk.Label(right, text="Pulsa INICIAR para entrar al panel o SALIR para cerrar la aplicación.", bg=self.card, fg=self.muted, font=self.font_normal, wraplength=320, justify="left").pack(anchor="w", padx=8, pady=12)
        btn_frame = tk.Frame(right, bg=self.card)
        btn_frame.pack(anchor="center", pady=12)
        start_btn = RoundedButton(btn_frame, "INICIAR", command=self._show_login_in_card, width=220, height=48, bg=self.primary, fg="white", radius=12, font_=self.font_btn)
        start_btn.pack(pady=(4, 8))
        exit_btn = RoundedButton(btn_frame, "SALIR", command=self._on_exit, width=160, height=44, bg="#e05656", fg="white", radius=12, font_=("Helvetica", 10, "bold"))
        exit_btn.pack(pady=(4, 4))
        tk.Label(card, text="UNACH — Facultad C-1", bg=self.card, fg=self.muted, font=("Helvetica", 9)).place(x=18, y=398)

    def _draw_gear_on_canvas(self, canv, cx, cy, r, teeth):
        canv.delete("all")
        canv.create_oval(cx-r, cy-r, cx+r, cy+r, fill=self.accent, outline=self.primary, width=2)
        for i in range(teeth):
            ang = 2 * math.pi * i / teeth
            x1 = cx + (r+6) * math.cos(ang)
            y1 = cy + (r+6) * math.sin(ang)
            x2 = cx + (r+18) * math.cos(ang)
            y2 = cy + (r+18) * math.sin(ang)
            canv.create_line(x1, y1, x2, y2, fill=self.primary, width=4)
        canv.create_oval(cx-12, cy-12, cx+12, cy+12, fill=self.primary, outline=self.primary)

    def _show_login_in_card(self):
        self._clear()
        container = tk.Frame(self.root, bg=self.bg)
        container.pack(fill="both", expand=True, padx=28, pady=28)
        card = tk.Frame(container, bg=self.card)
        card.place(relx=0.5, rely=0.5, anchor="center", width=620, height=420)
        left = tk.Frame(card, bg=self.card)
        left.place(x=20, y=20, width=260, height=380)
        canv = tk.Canvas(left, width=220, height=220, bg=self.card, highlightthickness=0)
        canv.pack(pady=(6,8))
        self._draw_gear_on_canvas(canv, 110, 110, 80, 12)
        tk.Label(left, text="Taller Mecánico", bg=self.card, fg=self.primary, font=self.font_title).pack(anchor="w", padx=6)
        right = tk.Frame(card, bg=self.card)
        right.place(x=300, y=20, width=300, height=380)
        tab = ttk.Notebook(right)
        tab.pack(fill="both", expand=True, padx=8, pady=8)
        f_login = tk.Frame(tab, bg=self.card)
        tab.add(f_login, text="Iniciar sesión")
        tk.Label(f_login, text="Correo:", bg=self.card).pack(anchor="w", padx=12, pady=(12,2))
        e_login_user = ttk.Entry(f_login); e_login_user.pack(fill="x", padx=12)
        tk.Label(f_login, text="Contraseña (solo números):", bg=self.card).pack(anchor="w", padx=12, pady=(8,2))
        e_login_pass = ttk.Entry(f_login, show="*"); e_login_pass.pack(fill="x", padx=12)
        def do_login():
            correo = e_login_user.get().strip().lower()
            pwd = e_login_pass.get().strip()
            if not correo or not pwd:
                messagebox.showwarning("Validación","Ingresa correo y contraseña"); return
            if not self._is_valid_email(correo):
                messagebox.showwarning("Validación","Correo inválido"); return
            if not pwd.isdigit():
                messagebox.showwarning("Validación","La contraseña debe contener solo números"); return
            hashed = hashlib.sha256(pwd.encode("utf-8")).hexdigest()
            rows = self.db.consultar("SELECT usuario_id FROM Usuarios WHERE correo=%s AND password_hash=%s", (correo, hashed))
            if rows:
                self._open_main_layout()
            else:
                messagebox.showerror("Acceso denegado", "Usuario o contraseña incorrectos")
        RoundedButton(f_login, "Entrar", command=do_login, width=160, height=40, bg=self.primary, fg="white", radius=10).pack(pady=12)
        f_reg = tk.Frame(tab, bg=self.card)
        tab.add(f_reg, text="Crear usuario")
        tk.Label(f_reg, text="Correo electrónico:", bg=self.card).pack(anchor="w", padx=12, pady=(12,2))
        e_reg_email = ttk.Entry(f_reg); e_reg_email.pack(fill="x", padx=12)
        tk.Label(f_reg, text="Nombre:", bg=self.card).pack(anchor="w", padx=12, pady=(8,2))
        e_reg_name = ttk.Entry(f_reg); e_reg_name.pack(fill="x", padx=12)
        tk.Label(f_reg, text="Apellidos:", bg=self.card).pack(anchor="w", padx=12, pady=(8,2))
        e_reg_last = ttk.Entry(f_reg); e_reg_last.pack(fill="x", padx=12)
        tk.Label(f_reg, text="Contraseña (solo números):", bg=self.card).pack(anchor="w", padx=12, pady=(8,2))
        e_reg_pass = ttk.Entry(f_reg, show="*"); e_reg_pass.pack(fill="x", padx=12)
        def do_register():
            correo = e_reg_email.get().strip().lower()
            nombre = e_reg_name.get().strip()
            apellidos = e_reg_last.get().strip()
            pwd = e_reg_pass.get().strip()
            if not correo or not nombre or not apellidos or not pwd:
                messagebox.showwarning("Validación", "Llena todos los campos"); return
            if not self._is_valid_email(correo):
                messagebox.showwarning("Validación","Correo inválido"); return
            if not pwd.isdigit():
                messagebox.showwarning("Validación", "La contraseña debe contener solo números"); return
            exists = self.db.consultar("SELECT usuario_id FROM Usuarios WHERE correo=%s", (correo,))
            if exists:
                messagebox.showwarning("Registro", "Ya existe una cuenta con ese correo"); return
            hashed = hashlib.sha256(pwd.encode("utf-8")).hexdigest()
            ok = self.db.ejecutar("INSERT INTO Usuarios (correo, nombre, apellidos, password_hash) VALUES (%s,%s,%s,%s)", (correo, nombre, apellidos, hashed))
            if ok:
                messagebox.showinfo("Registro", "Cuenta creada correctamente. Ya puedes iniciar sesión.")
                e_reg_email.delete(0,"end"); e_reg_name.delete(0,"end"); e_reg_last.delete(0,"end"); e_reg_pass.delete(0,"end")
                tab.select(0)
            else:
                messagebox.showerror("Error", "No se pudo crear la cuenta")
        RoundedButton(f_reg, "Crear cuenta", command=do_register, width=160, height=40, bg=self.accent, fg="white", radius=10).pack(pady=12)

    def _open_main_layout(self):
        self._clear()
        header = tk.Frame(self.root, bg=self.primary, height=68)
        header.pack(fill="x", side="top"); header.pack_propagate(False)
        tk.Label(header, text="Taller Mecánico — Administración", bg=self.primary, fg="white", font=self.font_title).pack(side="left", padx=18)
        hb = tk.Frame(header, bg=self.primary); hb.pack(side="right", padx=14)
        RoundedButton(hb, "Ayuda", command=self._show_help, width=90, height=34, bg=self.card, fg=self.primary, radius=10, font_=("Helvetica", 9, "bold")).pack(side="left", padx=6)
        RoundedButton(hb, "Cerrar", command=self._on_exit, width=90, height=34, bg="#ef6b6b", fg="white", radius=10, font_=("Helvetica", 9, "bold")).pack(side="left", padx=6)
        main = tk.Frame(self.root, bg=self.bg); main.pack(fill="both", expand=True, padx=18, pady=18)
        sidebar = tk.Frame(main, bg=self.card, width=220); sidebar.pack(side="left", fill="y"); sidebar.pack_propagate(False)
        tk.Label(sidebar, text="Taller C-1", bg=self.card, fg=self.primary, font=("Helvetica", 16, "bold")).pack(anchor="w", padx=18, pady=(12,2))
        tk.Label(sidebar, text="Panel administrativo", bg=self.card, fg=self.muted, font=self.font_normal).pack(anchor="w", padx=18)
        menu_frame = tk.Frame(sidebar, bg=self.card); menu_frame.pack(fill="both", expand=True, padx=18, pady=12)
        def mkrb(text, cmd):
            rb = RoundedButton(menu_frame, text, command=cmd, width=180, height=40, bg=self.primary, fg="white", radius=10, font_=self.font_btn)
            rb.pack(pady=6); return rb
        mkrb("Clientes", lambda: self._seccion("clientes"))
        mkrb("Vehículos", lambda: self._seccion("vehiculos"))
        mkrb("Empleados", lambda: self._seccion("empleados"))
        mkrb("Servicios", lambda: self._seccion("servicios"))
        mkrb("Partes", lambda: self._seccion("partes"))
        mkrb("Proveedores", lambda: self._seccion("proveedores"))
        mkrb("Inventario", lambda: self._seccion("inventario"))
        mkrb("Órdenes", lambda: self._seccion("ordenes"))
        mkrb("Facturas", lambda: self._seccion("facturas"))
        tk.Label(sidebar, text="Usuario: (logueado)", bg=self.card, fg=self.muted, font=("Helvetica", 10)).pack(side="bottom", anchor="w", padx=18, pady=12)
        self.content_panel = tk.Frame(main, bg=self.card); self.content_panel.pack(side="left", fill="both", expand=True, padx=(12,0))
        self.table_container = tk.Frame(main, bg=self.card, width=540)
        self.table_container.pack_propagate(False)
        self.clock_label = tk.Label(self.root, text="", bg=self.bg, fg=self.muted, font=("Helvetica", 9))
        self.clock_label.place(relx=0.95, rely=0.96, anchor="se")
        self._update_clock()
        self._show_welcome_inside()

    def _update_clock(self):
        now = datetime.now().strftime("%H:%M:%S")
        self.clock_label.config(text=now)
        self.root.after(1000, self._update_clock)

    def _show_welcome_inside(self):
        for w in self.content_panel.winfo_children():
            w.destroy()
        tk.Label(self.content_panel, text="Bienvenido al sistema del Taller", bg=self.card, fg="#222", font=("Helvetica", 18, "bold")).pack(anchor="nw", pady=(12,8), padx=14)
        tk.Label(self.content_panel, text="Use el menú de la izquierda para navegar entre las secciones.", bg=self.card, fg=self.muted, font=self.font_normal, wraplength=820, justify="left").pack(anchor="nw", padx=14)

    def _show_help(self):
        messagebox.showinfo("Ayuda", "Panel administrativo.\nHaz clic en las secciones desde la izquierda.")

    def _on_exit(self):
        try:
            self.db.cerrar()
        finally:
            self.root.destroy()

    def _seccion(self, name):
        for w in self.content_panel.winfo_children():
            w.destroy()
        title_text = {"clientes":"Clientes","vehiculos":"Vehículos","empleados":"Empleados","servicios":"Servicios","partes":"Partes","proveedores":"Proveedores","inventario":"Inventario","ordenes":"Órdenes","facturas":"Facturas"}.get(name, name.capitalize())
        header = tk.Frame(self.content_panel, bg=self.card); header.pack(fill="x", pady=(10,8), padx=12)
        tk.Label(header, text=title_text, bg=self.card, fg="#222", font=("Helvetica", 16, "bold")).pack(side="left")
        RoundedButton(header, "Volver", command=self._show_welcome_inside, width=110, height=34, bg="#f3f4f6", fg=self.primary, radius=8, font_=("Helvetica", 10, "bold")).pack(side="right")
        split = tk.Frame(self.content_panel, bg=self.card); split.pack(fill="both", expand=True, padx=12, pady=6)
        left = tk.Frame(split, bg=self.card, width=380); left.pack(side="left", fill="y", padx=(0,12)); left.pack_propagate(False)
        right = tk.Frame(split, bg=self.card); right.pack(side="left", fill="both", expand=True)
        if name == "clientes":
            fields = ["Nombre", "Teléfono", "Correo", "Dirección"]; table = "Clientes"
        elif name == "vehiculos":
            fields = ["ID Cliente", "Marca", "Modelo", "Año", "Matrícula", "No. Serie"]; table = "Vehiculos"
        elif name == "empleados":
            fields = ["Nombre", "Puesto", "Teléfono", "Correo"]; table = "Empleados"
        elif name == "servicios":
            fields = ["Nombre servicio", "Descripción", "Costo"]; table = "Servicios"
        elif name == "partes":
            fields = ["Nombre parte", "Descripción", "Precio"]; table = "Partes"
        elif name == "proveedores":
            fields = ["Nombre", "Teléfono", "Correo", "Dirección"]; table = "Proveedores"
        elif name == "inventario":
            fields = ["Parte ID", "Proveedor ID", "Cantidad"]; table = "Inventario"
        elif name == "ordenes":
            fields = ["Vehículo ID", "Empleado ID", "Fecha (YYYY-MM-DD)", "Estado", "Total"]; table = "Ordenes"
        else:
            fields = ["Orden ID", "Fecha factura (YYYY-MM-DD)", "Metodo pago", "Total"]; table = "Facturas"
        form_card = tk.Frame(left, bg=self.card); form_card.pack(fill="both", expand=True, padx=6, pady=6)
        entries = {}
        def make_combobox(key, sql_query, value_field="id", display_field="display"):
            values = []
            rows = self.db.consultar(sql_query)
            for r in rows:
                if value_field in r:
                    display = r.get(display_field) if display_field in r else str(r.get(value_field))
                    values.append((r.get(value_field), display))
            cb = ttk.Combobox(form_card, state="readonly")
            if values:
                cb['values'] = [f"{v[0]} - {v[1]}" for v in values]
                cb._mapping = {f"{v[0]} - {v[1]}": v[0] for v in values}
                cb.current(0)
                cb.config(state="readonly")
            else:
                cb['values'] = []
                cb._mapping = {}
                cb.set("")
                cb.config(state="disabled")
            return cb

        for f in fields:
            tk.Label(form_card, text=f, bg=self.card, fg="#333").pack(fill="x", pady=(10,2))
            key = f.lower()
            if name == "inventario" and f in ("Parte ID", "Proveedor ID"):
                if f == "Parte ID":
                    cb = make_combobox(key, "SELECT parte_id as id, nombre_parte as display FROM Partes")
                else:
                    cb = make_combobox(key, "SELECT proveedor_id as id, nombre as display FROM Proveedores")
                cb.pack(fill="x", pady=(0,4))
                entries[key] = cb
            elif name == "ordenes" and f in ("Vehículo ID", "Empleado ID"):
                if f == "Vehículo ID":
                    cb = make_combobox(key, "SELECT vehiculo_id as id, CONCAT('V',vehiculo_id,' ',marca,' ',modelo) as display FROM Vehiculos")
                else:
                    cb = make_combobox(key, "SELECT empleado_id as id, nombre as display FROM Empleados")
                cb.pack(fill="x", pady=(0,4))
                entries[key] = cb
            elif name == "facturas" and f == "Orden ID":
                cb = make_combobox(key, "SELECT orden_id as id, CONCAT('Orden #',orden_id,' - ',fecha_orden) as display FROM Ordenes")
                cb.pack(fill="x", pady=(0,4))
                entries[key] = cb
            else:
                ent = ttk.Entry(form_card)
                ent.pack(fill="x", pady=(0,4))
                entries[key] = ent

        actions = tk.Frame(form_card, bg=self.card); actions.pack(pady=8, anchor="w")
        RoundedButton(actions, "Agregar", command=lambda: self._add(name, entries, table, None), width=120, height=38, bg=self.primary, fg="white", radius=10, font_=self.font_btn).pack(side="left", padx=6)
        RoundedButton(actions, "Actualizar", command=lambda: self._update(name, entries, table, None), width=120, height=38, bg=self.accent, fg="white", radius=10, font_=self.font_btn).pack(side="left", padx=6)
        RoundedButton(actions, "Eliminar", command=lambda: self._delete(name, table, None), width=120, height=38, bg="#e05656", fg="white", radius=10, font_=self.font_btn).pack(side="left", padx=6)

        ttk.Separator(form_card, orient="horizontal").pack(fill="x", pady=10)
        search_frame = tk.Frame(form_card, bg=self.card); search_frame.pack(fill="x", pady=(6,8))
        search_label = {"clientes":"Buscar por correo","vehiculos":"Buscar por matrícula","empleados":"Buscar por correo","servicios":"Buscar por nombre de servicio","partes":"Buscar por nombre de parte","proveedores":"Buscar por correo","inventario":"Buscar por inventario id","ordenes":"Buscar por orden id","facturas":"Buscar por fecha"}.get(name,"Buscar")
        tk.Label(search_frame, text=search_label, bg=self.card, fg="#333").pack(anchor="w")
        search_entry = ttk.Entry(search_frame); search_entry.pack(side="left", fill="x", expand=True, pady=(6,4))
        def do_search():
            q = search_entry.get().strip()
            self._open_table_panel(table, None, name, filter_value=q)
        RoundedButton(search_frame, "Buscar", command=do_search, width=100, height=30, bg=self.accent, fg="white", radius=8, font_=self.font_btn).pack(side="left", padx=6)
        RoundedButton(form_card, "Mostrar registros", command=lambda: self._open_table_panel(table, None, name), width=220, height=36, bg="#f3f4f6", fg=self.primary, radius=8, font_=self.font_btn).pack()

        if name == "facturas":
            bottom_right = tk.Frame(right, bg=self.card)
            bottom_right.pack(side="bottom", fill="x", padx=12, pady=8)
            RoundedButton(bottom_right, "Generar factura", command=lambda: self._generar_factura(entries), width=220, height=40, bg="#2563eb", fg="white", radius=10, font_=self.font_btn).pack(side="left", pady=(6,0), padx=(0,6))
            RoundedButton(bottom_right, "Elegir factura", command=self._elegir_factura, width=140, height=40, bg="#2563eb", fg="white", radius=10, font_=self.font_btn).pack(side="left", pady=(6,0))

    def _open_table_panel(self, table, cols, name, filter_value=None):
        for w in self.table_container.winfo_children():
            w.destroy()
        header = tk.Frame(self.table_container, bg=self.card)
        header.pack(fill="x", pady=(8,6), padx=8)
        tk.Label(header, text="Registros", bg=self.card, fg="#222", font=("Helvetica", 12, "bold")).pack(side="left")
        close_btn = tk.Button(header, text="X", command=self._close_table_panel, relief="flat", bg=self.card, fg="#aa0000")
        close_btn.pack(side="right")
        table_frame = tk.Frame(self.table_container, bg=self.card)
        table_frame.pack(fill="both", expand=True, padx=8, pady=6)
        all_cols = {
            "Clientes":("cliente_id","nombre","telefono","correo","direccion"),
            "Vehiculos":("vehiculo_id","cliente_id","marca","modelo","anio","matricula","numero_serie"),
            "Empleados":("empleado_id","nombre","puesto","telefono","correo"),
            "Servicios":("servicio_id","nombre_servicio","descripcion","costo"),
            "Partes":("parte_id","nombre_parte","descripcion","precio"),
            "Proveedores":("proveedor_id","nombre","telefono","correo","direccion"),
            "Inventario":("inventario_id","parte_id","proveedor_id","cantidad"),
            "Ordenes":("orden_id","vehiculo_id","empleado_id","fecha_orden","estado","total"),
            "Facturas":("factura_id","orden_id","fecha_factura","metodo_pago","total")
        }
        cols = cols or all_cols.get(table, ("id",))
        tree = ttk.Treeview(table_frame, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c.capitalize()); tree.column(c, width=120 if c.endswith("_id") else 160, anchor="w")
        tree.pack(fill="both", expand=True, side="left")
        sb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview); tree.configure(yscroll=sb.set); sb.pack(side="right", fill="y")
        tree.bind("<<TreeviewSelect>>", lambda e: None)
        self.table_widgets['tree'] = tree
        self.table_widgets['table'] = table
        self.table_widgets['cols'] = cols
        self.table_container.pack(side="left", fill="y")
        self.table_panel_visible = True
        if filter_value:
            self._load_filtered(table, cols, tree, name, filter_value)
        else:
            self._load(table, cols, tree)

    def _close_table_panel(self):
        self.table_container.pack_forget()
        self.table_panel_visible = False

    def _filter_sql_for(self, name, value):
        if not value:
            return None, None
        if name == "clientes":
            return "WHERE correo LIKE %s", (f"%{value}%",)
        if name == "vehiculos":
            return "WHERE matricula LIKE %s", (f"%{value}%",)
        if name == "empleados":
            return "WHERE correo LIKE %s", (f"%{value}%",)
        if name == "servicios":
            return "WHERE nombre_servicio LIKE %s", (f"%{value}%",)
        if name == "partes":
            return "WHERE nombre_parte LIKE %s", (f"%{value}%",)
        if name == "proveedores":
            return "WHERE correo LIKE %s", (f"%{value}%",)
        if name == "inventario":
            return "WHERE inventario_id = %s", (value,)
        if name == "ordenes":
            return "WHERE orden_id = %s", (value,)
        if name == "facturas":
            return "WHERE fecha_factura = %s", (value,)
        return None, None

    def _load_filtered(self, table, cols, tree, name, value):
        base = self._sql(table)
        where, params = self._filter_sql_for(name, value)
        if where:
            sql = base + " " + where
            rows = self.db.consultar(sql, params)
        else:
            rows = self.db.consultar(base)
        for i in tree.get_children():
            tree.delete(i)
        for idx, r in enumerate(rows):
            vals = self._row_values_for_table(table, r)
            tag = "even" if idx % 2 == 0 else "odd"
            tree.insert("", "end", values=vals, tags=(tag,))
        try:
            tree.tag_configure("even", background="#ffffff")
            tree.tag_configure("odd", background="#f7fafc")
        except:
            pass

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

    def _row_values_for_table(self, table, r):
        if table == "Clientes":
            return (r.get("cliente_id"), r.get("nombre"), r.get("telefono"), r.get("correo"), r.get("direccion"))
        if table == "Vehiculos":
            return (r.get("vehiculo_id"), r.get("cliente_id"), r.get("marca"), r.get("modelo"), r.get("anio"), r.get("matricula"), r.get("numero_serie"))
        if table == "Empleados":
            return (r.get("empleado_id"), r.get("nombre"), r.get("puesto"), r.get("telefono"), r.get("correo"))
        if table == "Servicios":
            return (r.get("servicio_id"), r.get("nombre_servicio"), r.get("descripcion"), str(r.get("costo")))
        if table == "Partes":
            return (r.get("parte_id"), r.get("nombre_parte"), r.get("descripcion"), str(r.get("precio")))
        if table == "Proveedores":
            return (r.get("proveedor_id"), r.get("nombre"), r.get("telefono"), r.get("correo"), r.get("direccion"))
        if table == "Inventario":
            return (r.get("inventario_id"), r.get("parte_id"), r.get("proveedor_id"), r.get("cantidad"))
        if table == "Ordenes":
            return (r.get("orden_id"), r.get("vehiculo_id"), r.get("empleado_id"), str(r.get("fecha_orden")), r.get("estado"), str(r.get("total")))
        return (r.get("factura_id"), r.get("orden_id"), str(r.get("fecha_factura")), r.get("metodo_pago"), str(r.get("total")))

    def _load(self, table, cols, tree):
        for i in tree.get_children():
            tree.delete(i)
        rows = self.db.consultar(self._sql(table))
        for idx, r in enumerate(rows):
            vals = self._row_values_for_table(table, r)
            tag = "even" if idx % 2 == 0 else "odd"
            tree.insert("", "end", values=vals, tags=(tag,))
        try:
            tree.tag_configure("even", background="#ffffff")
            tree.tag_configure("odd", background="#f7fafc")
        except:
            pass

    def _get_table_tree(self):
        return self.table_widgets.get('tree')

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
                entries["cantidad"].delete(0, "end"); entries["cantidad"].insert(0, v[3] or "")
            elif name == "ordenes":
                entries["fecha (yyyy-mm-dd)"].delete(0, "end"); entries["fecha (yyyy-mm-dd)"].insert(0, v[3] or "")
                entries["estado"].delete(0, "end"); entries["estado"].insert(0, v[4] or "")
                entries["total"].delete(0, "end"); entries["total"].insert(0, v[5] or "")
            else:
                entries["fecha factura (yyyy-mm-dd)"].delete(0, "end"); entries["fecha factura (yyyy-mm-dd)"].insert(0, v[2] or "")
                entries["metodo pago"].delete(0, "end"); entries["metodo pago"].insert(0, v[3] or "")
                entries["total"].delete(0, "end"); entries["total"].insert(0, v[4] or "")
        except Exception:
            pass

    def _add(self, name, entries, table, tree):
        try:
            if name == "clientes":
                n = entries["nombre"].get().strip(); t = entries["teléfono"].get().strip(); c = entries["correo"].get().strip(); d = entries["dirección"].get().strip()
                if not n:
                    messagebox.showwarning("Validación","Nombre requerido"); return
                if not self._is_digits(t, exact_len=10):
                    messagebox.showwarning("Validación","Teléfono inválido: 10 dígitos requeridos"); return
                if not self._is_valid_email(c):
                    messagebox.showwarning("Validación","Correo inválido"); return
                self.db.ejecutar("INSERT INTO Clientes (nombre, telefono, correo, direccion) VALUES (%s,%s,%s,%s)", (n, t, c, d))
            elif name == "vehiculos":
                cid = entries["id cliente"].get().strip(); m = entries["marca"].get().strip(); mo = entries["modelo"].get().strip(); a = entries["año"].get().strip() or None; ma = entries["matrícula"].get().strip(); s = entries["no. serie"].get().strip()
                if not cid or not m:
                    messagebox.showwarning("Validación","Cliente y marca requeridos"); return
                if a and not self._is_digits(a, min_len=2, max_len=4):
                    messagebox.showwarning("Validación","Año inválido"); return
                self.db.ejecutar("INSERT INTO Vehiculos (cliente_id, marca, modelo, anio, matricula, numero_serie) VALUES (%s,%s,%s,%s,%s,%s)", (cid, m, mo, a, ma, s))
            elif name == "empleados":
                n = entries["nombre"].get().strip(); p = entries["puesto"].get().strip(); t = entries["teléfono"].get().strip(); c = entries["correo"].get().strip()
                if not n:
                    messagebox.showwarning("Validación","Nombre requerido"); return
                if not self._is_digits(t, exact_len=10):
                    messagebox.showwarning("Validación","Teléfono inválido: 10 dígitos requeridos"); return
                if not self._is_valid_email(c):
                    messagebox.showwarning("Validación","Correo inválido"); return
                self.db.ejecutar("INSERT INTO Empleados (nombre, puesto, telefono, correo) VALUES (%s,%s,%s,%s)", (n, p, t, c))
            elif name == "servicios":
                n = entries["nombre servicio"].get().strip(); d = entries["descripción"].get().strip(); c = entries["costo"].get().strip() or "0"
                if not n:
                    messagebox.showwarning("Validación","Nombre requerido"); return
                if not self._is_float(c):
                    messagebox.showwarning("Validación","Costo inválido"); return
                cv = float(c)
                self.db.ejecutar("INSERT INTO Servicios (nombre_servicio, descripcion, costo) VALUES (%s,%s,%s)", (n, d, cv))
            elif name == "partes":
                n = entries["nombre parte"].get().strip(); d = entries["descripción"].get().strip(); p = entries["precio"].get().strip() or "0"
                if not n:
                    messagebox.showwarning("Validación","Nombre requerido"); return
                if not self._is_float(p):
                    messagebox.showwarning("Validación","Precio inválido"); return
                pv = float(p)
                self.db.ejecutar("INSERT INTO Partes (nombre_parte, descripcion, precio) VALUES (%s,%s,%s)", (n, d, pv))
            elif name == "proveedores":
                n = entries["nombre"].get().strip(); t = entries["teléfono"].get().strip(); c = entries["correo"].get().strip(); d = entries["dirección"].get().strip()
                if not n:
                    messagebox.showwarning("Validación","Nombre requerido"); return
                if t and not self._is_digits(t, min_len=7, max_len=15):
                    messagebox.showwarning("Validación","Teléfono inválido"); return
                if c and not self._is_valid_email(c):
                    messagebox.showwarning("Validación","Correo inválido"); return
                self.db.ejecutar("INSERT INTO Proveedores (nombre, telefono, correo, direccion) VALUES (%s,%s,%s,%s)", (n, t, c, d))
            elif name == "inventario":
                if isinstance(entries["parte id"], ttk.Combobox):
                    sel = entries["parte id"].get(); pid = entries["parte id"]._mapping.get(sel) if sel else None
                else:
                    pid = entries["parte id"].get().strip()
                if isinstance(entries["proveedor id"], ttk.Combobox):
                    sel2 = entries["proveedor id"].get(); prov = entries["proveedor id"]._mapping.get(sel2) if sel2 else None
                else:
                    prov = entries["proveedor id"].get().strip() or None
                qty = entries["cantidad"].get().strip() or "0"
                if not qty.isdigit():
                    messagebox.showwarning("Validación","Cantidad inválida"); return
                q = int(qty)
                if not pid:
                    messagebox.showwarning("Validación","Parte ID requerido"); return
                self.db.ejecutar("INSERT INTO Inventario (parte_id, proveedor_id, cantidad) VALUES (%s,%s,%s)", (pid, prov, q))
            elif name == "ordenes":
                if isinstance(entries["vehículo id"], ttk.Combobox):
                    sel = entries["vehículo id"].get(); vid = entries["vehículo id"]._mapping.get(sel) if sel else None
                else:
                    vid = entries["vehículo id"].get().strip()
                if isinstance(entries["empleado id"], ttk.Combobox):
                    sel2 = entries["empleado id"].get(); eid = entries["empleado id"]._mapping.get(sel2) if sel2 else None
                else:
                    eid = entries["empleado id"].get().strip()
                fecha = entries["fecha (yyyy-mm-dd)"].get().strip() or str(date.today())
                if not self._is_valid_date(fecha):
                    messagebox.showwarning("Validación","Fecha inválida (YYYY-MM-DD)"); return
                estado = entries["estado"].get().strip() or "Pendiente"
                total = entries["total"].get().strip() or "0"
                if not self._is_float(total):
                    messagebox.showwarning("Validación","Total inválido"); return
                tv = float(total)
                if not vid or not eid:
                    messagebox.showwarning("Validación","Vehículo y empleado requeridos"); return
                self.db.ejecutar("INSERT INTO Ordenes (vehiculo_id, empleado_id, fecha_orden, estado, total) VALUES (%s,%s,%s,%s,%s)", (vid, eid, fecha, estado, tv))
            else:
                if isinstance(entries.get("orden id"), ttk.Combobox):
                    sel = entries["orden id"].get(); oid = entries["orden id"]._mapping.get(sel) if sel else None
                else:
                    oid = entries["orden id"].get().strip()
                fecha = entries["fecha factura (yyyy-mm-dd)"].get().strip() or str(date.today())
                if not self._is_valid_date(fecha):
                    messagebox.showwarning("Validación","Fecha inválida (YYYY-MM-DD)"); return
                metodo = entries["metodo pago"].get().strip() or "Efectivo"
                total = entries["total"].get().strip() or "0"
                if not self._is_float(total):
                    messagebox.showwarning("Validación","Total inválido"); return
                tv = float(total)
                if not oid:
                    messagebox.showwarning("Validación","Orden ID requerido"); return
                self.db.ejecutar("INSERT INTO Facturas (orden_id, fecha_factura, metodo_pago, total) VALUES (%s,%s,%s,%s)", (oid, fecha, metodo, tv))
            messagebox.showinfo("Éxito","Registro agregado")
            if self.table_panel_visible and self.table_widgets.get('table')==table:
                self._load(table, self.table_widgets.get('cols'), self.table_widgets.get('tree'))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _update(self, name, entries, table, tree):
        try:
            tree_to_use = tree if tree is not None else self._get_table_tree()
            sel_tree = tree_to_use
            if not sel_tree:
                messagebox.showwarning("Seleccionar","No hay tabla abierta para seleccionar registro"); return
            sel = sel_tree.selection()
            if not sel:
                messagebox.showwarning("Seleccionar","Seleccione un registro"); return
            v = sel_tree.item(sel[0])["values"]; rid=v[0]
            if name == "clientes":
                n = entries["nombre"].get().strip(); t = entries["teléfono"].get().strip(); c = entries["correo"].get().strip(); d = entries["dirección"].get().strip()
                if not n:
                    messagebox.showwarning("Validación","Nombre requerido"); return
                if not self._is_digits(t, exact_len=10):
                    messagebox.showwarning("Validación","Teléfono inválido: 10 dígitos requeridos"); return
                if not self._is_valid_email(c):
                    messagebox.showwarning("Validación","Correo inválido"); return
                self.db.ejecutar("UPDATE Clientes SET nombre=%s, telefono=%s, correo=%s, direccion=%s WHERE cliente_id=%s", (n,t,c,d,rid))
            elif name == "vehiculos":
                cid = entries["id cliente"].get().strip(); m = entries["marca"].get().strip(); mo = entries["modelo"].get().strip(); a = entries["año"].get().strip() or None; ma = entries["matrícula"].get().strip(); s = entries["no. serie"].get().strip()
                if a and not self._is_digits(a, min_len=2, max_len=4):
                    messagebox.showwarning("Validación","Año inválido"); return
                self.db.ejecutar("UPDATE Vehiculos SET cliente_id=%s, marca=%s, modelo=%s, anio=%s, matricula=%s, numero_serie=%s WHERE vehiculo_id=%s", (cid,m,mo,a,ma,s,rid))
            elif name == "empleados":
                n = entries["nombre"].get().strip(); p = entries["puesto"].get().strip(); t = entries["teléfono"].get().strip(); c = entries["correo"].get().strip()
                if not n:
                    messagebox.showwarning("Validación","Nombre requerido"); return
                if not self._is_digits(t, exact_len=10):
                    messagebox.showwarning("Validación","Teléfono inválido: 10 dígitos requeridos"); return
                if not self._is_valid_email(c):
                    messagebox.showwarning("Validación","Correo inválido"); return
                self.db.ejecutar("UPDATE Empleados SET nombre=%s, puesto=%s, telefono=%s, correo=%s WHERE empleado_id=%s", (n,p,t,c,rid))
            elif name == "servicios":
                n = entries["nombre servicio"].get().strip(); d = entries["descripción"].get().strip(); c = entries["costo"].get().strip() or "0"
                if not self._is_float(c):
                    messagebox.showwarning("Validación","Costo inválido"); return
                cv = float(c)
                self.db.ejecutar("UPDATE Servicios SET nombre_servicio=%s, descripcion=%s, costo=%s WHERE servicio_id=%s", (n,d,cv,rid))
            elif name == "partes":
                n = entries["nombre parte"].get().strip(); d = entries["descripción"].get().strip(); p = entries["precio"].get().strip() or "0"
                if not self._is_float(p):
                    messagebox.showwarning("Validación","Precio inválido"); return
                pv = float(p)
                self.db.ejecutar("UPDATE Partes SET nombre_parte=%s, descripcion=%s, precio=%s WHERE parte_id=%s", (n,d,pv,rid))
            elif name == "proveedores":
                n = entries["nombre"].get().strip(); t = entries["teléfono"].get().strip(); c = entries["correo"].get().strip(); d = entries["dirección"].get().strip()
                if t and not self._is_digits(t, min_len=7, max_len=15):
                    messagebox.showwarning("Validación","Teléfono inválido"); return
                if c and not self._is_valid_email(c):
                    messagebox.showwarning("Validación","Correo inválido"); return
                self.db.ejecutar("UPDATE Proveedores SET nombre=%s, telefono=%s, correo=%s, direccion=%s WHERE proveedor_id=%s", (n,t,c,d,rid))
            elif name == "inventario":
                if isinstance(entries["parte id"], ttk.Combobox):
                    sel = entries["parte id"].get(); pid = entries["parte id"]._mapping.get(sel) if sel else None
                else:
                    pid = entries["parte id"].get().strip()
                if isinstance(entries["proveedor id"], ttk.Combobox):
                    sel2 = entries["proveedor id"].get(); prov = entries["proveedor id"]._mapping.get(sel2) if sel2 else None
                else:
                    prov = entries["proveedor id"].get().strip() or None
                qty = entries["cantidad"].get().strip() or "0"
                if not qty.isdigit():
                    messagebox.showwarning("Validación","Cantidad inválida"); return
                q = int(qty)
                self.db.ejecutar("UPDATE Inventario SET parte_id=%s, proveedor_id=%s, cantidad=%s WHERE inventario_id=%s", (pid,prov,q,rid))
            elif name == "ordenes":
                if isinstance(entries["vehículo id"], ttk.Combobox):
                    sel = entries["vehículo id"].get(); vid = entries["vehículo id"]._mapping.get(sel) if sel else None
                else:
                    vid = entries["vehículo id"].get().strip()
                if isinstance(entries["empleado id"], ttk.Combobox):
                    sel2 = entries["empleado id"].get(); eid = entries["empleado id"]._mapping.get(sel2) if sel2 else None
                else:
                    eid = entries["empleado id"].get().strip()
                fecha = entries["fecha (yyyy-mm-dd)"].get().strip() or str(date.today())
                if not self._is_valid_date(fecha):
                    messagebox.showwarning("Validación","Fecha inválida (YYYY-MM-DD)"); return
                estado = entries["estado"].get().strip() or "Pendiente"
                total = entries["total"].get().strip() or "0"
                if not self._is_float(total):
                    messagebox.showwarning("Validación","Total inválido"); return
                tv = float(total)
                self.db.ejecutar("UPDATE Ordenes SET vehiculo_id=%s, empleado_id=%s, fecha_orden=%s, estado=%s, total=%s WHERE orden_id=%s", (vid,eid,fecha,estado,tv,rid))
            else:
                if isinstance(entries.get("orden id"), ttk.Combobox):
                    sel = entries["orden id"].get(); oid = entries["orden id"]._mapping.get(sel) if sel else None
                else:
                    oid = entries["orden id"].get().strip()
                fecha = entries["fecha factura (yyyy-mm-dd)"].get().strip() or str(date.today())
                if not self._is_valid_date(fecha):
                    messagebox.showwarning("Validación","Fecha inválida (YYYY-MM-DD)"); return
                metodo = entries["metodo pago"].get().strip() or "Efectivo"
                total = entries["total"].get().strip() or "0"
                if not self._is_float(total):
                    messagebox.showwarning("Validación","Total inválido"); return
                tv = float(total)
                self.db.ejecutar("UPDATE Facturas SET orden_id=%s, fecha_factura=%s, metodo_pago=%s, total=%s WHERE factura_id=%s", (oid,fecha,metodo,tv,rid))
            messagebox.showinfo("Éxito","Registro actualizado")
            if self.table_panel_visible and self.table_widgets.get('table')==table:
                self._load(table, self.table_widgets.get('cols'), self.table_widgets.get('tree'))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _delete(self, name, table, tree):
        try:
            tree_to_use = tree if tree is not None else self._get_table_tree()
            sel_tree = tree_to_use
            if not sel_tree:
                messagebox.showwarning("Seleccionar","No hay tabla abierta para seleccionar registro"); return
            sel = sel_tree.selection()
            if not sel:
                messagebox.showwarning("Seleccionar","Seleccione un registro"); return
            rid = sel_tree.item(sel[0])["values"][0]
            if not messagebox.askyesno("Confirmar","¿Eliminar registro?"): return
            if table == "Clientes": self.db.ejecutar("DELETE FROM Clientes WHERE cliente_id=%s", (rid,))
            elif table == "Vehiculos": self.db.ejecutar("DELETE FROM Vehiculos WHERE vehiculo_id=%s", (rid,))
            elif table == "Empleados": self.db.ejecutar("DELETE FROM Empleados WHERE empleado_id=%s", (rid,))
            elif table == "Servicios": self.db.ejecutar("DELETE FROM Servicios WHERE servicio_id=%s", (rid,))
            elif table == "Partes": self.db.ejecutar("DELETE FROM Partes WHERE parte_id=%s", (rid,))
            elif table == "Proveedores": self.db.ejecutar("DELETE FROM Proveedores WHERE proveedor_id=%s", (rid,))
            elif table == "Inventario": self.db.ejecutar("DELETE FROM Inventario WHERE inventario_id=%s", (rid,))
            elif table == "Ordenes":
                self.db.ejecutar("DELETE FROM Orden_Servicio WHERE orden_id=%s", (rid,))
                self.db.ejecutar("DELETE FROM Orden_Parte WHERE orden_id=%s", (rid,))
                self.db.ejecutar("DELETE FROM Facturas WHERE orden_id=%s", (rid,))
                self.db.ejecutar("DELETE FROM Ordenes WHERE orden_id=%s", (rid,))
            else:
                self.db.ejecutar("DELETE FROM Facturas WHERE factura_id=%s", (rid,))
            messagebox.showinfo("Éxito","Registro eliminado")
            if self.table_panel_visible and self.table_widgets.get('table')==table:
                self._load(table, self.table_widgets.get('cols'), self.table_widgets.get('tree'))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _generar_factura(self, entries):
        if isinstance(entries.get("orden id"), ttk.Combobox):
            sel = entries["orden id"].get()
            oid = entries["orden id"]._mapping.get(sel) if sel else None
        else:
            oid = entries["orden id"].get().strip()
        if not oid:
            messagebox.showwarning("Generar factura", "Selecciona una Orden válida.")
            return
        sql = """
        SELECT o.orden_id, o.fecha_orden, o.estado, o.total,
               v.vehiculo_id, v.marca, v.modelo, v.anio, v.matricula,
               c.cliente_id, c.nombre as cliente_nombre, c.telefono as cliente_tel,
               e.empleado_id, e.nombre as empleado_nombre
        FROM Ordenes o
        LEFT JOIN Vehiculos v ON v.vehiculo_id = o.vehiculo_id
        LEFT JOIN Clientes c ON c.cliente_id = v.cliente_id
        LEFT JOIN Empleados e ON e.empleado_id = o.empleado_id
        WHERE o.orden_id = %s
        """
        rows = self.db.consultar(sql, (oid,))
        if not rows:
            messagebox.showerror("Error", "No se encontró la orden seleccionada.")
            return
        r = rows[0]
        orden_id = r.get("orden_id")
        fecha_orden = r.get("fecha_orden") or str(date.today())
        total = r.get("total") or 0
        marca = r.get("marca") or ""
        modelo = r.get("modelo") or ""
        anio = r.get("anio") or ""
        matricula = r.get("matricula") or ""
        cliente = r.get("cliente_nombre") or ""
        cliente_tel = r.get("cliente_tel") or ""
        empleado = r.get("empleado_nombre") or ""
        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lines = [
            f"Orden ID: {orden_id}",
            f"Empleado: {empleado}",
            f"Cliente: {cliente}",
            f"Teléfono cliente: {cliente_tel}",
            f"Vehículo: {marca} {modelo} ({anio})",
            f"Matrícula: {matricula}",
            f"Estado orden: {r.get('estado')}",
            f"Total: ${float(total):.2f}"
        ]
        if not PIL_AVAILABLE:
            messagebox.showwarning("Pillow no instalado", "La librería Pillow no está instalada. Para generar PNG instala Pillow: pip install Pillow")
            return
        W, H = 800, 600
        img = Image.new("RGB", (W, H), "white")
        draw = ImageDraw.Draw(img)
        try:
            font_path = None
            for fp in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:\\Windows\\Fonts\\arial.ttf"]:
                if os.path.exists(fp):
                    font_path = fp
                    break
            title_font = ImageFont.truetype(font_path, 20) if font_path else ImageFont.load_default()
            body_font = ImageFont.truetype(font_path, 14) if font_path else ImageFont.load_default()
        except Exception:
            title_font = ImageFont.load_default()
            body_font = ImageFont.load_default()
        draw.rectangle([(10,10),(W-10,80)], outline="#222", width=2)
        draw.text((20,18), "TALLER MECÁNICO — FACTURA", font=title_font, fill="#111")
        draw.text((20,44), f"Generada: {ahora}", font=body_font, fill="#333")
        y = 110
        for line in lines:
            draw.text((24, y), line, font=body_font, fill="#000")
            y += 28
        draw.text((24, H-60), "Gracias por su preferencia.", font=body_font, fill="#333")
        save = messagebox.askyesno("Guardar factura", "¿Deseas guardar la factura como PNG en la carpeta 'facturas' junto al script?")
        if save:
            script_dir = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
            folder = os.path.join(script_dir, "facturas")
            os.makedirs(folder, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"factura_{orden_id}_{timestamp}.png"
            path = os.path.join(folder, filename)
            try:
                img.save(path)
                messagebox.showinfo("Factura guardada", f"Factura guardada en:\n{path}")
            except Exception as e:
                messagebox.showerror("Error al guardar", str(e))
        else:
            messagebox.showinfo("Generar factura", "Factura generada en memoria y descartada (no guardada).")

    def _elegir_factura(self):
        script_dir = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
        folder = os.path.join(script_dir, "facturas")
        if not os.path.isdir(folder):
            messagebox.showinfo("Sin facturas", "No hay facturas guardadas en la carpeta 'facturas'.")
            return
        files = [f for f in os.listdir(folder) if f.lower().endswith(".png")]
        if not files:
            messagebox.showinfo("Sin facturas", "No hay archivos PNG en la carpeta 'facturas'.")
            return
        win = tk.Toplevel(self.root)
        win.title("Elegir factura")
        win.geometry("480x360")
        win.transient(self.root)
        lb = tk.Listbox(win, activestyle="dotbox")
        lb.pack(fill="both", expand=True, padx=12, pady=(12,6))
        for f in sorted(files, reverse=True):
            lb.insert("end", f)
        btn_frame = tk.Frame(win)
        btn_frame.pack(fill="x", pady=(0,12))
        def on_cancel():
            win.destroy()
        def on_accept():
            sel = lb.curselection()
            if not sel:
                messagebox.showwarning("Seleccionar", "Selecciona una factura de la lista")
                return
            filename = lb.get(sel[0])
            fullpath = os.path.join(folder, filename)
            if not messagebox.askyesno("Confirmar", f"Generar la factura seleccionada?\n\n{filename}"):
                return
            win.destroy()
            self._mostrar_factura_existente(fullpath)
        RoundedButton(btn_frame, "Aceptar", command=on_accept, width=120, height=36, bg="#2563eb", fg="white", radius=8, font_=self.font_btn).pack(side="left", padx=8)
        RoundedButton(btn_frame, "Cancelar", command=on_cancel, width=120, height=36, bg="#f3f4f6", fg=self.primary, radius=8, font_=self.font_btn).pack(side="left")

    def _mostrar_factura_existente(self, path):
        if not PIL_AVAILABLE:
            messagebox.showwarning("Pillow no instalado", "Pillow no está disponible para mostrar imágenes.")
            return
        try:
            img = Image.open(path)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la imagen:\n{e}")
            return
        w, h = img.size
        max_w, max_h = 900, 700
        scale = min(1, max_w / w, max_h / h)
        display_w, display_h = int(w * scale), int(h * scale)
        img_resized = img.resize((display_w, display_h), Image.LANCZOS)
        top = tk.Toplevel(self.root)
        top.title(f"Factura - {os.path.basename(path)}")
        top.transient(self.root)
        canvas = tk.Canvas(top, width=display_w, height=display_h)
        canvas.pack()
        tk_img = ImageTk.PhotoImage(img_resized)
        canvas.image = tk_img
        canvas.create_image(0, 0, anchor="nw", image=tk_img)
        def cerrar():
            top.destroy()
        RoundedButton(top, "Cerrar", command=cerrar, width=120, height=36, bg="#f3f4f6", fg=self.primary, radius=8, font_=self.font_btn).pack(pady=8)

if __name__ == "__main__":
    DB = {"host":"localhost","port":3306,"user":"root","password":"12345","database":"Taller_Mecanico"}
    db = ConexionBD(host=DB["host"], port=DB["port"], user=DB["user"], password=DB["password"], database=DB["database"])
    if not db.conectar(): raise SystemExit(1)
    root = tk.Tk()
    app = TallerApp(root, db)
    def cerrar():
        db.cerrar(); root.destroy()
    root.protocol("WM_DELETE_WINDOW", cerrar)
    root.mainloop()