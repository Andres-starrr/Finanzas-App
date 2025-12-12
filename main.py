import flet as ft
from database import init_db
from ui.screens import (
    dashboard_view,
    transacciones_view,
    categorias_view,
    alertas_view,
)


def main(page: ft.Page):
    page.title = "AppFinanzas 💰"
    page.window_icon = "icono_finanzas.ico"
    page.window.width = 1200
    page.window.height = 800
    page.window.min_width = 800
    page.window.min_height = 600
    page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0

    # Tema personalizado con colores específicos
    page.theme = ft.Theme(
        color_scheme_seed=ft.Colors.BLUE,
    )

    # Inicializa la BD
    init_db()

    # NavigationRail con iconografía consistente
    nav = ft.NavigationRail(
        destinations=[
            ft.NavigationRailDestination(
                icon=ft.Icons.DASHBOARD_OUTLINED,
                selected_icon=ft.Icons.DASHBOARD,
                label="Dashboard"
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.RECEIPT_LONG_OUTLINED,
                selected_icon=ft.Icons.RECEIPT_LONG,
                label="Transacciones"
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.CATEGORY_OUTLINED,
                selected_icon=ft.Icons.CATEGORY,
                label="Categorías"
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.NOTIFICATIONS_OUTLINED,
                selected_icon=ft.Icons.NOTIFICATIONS,
                label="Alertas"
            ),
        ],
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        bgcolor=ft.Colors.SURFACE,
        min_width=100,
    )

    # Contenedor del contenido principal
    content = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO)

    # Switch de tema claro/oscuro
    def cambiar_tema(e):
        page.theme_mode = (
            ft.ThemeMode.DARK
            if page.theme_mode == ft.ThemeMode.LIGHT
            else ft.ThemeMode.LIGHT
        )
        tema_switch.label = "🌙 Oscuro" if page.theme_mode == ft.ThemeMode.LIGHT else "☀️ Claro"
        page.update()

    tema_switch = ft.Switch(
        label="🌙 Oscuro",
        on_change=cambiar_tema,
    )

    # Header con título y switch de tema
    header = ft.Container(
        content=ft.Row([
            ft.Row([
                ft.Icon(ft.Icons.ACCOUNT_BALANCE_WALLET, size=32, color=ft.Colors.BLUE_700),
                ft.Text("AppFinanzas", size=26, weight=ft.FontWeight.BOLD),
            ], spacing=10),
            tema_switch,
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        padding=ft.padding.symmetric(horizontal=20, vertical=15),
        bgcolor=ft.Colors.SURFACE,
        border=ft.border.only(bottom=ft.border.BorderSide(2, ft.Colors.BLUE_200)),
    )

    def cambiar(e=None):
        idx = nav.selected_index
        content.controls.clear()

        if idx == 0:
            content.controls.append(dashboard_view(page))
        elif idx == 1:
            content.controls.append(transacciones_view(page))
        elif idx == 2:
            content.controls.append(categorias_view(page))
        elif idx == 3:
            content.controls.append(alertas_view(page))

        page.update()

    nav.on_change = cambiar
    cambiar()

    # Layout principal con navegación y contenido
    main_content = ft.Row(
        [
            # Barra de navegación lateral
            ft.Container(
                content=nav,
                expand=False,
            ),
            ft.VerticalDivider(width=1, color=ft.Colors.GREY_300),
            # Área de contenido principal
            ft.Container(
                content=content,
                expand=True,
                padding=20,
            )
        ],
        expand=True,
        spacing=0,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )

    # Layout completo
    layout = ft.Column([
        header,
        main_content,
    ], spacing=0, expand=True)

    page.add(layout)
    page.update()


if __name__ == "__main__":
    ft.app(target=main)