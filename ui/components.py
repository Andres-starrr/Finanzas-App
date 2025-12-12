import flet as ft
import datetime as dt

def formatear_moneda(valor):
    """Formatea un número como moneda con 2 decimales"""
    if valor is None or valor == "":
        return "$0.00"
    
    try:
        # Convertir a float si es string o cualquier otro tipo
        num_valor = float(valor)
        return f"${num_valor:.2f}"
    except (ValueError, TypeError):
        return "$0.00"

def formatear_numero(valor, decimales=2):
    """Formatea un número con decimales específicos"""
    if valor is None or valor == "":
        return "0.00"
    
    try:
        # Convertir a float si es string o cualquier otro tipo
        num_valor = float(valor)
        return f"{num_valor:.{decimales}f}"
    except (ValueError, TypeError):
        return "0.00"

class MoneyInputField:
    """Campo de entrada para montos que formatea automáticamente con decimales"""
    
    def __init__(self, label: str, width: int = 150, value: str = ""):
        self.label = label
        self.width = width
        self._raw_value = ""
        
        # Crear el campo de texto
        self.field = ft.TextField(
            label=self.label,
            width=self.width,
            prefix_text="$",
            value=value,
            on_change=self._on_change,
            on_blur=self._on_blur,
            keyboard_type=ft.KeyboardType.NUMBER,
        )
        
        # Si hay un valor inicial, formatearlo
        if value:
            self._format_value(value)
    
    def _on_change(self, e):
        """Se ejecuta mientras el usuario escribe"""
        # Guardar el valor sin formato para validación
        self._raw_value = e.control.value
    
    def _on_blur(self, e):
        """Se ejecuta cuando el campo pierde el foco - formatea el número"""
        self._format_value(e.control.value)
    
    def _format_value(self, value):
        """Formatea el valor con 2 decimales"""
        if not value or value.strip() == "":
            return
        
        try:
            # Limpiar el valor (remover caracteres no numéricos excepto punto y coma)
            clean_value = ''.join(c for c in value if c.isdigit() or c in '.,')
            
            # Reemplazar coma por punto si es necesario
            clean_value = clean_value.replace(',', '.')
            
            if clean_value:
                # Convertir a float y formatear
                num_value = float(clean_value)
                formatted = f"{num_value:.2f}"
                self.field.value = formatted
                self._raw_value = formatted
                self.field.update()
        except ValueError:
            # Si no se puede convertir, mantener el valor original
            pass
    
    def get_control(self):
        """Retorna el control TextField"""
        return self.field
    
    @property
    def value(self):
        """Obtiene el valor actual del campo"""
        return self._raw_value or self.field.value
    
    @value.setter
    def value(self, new_value):
        """Establece un nuevo valor en el campo"""
        self.field.value = str(new_value) if new_value else ""
        self._raw_value = self.field.value
        if new_value:
            self._format_value(str(new_value))


