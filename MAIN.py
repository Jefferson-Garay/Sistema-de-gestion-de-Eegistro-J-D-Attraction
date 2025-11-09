import sys
from PyQt6.QtWidgets import *
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt
from PROVEEDOR import ProveedoresWindow
from CLIENTE import ClientesWindow
from PRODUCTO import ProductosWindow
from PERSONAL import PersonalWindow
from VENTA import VentaWindow
from COMPRA import RegistroCompras
from ReporteProovedores import ProveedoresApp
from ReportePersonal import EmpleadosApp
from ReporteProducto import ProductosApp
from ReporteClientes import ClientesApp
from ReporteVentas import VentasApp
from ReporteCompras import ComprasApp

class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gestión de Peluquería")
        self.setGeometry(100, 100, 1200, 800)

        # Imagen de fondo
        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)

        self.background = QLabel(self.central_widget)
        self.background.setPixmap(
            QPixmap("LOGO.jpg").scaled(
                self.width(), self.height(), Qt.AspectRatioMode.KeepAspectRatioByExpanding
            )
        )
        self.background.setGeometry(0, 0, self.width(), self.height())
        self.background.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.background.setStyleSheet("background-color: white;")

        # Ajustar el fondo al cambiar el tamaño de la ventana
        self.central_widget.resizeEvent = self.resize_background

        # Layout principal
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # Barra de botones en la parte superior
        self.top_button_layout = QHBoxLayout()
        self.top_button_layout.setContentsMargins(10, 10, 10, 10)
        self.top_button_layout.setSpacing(10)

        # Botones principales
        self.btn_registros = QPushButton("Registros")
        self.btn_registros.setFont(QFont("Area51 Industrial", 12))
        self.btn_registros.setStyleSheet(self.main_button_style())
        self.btn_registros.setFixedSize(120, 40)
        self.btn_registros.setCheckable(True)
        self.btn_registros.clicked.connect(self.select_button)
        self.top_button_layout.addWidget(self.btn_registros)

        self.btn_ventas = QPushButton("Ventas")
        self.btn_ventas.setFont(QFont("Area51 Industrial", 12))
        self.btn_ventas.setStyleSheet(self.main_button_style())
        self.btn_ventas.setFixedSize(120, 40)
        self.btn_ventas.setCheckable(True)
        self.btn_ventas.clicked.connect(self.select_button)
        self.top_button_layout.addWidget(self.btn_ventas)

        self.btn_compras = QPushButton("Compras")
        self.btn_compras.setFont(QFont("Area51 Industrial", 12))
        self.btn_compras.setStyleSheet(self.main_button_style())
        self.btn_compras.setFixedSize(120, 40)
        self.btn_compras.setCheckable(True)
        self.btn_compras.clicked.connect(self.select_button)
        self.top_button_layout.addWidget(self.btn_compras)

        self.btn_reportes = QPushButton("Reportes")
        self.btn_reportes.setFont(QFont("Area51 Industrial", 12))
        self.btn_reportes.setStyleSheet(self.main_button_style())
        self.btn_reportes.setFixedSize(120, 40)
        self.btn_reportes.setCheckable(True)
        self.btn_reportes.clicked.connect(self.select_button)
        self.top_button_layout.addWidget(self.btn_reportes)

        # Agregar la barra de botones superior al layout principal
        self.main_layout.addLayout(self.top_button_layout)

        # Contenedor para los subbotones
        self.menu_widget = QWidget(self.central_widget)
        self.menu_layout = QVBoxLayout(self.menu_widget)
        self.menu_layout.setContentsMargins(10, 0, 10, 10)
        self.menu_layout.setSpacing(5)

        # Subbotones para "Registros"
        self.sub_buttons = []
        sub_button_labels = ["Proveedor", "Cliente", "Producto", "Personal"]
        for label in sub_button_labels:
            btn = QPushButton(label)
            btn.setFont(QFont("Area51 Industrial", 10))
            btn.setStyleSheet(self.sub_button_style())
            btn.setFixedSize(180, 40)
            btn.setVisible(False)
            btn.clicked.connect(self.select_sub_button)
            self.menu_layout.addWidget(btn)
            self.sub_buttons.append(btn)

        # Subbotones para "Reportes"
        self.report_buttons = []
        report_button_labels = ["Personal", "Compras", "Ventas", "Clientes", "Productos", "Proveedor"]
        for label in report_button_labels:
            btn = QPushButton(f"Reporte de {label}")
            btn.setFont(QFont("Area51 Industrial", 10))
            btn.setStyleSheet(self.sub_button_style())
            btn.setFixedSize(180, 40)
            btn.setVisible(False)
            btn.clicked.connect(self.select_report_button)
            self.menu_layout.addWidget(btn)
            self.report_buttons.append(btn)

        # Añadir el menú lateral al layout principal
        self.menu_widget.setLayout(self.menu_layout)
        self.main_layout.addWidget(self.menu_widget)

        # Área de contenido dinámico
        self.stacked_widget = QStackedWidget(self.central_widget)
        self.stacked_widget.setStyleSheet("background: transparent;")
        self.main_layout.addWidget(self.stacked_widget)

        self.selected_main_button = None

    def resize_background(self, event):
        self.background.setPixmap(
            QPixmap("LOGO.jpg").scaled(
                self.width(), self.height(), Qt.AspectRatioMode.KeepAspectRatioByExpanding
            )
        )
        self.background.setGeometry(0, 0, self.width(), self.height())
        super().resizeEvent(event)

    def select_button(self):
        button = self.sender()
        if self.selected_main_button and self.selected_main_button != button:
            self.selected_main_button.setStyleSheet(self.main_button_style())
            self.selected_main_button.setChecked(False)
        self.selected_main_button = button if button.isChecked() else None
        if button.isChecked():
            button.setStyleSheet(self.main_button_active_style())
            if button == self.btn_registros:
                self.toggle_sub_buttons(True)
                self.toggle_report_buttons(False)
            elif button == self.btn_reportes:
                self.toggle_report_buttons(True)
                self.toggle_sub_buttons(False)
            elif button == self.btn_ventas:
                self.load_venta_view()
                self.toggle_sub_buttons(False)
            elif button == self.btn_compras:
                self.load_compra_view()
                self.toggle_sub_buttons(False)
            else:
                self.toggle_sub_buttons(False)
                self.toggle_report_buttons(False)
        else:
            self.clear_selections()
    def load_compra_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.compra_view = RegistroCompras()  # Instancia de la clase del archivo proveedores.py
        self.compra_view.showMaximized() 
    def load_venta_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.venta_view = VentaWindow()  # Instancia de la clase del archivo proveedores.py
        self.venta_view.showMaximized() 
    def toggle_sub_buttons(self, visible):
        for btn in self.sub_buttons:
            btn.setVisible(visible)

    def toggle_report_buttons(self, visible):
        for btn in self.report_buttons:
            btn.setVisible(visible)

    def clear_selections(self):
        self.selected_main_button = None
        self.toggle_sub_buttons(False)
        self.toggle_report_buttons(False)
        for btn in [self.btn_registros, self.btn_ventas, self.btn_compras, self.btn_reportes]:
            btn.setChecked(False)
            btn.setStyleSheet(self.main_button_style())

    def mousePressEvent(self, event):
        # Detectar clics fuera de los botones
        if not self.top_button_layout.geometry().contains(event.pos()):
            self.clear_selections()

    def select_sub_button(self):
        """Resetea el color de los subbotones y ejecuta acciones específicas al presionarlos."""
        button = self.sender()

        # Restaurar el estilo de todos los subbotones a su estado original
        for sub_button in self.sub_buttons:
            sub_button.setStyleSheet(self.sub_button_style())

        # Opcional: Si necesitas ejecutar alguna acción adicional al presionar el subbotón
        print(f"Subbotón presionado: {button.text()}")

        # Cambiar el contenido dinámico según el subbotón presionado
        if button.text() == "Proveedor":
            self.load_proveedor_view()
        elif button.text() == "Cliente":
            self.load_cliente_view()
        elif button.text() == "Producto":
            self.load_producto_view()
        elif button.text() == "Personal":
            self.load_personal_view()


    def load_proveedor_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.proveedores_view = ProveedoresWindow()  # Instancia de la clase del archivo proveedores.py
        self.proveedores_view.show_window()  # Mostrar la vista actual
    def load_cliente_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.cliente_view = ClientesWindow()  # Instancia de la clase del archivo proveedores.py
        self.cliente_view.show_window()
    def load_producto_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.producto_view = ProductosWindow()  # Instancia de la clase del archivo proveedores.py
        self.producto_view.show_window()
    def load_personal_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.personal_view = PersonalWindow()  # Instancia de la clase del archivo proveedores.py
        self.personal_view.show_window() 


    def select_report_button(self):
        button = self.sender()

        # Restaurar el estilo de todos los botones de reporte a su estado original
        for report_button in self.report_buttons:
            report_button.setStyleSheet(self.sub_button_style())

        # Opcional: Si necesitas ejecutar alguna acción adicional al presionar el botón de reporte
        print(f"Botón de reporte presionado: {button.text()}")

        # Cambiar el contenido dinámico según el botón de reporte presionado
        if button.text() == "Reporte de Personal":
            self.load_reportepersonal_view()
        elif button.text() == "Reporte de Compras":
            self.load_reportecompra_view()  # Ajusta según corresponda
        elif button.text() == "Reporte de Ventas":
            self.load_reporteventa_view()  # Ajusta según corresponda
        elif button.text() == "Reporte de Clientes":
            self.load_reporteclientes_view()  # Ajusta según corresponda
        elif button.text() == "Reporte de Productos":
            self.load_reporteproductos_view()
        elif button.text() == "Reporte de Proveedor":
            self.load_reporteproveedor_view()  # Ajusta según corresponda
    def load_reporteproductos_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.reporteprod_view = ProductosApp()  # Instancia de la clase del archivo proveedores.py
        self.reporteprod_view.showMaximized()
    def load_reportepersonal_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.reportepersonal_view = EmpleadosApp()  # Instancia de la clase del archivo proveedores.py
        self.reportepersonal_view.showMaximized()
    def load_reportecompra_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.reportecompra_view = ComprasApp()  # Instancia de la clase del archivo proveedores.py
        self.reportecompra_view.show()
    def load_reporteventa_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.reporteventa_view = VentasApp()  # Instancia de la clase del archivo proveedores.py
        self.reporteventa_view.show()
    def load_reporteclientes_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.reporteclientes_view = ClientesApp()  # Instancia de la clase del archivo proveedores.py
        self.reporteclientes_view.showMaximized()
    def load_reporteproveedor_view(self):
        """Carga la ventana de gestión de proveedores."""
        self.reportepro_view = ProveedoresApp()  # Instancia de la clase del archivo proveedores.py
        self.reportepro_view.showMaximized()
    def main_button_style(self):
        return """
        QPushButton {
            background-color: transparent;
            color: black;
            border: none;
            border-bottom: 2px solid transparent;
        }
        QPushButton:hover {
            border-bottom: 2px solid black;
        }
        """

    def main_button_active_style(self):
        return """
        QPushButton {
            background-color: transparent;
            color: black;
            border: none;
            border-bottom: 2px solid black;
        }
        """

    def sub_button_style(self):
        return """
        QPushButton {
            background-color: white;
            color: black;
            border: none;
            text-align: left;
            padding-left: 10px;
        }
        QPushButton:hover {
            background-color: #f0f0f0;
        }
        """

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    window.showMaximized()
    sys.exit(app.exec())
