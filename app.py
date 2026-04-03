import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from bd import (
    agregar_movimiento,
    obtener_reporte_por_mes,
    obtener_reporte_por_bimestre,
    obtener_reporte_por_rango,
    resumen_reporte,
    obtener_movimiento,
    modificar_movimiento,
    eliminar_movimiento,
)

MESES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]
BIMESTRES = [
    "1 (Ene-Feb)", "2 (Mar-Abr)", "3 (May-Jun)",
    "4 (Jul-Ago)", "5 (Sep-Oct)", "6 (Nov-Dic)",
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Control de Ingresos y Egresos")
        self.geometry("960x700")
        self.resizable(False, False)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # --- Pestaña: Agregar Movimiento ---
        frame_agregar = ttk.Frame(notebook, padding=20)
        notebook.add(frame_agregar, text="  Agregar Movimiento  ")
        self._build_agregar(frame_agregar)

        # --- Pestaña: Reportes ---
        frame_reportes = ttk.Frame(notebook, padding=20)
        notebook.add(frame_reportes, text="  Reportes  ")
        self._build_reportes(frame_reportes)

    # ------------------------------------------------------------------ #
    #  AGREGAR MOVIMIENTO                                                 #
    # ------------------------------------------------------------------ #
    def _build_agregar(self, parent):
        ttk.Label(parent, text="Tipo:").grid(row=0, column=0, sticky="w", pady=5)
        self.var_tipo = tk.StringVar(value="ingreso")
        frame_tipo = ttk.Frame(parent)
        frame_tipo.grid(row=0, column=1, sticky="w", pady=5)
        ttk.Radiobutton(frame_tipo, text="Ingreso", variable=self.var_tipo, value="ingreso").pack(side="left", padx=(0, 15))
        ttk.Radiobutton(frame_tipo, text="Egreso", variable=self.var_tipo, value="egreso").pack(side="left")

        ttk.Label(parent, text="Monto ($):").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_monto = ttk.Entry(parent, width=25)
        self.entry_monto.grid(row=1, column=1, sticky="w", pady=5)

        ttk.Label(parent, text="Descripción:").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_desc = ttk.Entry(parent, width=45)
        self.entry_desc.grid(row=2, column=1, sticky="w", pady=5)

        ttk.Label(parent, text="Fecha (YYYY-MM-DD):").grid(row=3, column=0, sticky="w", pady=5)
        self.entry_fecha = ttk.Entry(parent, width=25)
        self.entry_fecha.insert(0, date.today().isoformat())
        self.entry_fecha.grid(row=3, column=1, sticky="w", pady=5)

        ttk.Label(parent, text="Factura:").grid(row=4, column=0, sticky="w", pady=5)
        self.var_factura = tk.StringVar(value="No")
        frame_factura = ttk.Frame(parent)
        frame_factura.grid(row=4, column=1, sticky="w", pady=5)
        ttk.Radiobutton(frame_factura, text="No", variable=self.var_factura, value="No", command=self._toggle_iva).pack(side="left", padx=(0, 15))
        ttk.Radiobutton(frame_factura, text="Sí", variable=self.var_factura, value="Sí", command=self._toggle_iva).pack(side="left")

        self.lbl_iva_preview = ttk.Label(parent, text="", foreground="gray")
        self.lbl_iva_preview.grid(row=5, column=1, sticky="w", pady=2)

        ttk.Button(parent, text="Guardar Movimiento", command=self._guardar_movimiento).grid(
            row=6, column=0, columnspan=2, pady=20
        )

    def _toggle_iva(self):
        monto_txt = self.entry_monto.get().strip()
        if self.var_factura.get() == "Sí" and monto_txt:
            try:
                monto = float(monto_txt)
                iva = round(monto * 0.16, 2)
                self.lbl_iva_preview.config(text=f"IVA 16%: ${iva:,.2f}  |  Total con IVA: ${monto + iva:,.2f}")
            except ValueError:
                self.lbl_iva_preview.config(text="")
        else:
            self.lbl_iva_preview.config(text="")

    def _guardar_movimiento(self):
        tipo = self.var_tipo.get()
        monto_txt = self.entry_monto.get().strip()
        descripcion = self.entry_desc.get().strip()
        fecha = self.entry_fecha.get().strip()

        if not monto_txt:
            messagebox.showwarning("Campo requerido", "Ingresa el monto.")
            return
        try:
            monto = float(monto_txt)
            if monto <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Monto inválido", "El monto debe ser un número positivo.")
            return

        if not fecha or len(fecha) != 10:
            messagebox.showwarning("Fecha inválida", "Usa el formato YYYY-MM-DD.")
            return

        factura = self.var_factura.get()
        iva = round(monto * 0.16, 2) if factura == "Sí" else 0.0

        try:
            agregar_movimiento(tipo, monto, descripcion, fecha, factura)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        msg = f"{tipo.capitalize()} de ${monto:,.2f} guardado."
        if factura == "Sí":
            msg += f"\nIVA 16%: ${iva:,.2f}"
        messagebox.showinfo("Éxito", msg)
        self.entry_monto.delete(0, "end")
        self.entry_desc.delete(0, "end")
        self.var_factura.set("No")
        self.lbl_iva_preview.config(text="")

    # ------------------------------------------------------------------ #
    #  REPORTES                                                           #
    # ------------------------------------------------------------------ #
    def _build_reportes(self, parent):
        # --- Filtros ---
        frame_filtros = ttk.LabelFrame(parent, text="Filtros", padding=10)
        frame_filtros.pack(fill="x")

        self.var_filtro = tk.StringVar(value="mes")
        ttk.Radiobutton(frame_filtros, text="Por Mes", variable=self.var_filtro, value="mes", command=self._toggle_filtros).grid(row=0, column=0, padx=5)
        ttk.Radiobutton(frame_filtros, text="Por Bimestre", variable=self.var_filtro, value="bimestre", command=self._toggle_filtros).grid(row=0, column=1, padx=5)
        ttk.Radiobutton(frame_filtros, text="Rango de Fechas", variable=self.var_filtro, value="rango", command=self._toggle_filtros).grid(row=0, column=2, padx=5)

        # Sub-frame mes
        self.frame_mes = ttk.Frame(frame_filtros)
        self.frame_mes.grid(row=1, column=0, columnspan=4, sticky="w", pady=8)
        ttk.Label(self.frame_mes, text="Año:").pack(side="left", padx=(0, 5))
        self.spin_anio_mes = ttk.Spinbox(self.frame_mes, from_=2020, to=2040, width=6)
        self.spin_anio_mes.set(date.today().year)
        self.spin_anio_mes.pack(side="left", padx=(0, 15))
        ttk.Label(self.frame_mes, text="Mes:").pack(side="left", padx=(0, 5))
        self.combo_mes = ttk.Combobox(self.frame_mes, values=MESES, state="readonly", width=14)
        self.combo_mes.current(date.today().month - 1)
        self.combo_mes.pack(side="left")

        # Sub-frame bimestre
        self.frame_bim = ttk.Frame(frame_filtros)
        ttk.Label(self.frame_bim, text="Año:").pack(side="left", padx=(0, 5))
        self.spin_anio_bim = ttk.Spinbox(self.frame_bim, from_=2020, to=2040, width=6)
        self.spin_anio_bim.set(date.today().year)
        self.spin_anio_bim.pack(side="left", padx=(0, 15))
        ttk.Label(self.frame_bim, text="Bimestre:").pack(side="left", padx=(0, 5))
        self.combo_bim = ttk.Combobox(self.frame_bim, values=BIMESTRES, state="readonly", width=16)
        self.combo_bim.current(0)
        self.combo_bim.pack(side="left")

        # Sub-frame rango
        self.frame_rango = ttk.Frame(frame_filtros)
        ttk.Label(self.frame_rango, text="Desde:").pack(side="left", padx=(0, 5))
        self.entry_desde = ttk.Entry(self.frame_rango, width=12)
        self.entry_desde.insert(0, date.today().isoformat())
        self.entry_desde.pack(side="left", padx=(0, 15))
        ttk.Label(self.frame_rango, text="Hasta:").pack(side="left", padx=(0, 5))
        self.entry_hasta = ttk.Entry(self.frame_rango, width=12)
        self.entry_hasta.insert(0, date.today().isoformat())
        self.entry_hasta.pack(side="left")

        ttk.Button(frame_filtros, text="Consultar", command=self._consultar).grid(
            row=2, column=0, columnspan=4, pady=10
        )

        # --- Resumen ---
        frame_resumen = ttk.Frame(parent)
        frame_resumen.pack(fill="x", pady=(10, 0))
        self.lbl_ingresos = ttk.Label(frame_resumen, text="Ingresos: $0.00", foreground="green")
        self.lbl_ingresos.pack(side="left", padx=10)
        self.lbl_egresos = ttk.Label(frame_resumen, text="Egresos: $0.00", foreground="red")
        self.lbl_egresos.pack(side="left", padx=10)
        self.lbl_iva_ing = ttk.Label(frame_resumen, text="IVA Ing: $0.00", foreground="#2196F3")
        self.lbl_iva_ing.pack(side="left", padx=10)
        self.lbl_iva_egr = ttk.Label(frame_resumen, text="IVA Egr: $0.00", foreground="#FF9800")
        self.lbl_iva_egr.pack(side="left", padx=10)
        self.lbl_balance = ttk.Label(frame_resumen, text="Balance: $0.00", font=("", 10, "bold"))
        self.lbl_balance.pack(side="left", padx=10)

        # --- Tabla ---
        frame_tabla = ttk.Frame(parent)
        frame_tabla.pack(fill="both", expand=True, pady=(10, 0))

        cols = ("ID", "Tipo", "Monto", "Descripción", "Fecha", "Factura", "IVA")
        self.tree = ttk.Treeview(frame_tabla, columns=cols, show="headings", height=10)
        for c in cols:
            self.tree.heading(c, text=c)
        self.tree.column("ID", width=40, anchor="center")
        self.tree.column("Tipo", width=70, anchor="center")
        self.tree.column("Monto", width=90, anchor="e")
        self.tree.column("Descripción", width=260)
        self.tree.column("Fecha", width=90, anchor="center")
        self.tree.column("Factura", width=60, anchor="center")
        self.tree.column("IVA", width=80, anchor="e")

        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(fill="both", expand=True, side="left")
        scrollbar.pack(fill="y", side="right")

        # Botones de acción
        frame_acciones = ttk.Frame(parent)
        frame_acciones.pack(fill="x", pady=(5, 0))
        ttk.Button(frame_acciones, text="Modificar seleccionado", command=self._modificar_seleccionado).pack(side="left", padx=5)
        ttk.Button(frame_acciones, text="Eliminar seleccionado", command=self._eliminar_seleccionado).pack(side="left", padx=5)
        ttk.Label(frame_acciones, text="(o doble clic para modificar)", foreground="gray").pack(side="left", padx=10)

        self.tree.bind("<Double-1>", lambda e: self._modificar_seleccionado())

        self._toggle_filtros()

    def _toggle_filtros(self):
        filtro = self.var_filtro.get()
        self.frame_mes.grid_remove()
        self.frame_bim.grid_remove()
        self.frame_rango.grid_remove()
        if filtro == "mes":
            self.frame_mes.grid(row=1, column=0, columnspan=4, sticky="w", pady=8)
        elif filtro == "bimestre":
            self.frame_bim.grid(row=1, column=0, columnspan=4, sticky="w", pady=8)
        else:
            self.frame_rango.grid(row=1, column=0, columnspan=4, sticky="w", pady=8)

    def _consultar(self):
        filtro = self.var_filtro.get()
        try:
            if filtro == "mes":
                anio = int(self.spin_anio_mes.get())
                mes = self.combo_mes.current() + 1
                movimientos = obtener_reporte_por_mes(anio, mes)
            elif filtro == "bimestre":
                anio = int(self.spin_anio_bim.get())
                bimestre = self.combo_bim.current() + 1
                movimientos = obtener_reporte_por_bimestre(anio, bimestre)
            else:
                desde = self.entry_desde.get().strip()
                hasta = self.entry_hasta.get().strip()
                movimientos = obtener_reporte_por_rango(desde, hasta)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        # Limpiar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Llenar tabla
        for m in movimientos:
            factura = m[5] if len(m) > 5 else "No"
            iva = m[6] if len(m) > 6 else 0.0
            self.tree.insert("", "end", values=(m[0], m[1].capitalize(), f"${m[2]:,.2f}", m[3], m[4], factura, f"${iva:,.2f}"))

        # Resumen
        r = resumen_reporte(movimientos)
        self.lbl_ingresos.config(text=f"Ingresos: ${r['total_ingresos']:,.2f}")
        self.lbl_egresos.config(text=f"Egresos: ${r['total_egresos']:,.2f}")
        self.lbl_iva_ing.config(text=f"IVA Ing: ${r['total_iva_ingresos']:,.2f}")
        self.lbl_iva_egr.config(text=f"IVA Egr: ${r['total_iva_egresos']:,.2f}")
        balance = r["balance"]
        color = "green" if balance >= 0 else "red"
        self.lbl_balance.config(text=f"Balance: ${balance:,.2f}", foreground=color)

    # ------------------------------------------------------------------ #
    #  MODIFICAR / ELIMINAR                                               #
    # ------------------------------------------------------------------ #
    def _get_selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un movimiento de la tabla.")
            return None
        values = self.tree.item(sel[0], "values")
        return int(values[0])

    def _eliminar_seleccionado(self):
        id_mov = self._get_selected_id()
        if id_mov is None:
            return
        if not messagebox.askyesno("Confirmar", f"¿Eliminar movimiento #{id_mov}?"):
            return
        eliminar_movimiento(id_mov)
        messagebox.showinfo("Eliminado", f"Movimiento #{id_mov} eliminado.")
        self._consultar()

    def _modificar_seleccionado(self):
        id_mov = self._get_selected_id()
        if id_mov is None:
            return
        mov = obtener_movimiento(id_mov)
        if not mov:
            messagebox.showerror("Error", "Movimiento no encontrado.")
            return
        EditarDialog(self, mov, on_save=self._consultar)


class EditarDialog(tk.Toplevel):
    def __init__(self, parent, mov, on_save=None):
        super().__init__(parent)
        self.title(f"Modificar Movimiento #{mov[0]}")
        self.geometry("420x320")
        self.resizable(False, False)
        self.grab_set()
        self.id_mov = mov[0]
        self.on_save = on_save

        pad = {"padx": 10, "pady": 5, "sticky": "w"}

        ttk.Label(self, text="Tipo:").grid(row=0, column=0, **pad)
        self.var_tipo = tk.StringVar(value=mov[1])
        f_tipo = ttk.Frame(self)
        f_tipo.grid(row=0, column=1, sticky="w", pady=5)
        ttk.Radiobutton(f_tipo, text="Ingreso", variable=self.var_tipo, value="ingreso").pack(side="left", padx=(0, 10))
        ttk.Radiobutton(f_tipo, text="Egreso", variable=self.var_tipo, value="egreso").pack(side="left")

        ttk.Label(self, text="Monto ($):").grid(row=1, column=0, **pad)
        self.entry_monto = ttk.Entry(self, width=20)
        self.entry_monto.insert(0, str(mov[2]))
        self.entry_monto.grid(row=1, column=1, sticky="w", pady=5)

        ttk.Label(self, text="Descripción:").grid(row=2, column=0, **pad)
        self.entry_desc = ttk.Entry(self, width=35)
        self.entry_desc.insert(0, mov[3] or "")
        self.entry_desc.grid(row=2, column=1, sticky="w", pady=5)

        ttk.Label(self, text="Fecha:").grid(row=3, column=0, **pad)
        self.entry_fecha = ttk.Entry(self, width=20)
        self.entry_fecha.insert(0, mov[4])
        self.entry_fecha.grid(row=3, column=1, sticky="w", pady=5)

        ttk.Label(self, text="Factura:").grid(row=4, column=0, **pad)
        self.var_factura = tk.StringVar(value=mov[5] if mov[5] else "No")
        f_fact = ttk.Frame(self)
        f_fact.grid(row=4, column=1, sticky="w", pady=5)
        ttk.Radiobutton(f_fact, text="No", variable=self.var_factura, value="No").pack(side="left", padx=(0, 10))
        ttk.Radiobutton(f_fact, text="Sí", variable=self.var_factura, value="Sí").pack(side="left")

        f_btn = ttk.Frame(self)
        f_btn.grid(row=5, column=0, columnspan=2, pady=20)
        ttk.Button(f_btn, text="Guardar cambios", command=self._guardar).pack(side="left", padx=10)
        ttk.Button(f_btn, text="Cancelar", command=self.destroy).pack(side="left", padx=10)

    def _guardar(self):
        tipo = self.var_tipo.get()
        monto_txt = self.entry_monto.get().strip()
        descripcion = self.entry_desc.get().strip()
        fecha = self.entry_fecha.get().strip()
        factura = self.var_factura.get()

        if not monto_txt:
            messagebox.showwarning("Campo requerido", "Ingresa el monto.", parent=self)
            return
        try:
            monto = float(monto_txt)
            if monto <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Monto inválido", "El monto debe ser un número positivo.", parent=self)
            return
        if not fecha or len(fecha) != 10:
            messagebox.showwarning("Fecha inválida", "Usa el formato YYYY-MM-DD.", parent=self)
            return

        try:
            modificar_movimiento(self.id_mov, tipo, monto, descripcion, fecha, factura)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)
            return

        messagebox.showinfo("Éxito", f"Movimiento #{self.id_mov} actualizado.", parent=self)
        self.destroy()
        if self.on_save:
            self.on_save()


if __name__ == "__main__":
    App().mainloop()
