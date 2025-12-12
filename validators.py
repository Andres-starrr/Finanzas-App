import re
from datetime import datetime
from typing import Tuple

number_regex = re.compile(r'^[0-9]+(\.[0-9]{1,2})?$')


def validar_monto(text: str) -> Tuple[bool, str]:
    """
    Valida que `text` sea un número no negativo con hasta 2 decimales.
    Retorna (True, '') si es válido o (False, 'mensaje') si no.
    """
    text = (text or '').strip()
    if not text:
        return False, 'El monto es requerido.'
    if not number_regex.match(text):
        return False, 'Formato inválido: solo números y hasta 2 decimales.'
    try:
        val = float(text)
    except Exception:
        return False, 'Monto inválido.'
    if val < 0:
        return False, 'El monto no puede ser negativo.'
    return True, ''


def validar_texto(text: str, min_len: int = 1, max_len: int = 500) -> Tuple[bool, str]:
    """
    Valida longitud mínima/máxima de un texto y que no sea None.
    """
    if text is None:
        return False, 'Campo requerido.'
    t = text.strip()
    if len(t) < min_len:
        return False, f'Debe tener al menos {min_len} caracteres.'
    if len(t) > max_len:
        return False, f'No puede superar {max_len} caracteres.'
    return True, ''


def validar_fecha(fecha_str: str) -> Tuple[bool, str]:
    """
    Valida que `fecha_str` sea una ISO date aceptable (ej. '2025-12-10' o '2025-12-10T12:34:56').
    """
    try:
        # fromisoformat acepta 'YYYY-MM-DD' y variaciones con tiempo
        datetime.fromisoformat(fecha_str)
        return True, ''
    except Exception:
        return False, 'Formato de fecha inválido. Use DatePicker.'


# Bloque de pruebas rápidas (se ejecuta si corres `python validators.py`)
if __name__ == '__main__':
    tests = [
        ('100', validar_monto),
        ('100.5', validar_monto),
        ('100.55', validar_monto),
        ('100.555', validar_monto),
        ('-5', validar_monto),
        ('', validar_monto),
        (None, validar_texto),
        ('hola', lambda x: validar_texto(x, 1, 10)),
        ('', lambda x: validar_texto(x, 1, 10)),
        ('2025-12-10', validar_fecha),
        ('10/12/2025', validar_fecha),
    ]

    for inp, fn in tests:
        ok, msg = fn(inp)
        print(f'Entrada: {inp!r:12} -> OK: {ok}, Msg: {msg}')
