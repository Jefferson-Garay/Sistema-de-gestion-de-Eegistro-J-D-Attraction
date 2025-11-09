import sys
import pymysql
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas  # Usar Matplotlib con Qt6
from PyQt6.QtWidgets import (
    QApplication, QSpacerItem, QSizePolicy, QMainWindow, QVBoxLayout, QWidget, QTableWidget, QTableWidgetItem,
    QLineEdit, QPushButton, QLabel, QMessageBox, QFileDialog, QComboBox, QHBoxLayout,QDialog
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime

class ComprasApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Reporte de Compras")
        self.setGeometry(100, 100, 800, 600)

        # Estilos principales
        self.setStyleSheet("""
            QMainWindow { background-color: #FFFFFF; }
            QLabel { font-size: 24px; font-weight: bold; color: #B71C1C; }
            QLineEdit, QComboBox { background-color: #F1F1F1; border: 2px solid #333333; font-size: 16px; padding: 5px; }
            QPushButton { background-color: #B71C1C; color: white; font-size: 16px; border: 2px solid #B71C1C; padding: 10px; border-radius: 8px; margin: 5px; }
            QPushButton:hover { background-color: #D32F2F; }
            QTableWidget { background-color: #FFFFFF; border: 1px solid #333333; font-size: 14px; }
        """)

        # Configuración de la ventana principal
        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        # Etiqueta de título
        self.title_label = QLabel("Reporte de Compras")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setFont(QFont("Lucida Calligraphy", 36, QFont.Weight.Bold))
        self.layout.addWidget(self.title_label)

        # Búsqueda
        search_layout = QHBoxLayout()
        self.search_bar = QLineEdit(self)
        self.search_bar.setPlaceholderText("Escriba su búsqueda...")
        self.column_selector = QComboBox(self)
        self.column_selector.addItems(["Todos", "ID Compra", "Proveedor", "Producto", "Cantidad", "Total", "Fecha"])
        self.search_button = QPushButton("Buscar", self)
        self.search_button.clicked.connect(self.search_compras)
        search_layout.addWidget(self.column_selector)
        search_layout.addWidget(self.search_bar)
        search_layout.addWidget(self.search_button)
        self.layout.addLayout(search_layout)

        # Tabla de resultados
        self.table_widget = QTableWidget(self)
        self.table_widget.setColumnCount(6)
        self.table_widget.setHorizontalHeaderLabels(["ID Compra", "Proveedor", "Producto", "Cantidad", "Total", "Fecha"])
        self.layout.addWidget(self.table_widget)

        # Spacer para mantener los botones en la parte inferior
        self.spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.layout.addItem(self.spacer)

        # Botones de acción
        button_layout = QHBoxLayout()
        self.load_button = QPushButton("Cargar Todas", self)
        self.load_button.clicked.connect(self.load_all_compras)
        self.export_button = QPushButton("Exportar como PDF", self)
        self.export_button.clicked.connect(self.export_to_pdf)
        self.stats_button = QPushButton("Reporte Estadístico", self)
        self.stats_button.clicked.connect(self.toggle_statistics)
        button_layout.addWidget(self.load_button)
        button_layout.addWidget(self.export_button)
        button_layout.addWidget(self.stats_button)
        self.layout.addLayout(button_layout)

        # Conexión a la base de datos
        try:
            self.db_connection = pymysql.connect(
                host='localhost', user='root', password='123456789', database='peluqueria'
            )
        except pymysql.MySQLError as e:
            self.show_error(f"Error al conectar a la base de datos: {e}")
            sys.exit()

        # Cargar datos iniciales
        self.load_all_compras()

        # Atributo para verificar si el gráfico está visible
        self.chart_visible = False
        self.chart_canvas = None  # Se usará para almacenar el canvas del gráfico

# El resto de tu código sigue igual
  # Se usará para almacenar el canvas del gráfico

    def search_compras(self):
        """Buscar compras según el criterio seleccionado."""
        search_text = self.search_bar.text()
        selected_column = self.column_selector.currentText()

        column_map = {
            "ID Compra": "c.id_compra",
            "Proveedor": "p.razon_social",
            "Producto": "pr.nombre",
            "Fecha Compra": "c.fecha_compra",
            "Total": "c.total"
        }

        if selected_column == "Todos":
            query = f"""
            SELECT c.id_compra, p.razon_social AS proveedor, pr.nombre AS producto, dc.cantidad, c.total, c.fecha_compra
            FROM compras c
            JOIN proveedores p ON c.id_proveedor = p.id_proveedor
            JOIN detalle_compra dc ON c.id_compra = dc.id_compra
            JOIN productos pr ON dc.id_producto = pr.id_producto
            WHERE c.id_compra LIKE '%{search_text}%'
            OR p.nombre LIKE '%{search_text}%'
            OR pr.nombre LIKE '%{search_text}%'
            OR c.total LIKE '%{search_text}%'
            """
        else:
            query = f"""
            SELECT c.id_compra, p.razon_social AS proveedor, pr.nombre AS producto, dc.cantidad, c.total, c.fecha_compra
            FROM compras c
            JOIN proveedores p ON c.id_proveedor = p.id_proveedor
            JOIN detalle_compra dc ON c.id_compra = dc.id_compra
            JOIN productos pr ON dc.id_producto = pr.id_producto
            WHERE {column_map[selected_column]} LIKE '%{search_text}%'
            """

        try:
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                self.update_table(results)
        except Exception as e:
            self.show_error(f"Error al realizar la búsqueda: {e}")

    def load_all_compras(self):
        """Cargar todas las compras."""
        query = """
        SELECT c.id_compra, p.razon_social AS proveedor, pr.nombre AS producto, dc.cantidad, c.total, c.fecha_compra
        FROM compras c
        JOIN proveedores p ON c.id_proveedor = p.id_proveedor
        JOIN detalle_compra dc ON c.id_compra = dc.id_compra
        JOIN productos pr ON dc.id_producto = pr.id_producto
        """
        try:
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                self.update_table(results)
        except Exception as e:
            self.show_error(f"Error al cargar las compras: {e}")

    def update_table(self, data):
        """Actualizar la tabla con los datos obtenidos."""
        self.table_widget.setRowCount(len(data))
        for row, compra in enumerate(data):
            for col, value in enumerate(compra):
                self.table_widget.setItem(row, col, QTableWidgetItem(str(value)))

    def export_to_pdf(self):
        """Exportar la tabla a un archivo PDF."""
        file_path, _ = QFileDialog.getSaveFileName(self, "Guardar Reporte", "", "PDF Files (*.pdf)")
        if not file_path:
            return

        try:
            doc = SimpleDocTemplate(file_path, pagesize=letter)
            elements = []

            elements.append(Paragraph("Reporte de Compras", getSampleStyleSheet()["Title"]))

            query = """
            SELECT c.id_compra, p.razon_social AS proveedor, pr.nombre AS producto, dc.cantidad, c.total, c.fecha_compra
            FROM compras c
            JOIN proveedores p ON c.id_proveedor = p.id_proveedor
            JOIN detalle_compra dc ON c.id_compra = dc.id_compra
            JOIN productos pr ON dc.id_producto = pr.id_producto
            """
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                data = cursor.fetchall()

            table_data = [["ID Compra", "Proveedor", "Producto", "Cantidad","Total", "Fecha"]] + list(data)
            table = Table(table_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#B71C1C")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), "Helvetica-Bold"),
                ('FONTNAME', (0, 1), (-1, -1), "Helvetica"),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            elements.append(table)
            doc.build(elements)

            QMessageBox.information(self, "Éxito", "El reporte se ha exportado correctamente.")
        except Exception as e:
            self.show_error(f"Error al exportar el PDF: {e}")
    def toggle_statistics(self):
        """Mostrar/ocultar estadísticas y actualizar la interfaz de usuario."""
        if self.chart_visible:
            # Ocultar gráfico y restaurar la visibilidad de los elementos
            self.chart_canvas.deleteLater()  # Eliminar el gráfico
            self.chart_visible = False

            # Mostrar los elementos de búsqueda, tabla, y exportación
            self.search_bar.setVisible(True)
            self.column_selector.setVisible(True)
            self.search_button.setVisible(True)
            self.table_widget.setVisible(True)
            self.export_button.setVisible(True)
            self.load_button.setVisible(True)
            self.stats_button.setText("Reporte Estadístico")  # Cambiar texto del botón

        else:
            # Mostrar estadísticas (gráfico)
            self.show_statistics()

            # Ocultar los elementos de búsqueda, tabla y exportación
            self.search_bar.setVisible(False)
            self.column_selector.setVisible(False)
            self.search_button.setVisible(False)
            self.table_widget.setVisible(False)
            self.export_button.setVisible(False)
            self.load_button.setVisible(False)

            # Cambiar el texto del botón a "Ocultar Reporte"
            self.stats_button.setText("Ocultar Reporte")


    def show_statistics(self):
        """Mostrar las estadísticas en un gráfico."""
        try:
            query = """
            SELECT c.fecha_compra, SUM(c.total)
            FROM compras c
            GROUP BY c.fecha_compra
            """
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                data = cursor.fetchall()

            dates = [item[0] for item in data]
            totals = [item[1] for item in data]

            fig, ax = plt.subplots()
            ax.plot(dates, totals, marker='o', color='red')
            ax.set(xlabel='Fecha', ylabel='Total Comprado', title='Compras por Fecha')
            ax.grid(True)

            self.chart_canvas = FigureCanvas(fig)
            self.chart_layout = QHBoxLayout()
            self.chart_layout.addWidget(self.chart_canvas, alignment=Qt.AlignmentFlag.AlignCenter)
            self.layout.insertLayout(1, self.chart_layout)
            self.layout.addWidget(self.chart_canvas)
            self.chart_visible = True
            self.stats_button.setText("Ocultar Reporte")
        except Exception as e:
            self.show_error(f"Error al generar estadísticas: {e}")

    def show_error(self, message):
        """Mostrar un mensaje de error."""
        QMessageBox.critical(self, "Error", message)
    def show_window(self):
        """Mostrar la ventana de forma modal"""
        self.setModal(True)
        self.show()# La ventana será modal
        self.exec()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ComprasApp()
    window.show()
    sys.exit(app.exec())