def mostrar_error(page: ft.Page, mensaje: str):
    """Muestra un mensaje de error usando AlertDialog (más confiable que SnackBar)"""

    def cerrar(e):
        page.close(dlg)

    dlg = ft.AlertDialog(
        modal=True,
        title=ft.Row([
            ft.Icon(ft.Icons.ERROR, color=ft.Colors.RED, size=24),
            ft.Text("Error", color=ft.Colors.RED, size=18, weight=ft.FontWeight.BOLD),
        ], spacing=10),
        content=ft.Text(mensaje, size=14),
        actions=[
            ft.ElevatedButton("OK", on_click=cerrar, bgcolor=ft.Colors.RED, color=ft.Colors.WHITE),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.open(dlg)


def mostrar_exito(page: ft.Page, mensaje: str):
    """Muestra un mensaje de éxito usando AlertDialog (más confiable que SnackBar)"""

    def cerrar(e):
        page.close(dlg)

    dlg = ft.AlertDialog(
        modal=True,
        title=ft.Row([
            ft.Icon(ft.Icons.CHECK_CIRCLE, color=ft.Colors.GREEN, size=24),
            ft.Text("Éxito", color=ft.Colors.GREEN, size=18, weight=ft.FontWeight.BOLD),
        ], spacing=10),
        content=ft.Text(mensaje, size=14),
        actions=[
            ft.ElevatedButton("OK", on_click=cerrar, bgcolor=ft.Colors.GREEN, color=ft.Colors.WHITE),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.open(dlg)


def mostrar_error_dialog(page: ft.Page, mensaje: str):
    """Alternativa usando AlertDialog para mostrar errores"""

    def cerrar(e):
        page.close(dlg)

    dlg = ft.AlertDialog(
        modal=True,
        title=ft.Text("❌ Error", color=ft.Colors.RED),
        content=ft.Text(mensaje),
        actions=[
            ft.TextButton("OK", on_click=cerrar),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.open(dlg)


def mostrar_exito_dialog(page: ft.Page, mensaje: str):
    """Alternativa usando AlertDialog para mostrar éxito"""

    def cerrar(e):
        page.close(dlg)

    dlg = ft.AlertDialog(
        modal=True,
        title=ft.Text("✅ Éxito", color=ft.Colors.GREEN),
        content=ft.Text(mensaje),
        actions=[
            ft.TextButton("OK", on_click=cerrar),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.open(dlg)


def confirmar_accion(page: ft.Page, mensaje: str, on_confirmar_callback):
    """Muestra un diálogo de confirmación simple."""

    def cerrar_y_confirmar(e):
        page.close(dlg)
        on_confirmar_callback()

    def cerrar(e):
        page.close(dlg)

    dlg = ft.AlertDialog(
        modal=True,
        title=ft.Text("⚠️ Confirmación"),
        content=ft.Text(mensaje),
        actions=[
            ft.TextButton("Cancelar", on_click=cerrar),
            ft.ElevatedButton("Confirmar", on_click=cerrar_y_confirmar, bgcolor=ft.Colors.BLUE),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.open(dlg)


def crear_tarjeta_metrica(titulo: str, valor: str, icono: str, color: str):
    """Crea una tarjeta para métricas del dashboard."""
    return ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Icon(icono, color=color, size=30),
                ft.Text(titulo, size=14, color=ft.Colors.GREY_700),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Text(valor, size=24, weight=ft.FontWeight.BOLD, color=color),
        ]),
        padding=20,
        border_radius=10,
        bgcolor=ft.Colors.WHITE,
        border=ft.border.all(1, ft.Colors.GREY_300),
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=5,
            color=ft.Colors.with_opacity(0.3, ft.Colors.GREY_400),
            offset=ft.Offset(0, 2),
        ),
    )


def crear_boton_exportar(texto: str, icono: str, callback):
    """Crea un botón estilizado para exportar."""
    return ft.ElevatedButton(
        text=texto,
        icon=icono,
        on_click=callback,
        bgcolor=ft.Colors.BLUE_700,
        color=ft.Colors.WHITE,
    )


class DatePickerField:
    """Campo de fecha con DatePicker integrado - Compatible con Flet 0.28.3"""

    def __init__(self, page: ft.Page, label: str, value: str = None):
        self.page = page
        self.label = label
        self.value = value or dt.date.today().isoformat()

        self.date_field = ft.TextField(
            label=self.label,
            value=self.value,
            read_only=True,
            width=200,
            suffix_icon=ft.Icons.CALENDAR_MONTH,
            on_click=self._open_picker,
        )

        self.date_picker = ft.DatePicker(
            on_change=self._on_date_change,
            first_date=dt.datetime(2020, 1, 1),
            last_date=dt.datetime(2030, 12, 31),
        )

        self.page.overlay.append(self.date_picker)

    def _open_picker(self, e):
        """Abre el selector de fecha"""
        self.date_picker.open = True
        self.page.update()

    def _on_date_change(self, e):
        """Se ejecuta cuando cambia la fecha"""
        if self.date_picker.value:
            self.value = self.date_picker.value.strftime("%Y-%m-%d")
            self.date_field.value = self.value
            self.date_field.update()

    def get_control(self):
        """Retorna el control TextField para agregarlo al layout"""
        return self.date_field
