import sys
import pymysql
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QWidget, QTableWidget, QTableWidgetItem,
    QLineEdit, QPushButton, QLabel, QMessageBox, QFileDialog, QComboBox, QHBoxLayout,QDialog
)
from PyQt6.QtGui import QFont, QPalette, QColor
from PyQt6.QtCore import Qt
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

class ProductosApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Reportes de Productos - Peluquería")
        self.setGeometry(100, 100, 800, 600)

        # Establecer estilos principales
        self.setStyleSheet("""
            QMainWindow {
                background-color: #FFFFFF;
            }
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #D32F2F;  /* Color rojo intenso */
            }
            QLineEdit, QComboBox {
                background-color: #F1F1F1;
                border: 2px solid #333333;
                font-size: 16px;
                padding: 5px;
            }
            QPushButton {
                background-color: #D32F2F;
                color: white;
                font-size: 16px;
                border: 2px solid #D32F2F;
                padding: 10px;
                border-radius: 8px;
                margin: 5px;
            }
            QPushButton:hover {
                background-color: #B71C1C;
            }
            QTableWidget {
                background-color: #FFFFFF;
                border: 1px solid #333333;
                font-size: 14px;
            }
        """)

        # Crear widget central y layout
        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        # Etiqueta de título
        self.title_label = QLabel("Reporte de Productos")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setFont(QFont("Lucida Calligraphy", 36, QFont.Weight.Bold))  # Fuente caligráfica y estilizada
        self.title_label.setStyleSheet("""
            color: #8B0000;  /* Rojo oscuro para un toque elegante */
            padding: 10px;  /* Espaciado interno */
            letter-spacing: 3px;  /* Espaciado entre letras */
            text-transform: uppercase;  /* Texto en mayúsculas para más presencia */
            text-shadow: 2px 2px #FFC0CB;  /* Sombra ligera en rosa */
        """)
        self.layout.addWidget(self.title_label)

        # Layout de búsqueda
        search_layout = QHBoxLayout()
        self.search_bar = QLineEdit(self)
        self.search_bar.setPlaceholderText("Escriba su búsqueda...")
        self.column_selector = QComboBox(self)
        self.column_selector.addItems(["Todos", "Nombre", "Precio", "Stock", "Descuento"])
        self.search_button = QPushButton("Buscar", self)
        self.search_button.clicked.connect(self.search_productos)
        search_layout.addWidget(self.column_selector)
        search_layout.addWidget(self.search_bar)
        search_layout.addWidget(self.search_button)
        self.layout.addLayout(search_layout)

        # Tabla para mostrar los resultados de productos
        self.table_widget = QTableWidget(self)
        self.table_widget.setColumnCount(8)
        self.table_widget.setHorizontalHeaderLabels([
            "ID Producto", "Categoria", "Marca", "Nombre", "Precio", "Cantidad Stock", "Descuento", "Punto Reorden"
        ])
        self.layout.addWidget(self.table_widget)

        # Botones de acción
        self.load_button = QPushButton("Cargar Todos", self)
        self.load_button.clicked.connect(self.load_all_productos)
        self.export_button = QPushButton("Exportar como PDF", self)
        self.export_button.clicked.connect(self.export_to_pdf)
        self.layout.addWidget(self.load_button)
        self.layout.addWidget(self.export_button)

        # Establecer la conexión a la base de datos
        self.db_connection = pymysql.connect(
            host='localhost', user='root', password='123456789', database='peluqueria'
        )

        # Cargar todos los productos al iniciar
        self.load_all_productos()

        self.show()

    def search_productos(self):
        """Buscar productos en una columna seleccionada."""
        search_text = self.search_bar.text()
        selected_column = self.column_selector.currentText()

        # Construir consulta con JOIN para obtener los nombres de Marca y Categoria
        column_map = {
            "Nombre": "productos.nombre",
            "Precio": "productos.precio",
            "Stock": "productos.cantidad_stock",
            "Descuento": "productos.descuento"
        }

        if selected_column == "Todos":
            query = f"""
            SELECT productos.id_producto, categorias.nombre AS categoria, marcas.nombre AS marca, productos.nombre, 
                productos.precio, productos.cantidad_stock, productos.descuento, productos.punto_reorden
            FROM productos
            JOIN categorias ON productos.id_categoria = categorias.id_categoria
            JOIN marcas ON productos.id_marca = marcas.id_marca
            WHERE productos.nombre LIKE '%{search_text}%' 
            OR productos.precio LIKE '%{search_text}%' 
            OR productos.cantidad_stock LIKE '%{search_text}%' 
            OR productos.descuento LIKE '%{search_text}%'
            """
        else:
            query = f"""
            SELECT productos.id_producto, categorias.nombre AS categoria, marcas.nombre AS marca, productos.nombre, 
                productos.precio, productos.cantidad_stock, productos.descuento, productos.punto_reorden
            FROM productos
            JOIN categorias ON productos.id_categoria = categorias.id_categoria
            JOIN marcas ON productos.id_marca = marcas.id_marca
            WHERE {column_map[selected_column]} LIKE '%{search_text}%'
            """

        try:
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                self.update_table(results)
        except Exception as e:
            self.show_error(f"Error al realizar la búsqueda: {e}")

    def load_all_productos(self):
        """Cargar todos los productos."""
        query = """
        SELECT productos.id_producto, categoria_productos.nombre AS categoria, marca_productos.nombre AS marca, productos.nombre, 
               productos.precio, productos.cantidad_stock, productos.descuento, productos.punto_reorden
        FROM productos
        JOIN categoria_productos ON productos.id_categoria = categoria_productos.id_categoria
        JOIN marca_productos ON productos.id_marca = marca_productos.id_marca
        """
        try:
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                self.update_table(results)
        except Exception as e:
            self.show_error(f"Error al cargar los productos: {e}")

    def update_table(self, data):
        """Actualizar la tabla con los resultados de la base de datos."""
        self.table_widget.setRowCount(len(data))
        for row, producto in enumerate(data):
            for col, value in enumerate(producto):
                self.table_widget.setItem(row, col, QTableWidgetItem(str(value)))

    def export_to_pdf(self):
        """Exportar la tabla de productos como un archivo PDF bien formateado con ajuste de ancho y paginación."""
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
        title = Paragraph("Reporte de Productos", title_style)
        elements.append(title)
        elements.append(Paragraph("<br/><br/>", styles["Normal"]))  # Espacio

        # Obtener datos de la tabla
        data = [["ID", "Categoria", "Marca", "Nombre", "Precio", "Stock", "Descuento", "Reorden"]]  # Encabezados
        for row in range(self.table_widget.rowCount()):
            data.append([
                self.table_widget.item(row, col).text() if self.table_widget.item(row, col) else ""
                for col in range(self.table_widget.columnCount())
            ])

        # Ajustar el ancho de las columnas dinámicamente según el contenido
        col_widths = [doc.width / 20.0, doc.width / 7.0, doc.width / 10.0, doc.width / 5.0, doc.width / 8.0, doc.width / 8.0, doc.width / 9.0, doc.width / 9.0]
        for col in range(len(data[0])):
            max_width = max(len(str(data[row][col])) for row in range(len(data)))
            col_widths.append(doc.width / len(data[0]) + max_width * 1.5)  # Ajuste dinámico para cada columna

        # Crear tabla en PDF
        table = Table(data, colWidths=col_widths)

        # Estilo de la tabla
        table_style = TableStyle([
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("BACKGROUND", (0, 0), (-1, 0), colors.red),  # Color de fondo de la cabecera
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),  # Centrado de los datos
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),  # Fuente de la cabecera
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),  # Fuente para el contenido
            ("FONTSIZE", (0, 0), (-1, 0), 10),  # Tamaño de la fuente en la cabecera
            ("FONTSIZE", (0, 1), (-1, -1), 8),  # Tamaño de la fuente en el contenido
            ("BOTTOMPADDING", (0, 0), (-1, 0), 12),  # Espacio debajo de la cabecera
            ("TOPPADDING", (0, 0), (-1, -1), 6),  # Espacio arriba de las celdas
            ("LEFTPADDING", (0, 0), (-1, -1), 6),  # Espacio a la izquierda
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),  # Espacio a la derecha
            ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),  # Fondo blanco para las filas de datos
            ("GRID", (0, 0), (-1, -1), 1, colors.black),  # Bordes alrededor de las celdas
        ])
        table.setStyle(table_style)

        # Agregar la tabla al documento
        elements.append(table)

        # Guardar el archivo PDF
        doc.build(elements)
        self.show_message("El reporte se ha guardado exitosamente como PDF.")
    def show_error(self, message):
        """Mostrar un mensaje de error."""
        QMessageBox.critical(self, "Error", message)

    def show_message(self, message):
        """Mostrar un mensaje de éxito."""
        QMessageBox.information(self, "Éxito", message)
    def show_window(self):
        """Mostrar la ventana de forma modal"""
        self.setModal(True)
        self.showMaximized()# La ventana será modal
        self.exec()
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ProductosApp()
    sys.exit(app.exec())

