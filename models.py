from dataclasses import dataclass
from typing import Optional


@dataclass
class Categoria:
    id: int
    nombre: str
    presupuesto: Optional[float] = None


@dataclass
class Transaccion:
    id: int
    tipo: str  # 'ingreso' o 'gasto'
    monto: float
    fecha: str
    descripcion: str
    categoria_id: Optional[int] = None


@dataclass
class Alerta:
    id: int
    categoria_id: Optional[int]
    mensaje: str
    fecha: str