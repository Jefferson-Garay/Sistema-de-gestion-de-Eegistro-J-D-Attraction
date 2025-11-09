import sys
import pymysql
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas  # Usar Matplotlib con Qt6
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QWidget, QTableWidget, QTableWidgetItem,
    QLineEdit, QPushButton, QLabel, QMessageBox, QFileDialog, QComboBox, QHBoxLayout,QDialog
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime


class VentasApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Reporte de Ventas")
        self.setGeometry(100, 100, 800, 600)

        # Estilos principales
        self.setStyleSheet("""
            QMainWindow { background-color: #FFFFFF; }
            QLabel { font-size: 24px; font-weight: bold; color: #D32F2F; }
            QLineEdit, QComboBox { background-color: #F1F1F1; border: 2px solid #333333; font-size: 16px; padding: 5px; }
            QPushButton { background-color: #D32F2F; color: white; font-size: 16px; border: 2px solid #D32F2F; padding: 10px; border-radius: 8px; margin: 5px; }
            QPushButton:hover { background-color: #B71C1C; }
            QTableWidget { background-color: #FFFFFF; border: 1px solid #333333; font-size: 14px; }
        """)

        # Configuración de la ventana principal
        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        # Etiqueta de título
        self.title_label = QLabel("Reporte de Ventas")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setFont(QFont("Lucida Calligraphy", 36, QFont.Weight.Bold))
        self.layout.addWidget(self.title_label)

        # Búsqueda
        search_layout = QHBoxLayout()
        self.search_bar = QLineEdit(self)
        self.search_bar.setPlaceholderText("Escriba su búsqueda...")
        self.column_selector = QComboBox(self)
        self.column_selector.addItems(["Todos", "ID Venta", "Vendedor", "Producto", "Fecha Venta", "Total"])
        self.search_button = QPushButton("Buscar", self)
        self.search_button.clicked.connect(self.search_ventas)
        search_layout.addWidget(self.column_selector)
        search_layout.addWidget(self.search_bar)
        search_layout.addWidget(self.search_button)
        self.layout.addLayout(search_layout)

        # Tabla de resultados
        self.table_widget = QTableWidget(self)
        self.table_widget.setColumnCount(7)
        self.table_widget.setHorizontalHeaderLabels(["ID Venta", "Vendedor", "Producto", "Cliente", "Cantidad", "Total", "Fecha"])
        self.layout.addWidget(self.table_widget)

        # Botones de acción
        button_layout = QHBoxLayout()
        self.load_button = QPushButton("Cargar Todas", self)
        self.load_button.clicked.connect(self.load_all_ventas)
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
        self.load_all_ventas()

        # Atributo para verificar si el gráfico está visible
        self.chart_visible = False

    def search_ventas(self):
        """Buscar ventas según el criterio seleccionado."""
        search_text = self.search_bar.text()
        selected_column = self.column_selector.currentText()

        column_map = {
            "ID Venta": "v.id_venta",
            "Vendedor": "e.nombre",
            "Producto": "p.nombre",
            "Fecha Venta": "v.fecha_venta",
            "Total": "v.total"
        }

        if selected_column == "Todos":
            query = f"""
            SELECT v.id_venta, e.nombre AS vendedor, p.nombre AS producto, dv.cantidad, c.nombre AS cliente, v.total, v.fecha_venta
            FROM ventas v
            JOIN empleados e ON v.id_empleado = e.id_empleado
            JOIN detalle_venta dv ON v.id_venta = dv.id_venta
            JOIN productos p ON dv.id_producto = p.id_producto
            JOIN clientes c ON v.id_cliente = c.id_cliente
            WHERE v.id_venta LIKE '%{search_text}%'
            OR e.nombre LIKE '%{search_text}%'
            OR p.nombre LIKE '%{search_text}%'
            OR c.nombre LIKE '%{search_text}%'
            OR v.total LIKE '%{search_text}%'
            """
        else:
            query = f"""
            SELECT v.id_venta, e.nombre AS vendedor, p.nombre AS producto, dv.cantidad, c.nombre AS cliente, v.total, v.fecha_venta
            FROM ventas v
            JOIN empleados e ON v.id_empleado = e.id_empleado
            JOIN detalle_venta dv ON v.id_venta = dv.id_venta
            JOIN productos p ON dv.id_producto = p.id_producto
            JOIN clientes c ON v.id_cliente = c.id_cliente
            WHERE {column_map[selected_column]} LIKE '%{search_text}%'
            """

        try:
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                self.update_table(results)
        except Exception as e:
            self.show_error(f"Error al realizar la búsqueda: {e}")

    def load_all_ventas(self):
        """Cargar todas las ventas."""
        query = """
        SELECT v.id_venta, e.nombre AS vendedor, p.nombre AS producto, c.nombre AS cliente,dv.cantidad,  v.total, v.fecha_venta
        FROM ventas v
        JOIN empleados e ON v.id_empleado = e.id_empleado
        JOIN detalle_venta dv ON v.id_venta = dv.id_venta
        JOIN productos p ON dv.id_producto = p.id_producto
        JOIN clientes c ON v.id_cliente = c.id_cliente
        """
        try:
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                self.update_table(results)
        except Exception as e:
            self.show_error(f"Error al cargar las ventas: {e}")

    def update_table(self, data):
        """Actualizar la tabla con los datos obtenidos."""
        self.table_widget.setRowCount(len(data))
        for row, venta in enumerate(data):
            for col, value in enumerate(venta):
                self.table_widget.setItem(row, col, QTableWidgetItem(str(value)))


    def export_to_pdf(self):
        """Exportar la tabla de ventas como un archivo PDF bien formateado con ajuste de ancho y paginación."""
        # Obtener el nombre del archivo para guardar
        file_path, _ = QFileDialog.getSaveFileName(self, "Guardar como PDF", "", "PDF Files (*.pdf)")
        if not file_path:
            return  # Si el usuario cancela, no hacemos nada

        # Crear documento PDF
        doc = SimpleDocTemplate(file_path, pagesize=letter)
        elements = []

        # Estilo para el título
        styles = getSampleStyleSheet()
        title_style = styles["Title"]
        title_style.textColor = colors.HexColor("#8B0000")  # Rojo oscuro
        title_style.fontName = "Helvetica-Bold"
        title_style.fontSize = 18

        # Agregar título al PDF
        title = Paragraph("Reporte de Ventas", title_style)
        elements.append(title)
        elements.append(Paragraph("<br/>"))

        # Crear los datos de la tabla
        data = []
        headers = ["ID Venta", "Vendedor", "Producto", "Cliente", "Cantidad", "Total", "Fecha"]
        data.append(headers)

        # Rellenar los datos de la tabla con los valores actuales de la tabla en la interfaz
        for row in range(self.table_widget.rowCount()):
            row_data = []
            for col in range(self.table_widget.columnCount()):
                value = self.table_widget.item(row, col).text() if self.table_widget.item(row, col) else ""
                row_data.append(value)
            data.append(row_data)

        # Crear la tabla
        table = Table(data)

        # Estilo de la tabla
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.red),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
        ])
        table.setStyle(style)

        # Agregar la tabla al documento
        elements.append(table)

        # Construir el documento PDF
        doc.build(elements)

        # Mensaje de éxito
        QMessageBox.information(self, "Éxito", "PDF exportado exitosamente!")

    def show_error(self, message):
        """Mostrar un cuadro de diálogo con un mensaje de error."""
        QMessageBox.critical(self, "Error", message)

    def generate_statistics(self):
        """Generar gráficos estadísticos de ventas por producto y empleado."""
        try:
            # Gráfico de barras horizontal (ventas por producto)
            productos = []
            cantidades = []
            with self.db_connection.cursor() as cursor:
                query_producto = """
                SELECT p.nombre, SUM(dv.cantidad) as cantidad_total
                FROM detalle_venta dv
                JOIN productos p ON dv.id_producto = p.id_producto
                GROUP BY p.nombre
                """
                cursor.execute(query_producto)
                results_producto = cursor.fetchall()
                productos = [row[0] for row in results_producto]
                cantidades = [row[1] for row in results_producto]

            # Gráfico de pastel (ventas por empleado)
            empleados = []
            ventas = []
            with self.db_connection.cursor() as cursor:
                query_empleado = """
                SELECT e.nombre, SUM(v.total) as total_ventas
                FROM ventas v
                JOIN empleados e ON v.id_empleado = e.id_empleado
                GROUP BY e.nombre
                """
                cursor.execute(query_empleado)
                results_empleado = cursor.fetchall()
                empleados = [row[0] for row in results_empleado]
                ventas = [row[1] for row in results_empleado]

            # Crear el gráfico de estadísticas
            figure, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))

            # Configurar el gráfico de barras horizontal
            ax1.barh(productos, cantidades, color='#B71C1C')
            ax1.set_xlabel("Cantidad Vendida")
            ax1.set_ylabel("Producto")
            ax1.set_title("Ventas por Producto")

            # Configurar el gráfico de pastel
            ax2.pie(ventas, labels=empleados, autopct='%1.1f%%', startangle=90, colors=plt.cm.Paired.colors)
            ax2.axis('equal')
            ax2.set_title("Ventas por Empleado")

            # Crear el canvas para mostrar el gráfico en la interfaz
            canvas = FigureCanvas(figure)

            # Si existe un gráfico previo, eliminarlo
            if hasattr(self, 'chart_canvas'):
                self.chart_canvas.deleteLater()

            # Agregar el nuevo gráfico al layout
            self.chart_canvas = canvas
            self.layout.insertWidget(self.layout.count() - 1, self.chart_canvas)

        except Exception as e:
            self.show_error(f"Error al generar estadísticas: {e}")


    def toggle_statistics(self):
        """Alternar la visibilidad del gráfico de estadísticas y ocultar/mostrar otros elementos."""
        if self.chart_visible:
            # Eliminar el gráfico de la ventana
            if hasattr(self, 'chart_canvas'):
                self.chart_canvas.deleteLater()  # Eliminar el canvas del layout
                del self.chart_canvas  # Eliminar la referencia al canvas gráfico

            # Mostrar la tabla y la búsqueda nuevamente
            self.table_widget.setVisible(True)
            self.search_bar.setVisible(True)
            self.column_selector.setVisible(True)
            self.search_button.setVisible(True)

            # Mostrar nuevamente todos los botones
            self.load_button.setVisible(True)
            self.export_button.setVisible(True)

            # Cambiar el texto del botón
            self.stats_button.setText("Reporte Estadístico")

            self.chart_visible = False
        else:
            # Ocultar la tabla y la búsqueda antes de mostrar los gráficos
            self.table_widget.setVisible(False)
            self.search_bar.setVisible(False)
            self.column_selector.setVisible(False)
            self.search_button.setVisible(False)

            # Ocultar los demás botones
            self.load_button.setVisible(False)
            self.export_button.setVisible(False)

            # Generar y mostrar el gráfico
            self.generate_statistics()

            # Cambiar el texto del botón
            self.stats_button.setText("Ocultar Reporte Estadístico")

            self.chart_visible = True


    def show_window(self):
            """Mostrar la ventana de forma modal"""
            self.setModal(True)
            self.showMaximized()# La ventana será modal
            self.exec()
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VentasApp()
    window.show()
    sys.exit(app.exec())
