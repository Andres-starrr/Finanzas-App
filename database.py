import sqlite3
from typing import Optional
import datetime

from models import Categoria, Transaccion, Alerta

DB_FILE = "appfinanzas.db"


def get_conn():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


# -------------------------------------------------------
# Inicializar la base de datos
# -------------------------------------------------------
def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.executescript(
        """
        PRAGMA foreign_keys = ON;

        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE,
            presupuesto REAL
        );

        CREATE TABLE IF NOT EXISTS transacciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL,
            monto REAL NOT NULL,
            fecha TEXT NOT NULL,
            descripcion TEXT,
            categoria_id INTEGER,
            FOREIGN KEY(categoria_id) REFERENCES categorias(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS alertas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            categoria_id INTEGER,
            mensaje TEXT,
            fecha TEXT,
            FOREIGN KEY(categoria_id) REFERENCES categorias(id) ON DELETE SET NULL
        );
        """
    )
    conn.commit()
    conn.close()


# -------------------------------------------------------
# CATEGORÍAS CRUD
# -------------------------------------------------------
def listar_categorias():
    conn = get_conn()
    c = conn.cursor()
    rows = c.execute("SELECT * FROM categorias ORDER BY nombre ASC").fetchall()
    conn.close()
    return rows


def crear_categoria(nombre: str, presupuesto: float = None) -> Categoria:
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO categorias (nombre, presupuesto) VALUES (?, ?)",
        (nombre, presupuesto),
    )
    conn.commit()
    cid = c.lastrowid
    conn.close()
    return Categoria(id=cid, nombre=nombre, presupuesto=presupuesto)


def eliminar_categoria(id_: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM categorias WHERE id = ?", (id_,))
    conn.commit()
    conn.close()


# -------------------------------------------------------
# TRANSACCIONES CRUD
# -------------------------------------------------------
def listar_transacciones():
    conn = get_conn()
    c = conn.cursor()
    rows = c.execute(
        """
        SELECT t.*, c.nombre AS categoria_nombre
        FROM transacciones t
        LEFT JOIN categorias c ON t.categoria_id = c.id
        ORDER BY date(t.fecha) DESC
        """
    ).fetchall()
    conn.close()
    return rows


def crear_transaccion(tipo, monto, fecha, descripcion, categoria_id=None) -> Transaccion:
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO transacciones (tipo, monto, fecha, descripcion, categoria_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        (tipo, monto, fecha, descripcion, categoria_id),
    )
    conn.commit()
    tid = c.lastrowid
    conn.close()
    return Transaccion(
        id=tid,
        tipo=tipo,
        monto=monto,
        fecha=fecha,
        descripcion=descripcion,
        categoria_id=categoria_id,
    )


def eliminar_transaccion(id_):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM transacciones WHERE id = ?", (id_,))
    conn.commit()
    conn.close()


# -------------------------------------------------------
# ALERTAS
# -------------------------------------------------------
def crear_alerta(categoria_id: Optional[int], mensaje: str) -> Alerta:
    conn = get_conn()
    c = conn.cursor()
    hoy = datetime.date.today().isoformat()
    c.execute(
        "INSERT INTO alertas (categoria_id, mensaje, fecha) VALUES (?, ?, ?)",
        (categoria_id, mensaje, hoy),
    )
    conn.commit()
    aid = c.lastrowid
    conn.close()
    return Alerta(id=aid, categoria_id=categoria_id, mensaje=mensaje, fecha=hoy)


def listar_alertas():
    conn = get_conn()
    c = conn.cursor()
    rows = c.execute(
        """
        SELECT a.*, c.nombre AS categoria_nombre
        FROM alertas a
        LEFT JOIN categorias c ON a.categoria_id = c.id
        ORDER BY date(a.fecha) DESC
        """
    ).fetchall()
    conn.close()
    return rows


# -------------------------------------------------------
# RESÚMENES
# -------------------------------------------------------
def resumen_periodo(fecha_desde: str, fecha_hasta: str):
    conn = get_conn()
    c = conn.cursor()

    rows = c.execute(
        """
        SELECT tipo, SUM(monto) AS total
        FROM transacciones
        WHERE date(fecha) BETWEEN date(?) AND date(?)
        GROUP BY tipo
        """,
        (fecha_desde, fecha_hasta),
    ).fetchall()

    totales = {r["tipo"]: r["total"] for r in rows}

    rows2 = c.execute(
        """
        SELECT c.nombre, SUM(t.monto) AS total
        FROM transacciones t
        LEFT JOIN categorias c ON t.categoria_id = c.id
        WHERE date(t.fecha) BETWEEN date(?) AND date(?)
        GROUP BY c.nombre
        """,
        (fecha_desde, fecha_hasta),
    ).fetchall()

    cat_totales = {
        (r["nombre"] if r["nombre"] else "Sin categoría"): r["total"] for r in rows2
    }

    conn.close()
    return {"totales": totales, "por_categoria": cat_totales}
