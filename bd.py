import sqlite3

def inicializar_db():
    conn = sqlite3.connect("negocio.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS movimientos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo TEXT CHECK(tipo IN ('ingreso', 'egreso')),
        monto REAL NOT NULL,
        descripcion TEXT,
        fecha TEXT NOT NULL,
        factura TEXT DEFAULT 'No' CHECK(factura IN ('Sí', 'No')),
        iva REAL DEFAULT 0.0
    )
    """)

    conn.commit()

    # Migrar tabla existente: agregar columnas si no existen
    cursor.execute("PRAGMA table_info(movimientos)")
    columnas = [col[1] for col in cursor.fetchall()]
    if "factura" not in columnas:
        cursor.execute("ALTER TABLE movimientos ADD COLUMN factura TEXT DEFAULT 'No'")
    if "iva" not in columnas:
        cursor.execute("ALTER TABLE movimientos ADD COLUMN iva REAL DEFAULT 0.0")
    conn.commit()

    conn.close()


def agregar_movimiento(tipo, monto, descripcion, fecha, factura="No"):
    """Agrega un ingreso o egreso a la base de datos. Si factura='Sí', calcula IVA 16%."""
    iva = round(monto * 0.16, 2) if factura == "Sí" else 0.0
    conn = sqlite3.connect("negocio.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO movimientos (tipo, monto, descripcion, fecha, factura, iva) VALUES (?, ?, ?, ?, ?, ?)",
        (tipo, monto, descripcion, fecha, factura, iva),
    )
    conn.commit()
    conn.close()


def obtener_reporte_por_mes(anio, mes):
    """Retorna los movimientos de un mes específico (mes: 1-12)."""
    conn = sqlite3.connect("negocio.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, tipo, monto, descripcion, fecha, factura, iva
        FROM movimientos
        WHERE strftime('%Y', fecha) = ? AND strftime('%m', fecha) = ?
        ORDER BY fecha
        """,
        (str(anio), f"{mes:02d}"),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def obtener_reporte_por_bimestre(anio, bimestre):
    """Retorna los movimientos de un bimestre (1-6).
    Bimestre 1 = ene-feb, 2 = mar-abr, ..., 6 = nov-dic."""
    mes_inicio = (bimestre - 1) * 2 + 1
    mes_fin = mes_inicio + 1
    fecha_inicio = f"{anio}-{mes_inicio:02d}-01"
    # último día del mes_fin
    if mes_fin == 12:
        fecha_fin = f"{anio}-12-31"
    else:
        from datetime import date, timedelta
        primer_dia_siguiente = date(anio, mes_fin + 1, 1)
        ultimo_dia = primer_dia_siguiente - timedelta(days=1)
        fecha_fin = ultimo_dia.isoformat()

    conn = sqlite3.connect("negocio.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, tipo, monto, descripcion, fecha, factura, iva
        FROM movimientos
        WHERE fecha BETWEEN ? AND ?
        ORDER BY fecha
        """,
        (fecha_inicio, fecha_fin),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def obtener_reporte_por_rango(fecha_inicio, fecha_fin):
    """Retorna los movimientos entre dos fechas (formato 'YYYY-MM-DD')."""
    conn = sqlite3.connect("negocio.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, tipo, monto, descripcion, fecha, factura, iva
        FROM movimientos
        WHERE fecha BETWEEN ? AND ?
        ORDER BY fecha
        """,
        (fecha_inicio, fecha_fin),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def resumen_reporte(movimientos):
    """Dado una lista de movimientos, calcula totales de ingresos, egresos, IVA y balance."""
    total_ingresos = sum(m[2] for m in movimientos if m[1] == "ingreso")
    total_egresos = sum(m[2] for m in movimientos if m[1] == "egreso")
    total_iva_ingresos = sum(m[6] for m in movimientos if m[1] == "ingreso")
    total_iva_egresos = sum(m[6] for m in movimientos if m[1] == "egreso")
    balance = total_ingresos - total_egresos
    return {
        "total_ingresos": total_ingresos,
        "total_egresos": total_egresos,
        "total_iva_ingresos": total_iva_ingresos,
        "total_iva_egresos": total_iva_egresos,
        "balance": balance,
    }


def obtener_movimiento(id_mov):
    """Retorna un movimiento por su ID."""
    conn = sqlite3.connect("negocio.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, tipo, monto, descripcion, fecha, factura, iva FROM movimientos WHERE id = ?",
        (id_mov,),
    )
    row = cursor.fetchone()
    conn.close()
    return row


def modificar_movimiento(id_mov, tipo, monto, descripcion, fecha, factura="No"):
    """Modifica un movimiento existente. Recalcula IVA si factura='Sí'."""
    iva = round(monto * 0.16, 2) if factura == "Sí" else 0.0
    conn = sqlite3.connect("negocio.db")
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE movimientos
           SET tipo = ?, monto = ?, descripcion = ?, fecha = ?, factura = ?, iva = ?
           WHERE id = ?""",
        (tipo, monto, descripcion, fecha, factura, iva, id_mov),
    )
    conn.commit()
    conn.close()


def eliminar_movimiento(id_mov):
    """Elimina un movimiento por su ID."""
    conn = sqlite3.connect("negocio.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM movimientos WHERE id = ?", (id_mov,))
    conn.commit()
    conn.close()


# Se ejecuta al iniciar la app
inicializar_db()