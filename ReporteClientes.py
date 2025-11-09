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

class ClientesApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Reportes de Clientes - Peluquería")
        self.setGeometry(100, 100, 900, 600)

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
        self.title_label = QLabel("Reporte de Clientes")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setFont(QFont("Lucida Calligraphy", 36, QFont.Weight.Bold))  # Fuente caligráfica y estilizada
        self.title_label.setStyleSheet("""
            color: #8B0000;  /* Rojo oscuro */
            padding: 10px;
            letter-spacing: 3px;
            text-transform: uppercase;
            text-shadow: 2px 2px #FFC0CB;  /* Sombra ligera */
        """)
        self.layout.addWidget(self.title_label)

        # Layout de búsqueda
        search_layout = QHBoxLayout()
        self.search_bar = QLineEdit(self)
        self.search_bar.setPlaceholderText("Escriba su búsqueda...")
        self.column_selector = QComboBox(self)
        self.column_selector.addItems(["Todos", "Nombre", "Apellido", "Sexo", "Teléfono", "Email", "Dirección"])
        self.search_button = QPushButton("Buscar", self)
        self.search_button.clicked.connect(self.search_clients)
        search_layout.addWidget(self.column_selector)
        search_layout.addWidget(self.search_bar)
        search_layout.addWidget(self.search_button)
        self.layout.addLayout(search_layout)

        # Tabla para mostrar los resultados de clientes
        self.table_widget = QTableWidget(self)
        self.table_widget.setColumnCount(8)
        self.table_widget.setHorizontalHeaderLabels(["ID", "Nombre", "Apellido", "Sexo", "Teléfono", "Email", "Dirección", "Fecha Registro"])
        self.layout.addWidget(self.table_widget)

        # Botones de acción
        self.load_button = QPushButton("Cargar Todos", self)
        self.load_button.clicked.connect(self.load_all_clients)
        self.export_button = QPushButton("Exportar como PDF", self)
        self.export_button.clicked.connect(self.export_to_pdf)
        self.layout.addWidget(self.load_button)
        self.layout.addWidget(self.export_button)

        # Establecer la conexión a la base de datos
        self.db_connection = pymysql.connect(
            host='localhost', user='root', password='123456789', database='peluqueria'
        )

        # Cargar todos los clientes al iniciar
        self.load_all_clients()

        self.show()

    def search_clients(self):
        """Buscar clientes en una columna seleccionada."""
        search_text = self.search_bar.text()
        selected_column = self.column_selector.currentText()

        # Construir consulta
        column_map = {
            "Nombre": "nombre",
            "Apellido": "apellido",
            "Sexo": "sexo",
            "Teléfono": "telefono",
            "Email": "email",
            "Dirección": "direccion"
        }

        if selected_column == "Todos":
            query = f"""
            SELECT * FROM clientes 
            WHERE nombre LIKE '%{search_text}%' 
            OR apellido LIKE '%{search_text}%' 
            OR sexo LIKE '%{search_text}%' 
            OR telefono LIKE '%{search_text}%' 
            OR email LIKE '%{search_text}%' 
            OR direccion LIKE '%{search_text}%'
            """
        else:
            query = f"SELECT * FROM clientes WHERE {column_map[selected_column]} LIKE '%{search_text}%'"

        try:
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                self.update_table(results)
        except Exception as e:
            self.show_error(f"Error al realizar la búsqueda: {e}")

    def load_all_clients(self):
        """Cargar todos los clientes."""
        query = "SELECT * FROM clientes"
        try:
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                self.update_table(results)
        except Exception as e:
            self.show_error(f"Error al cargar los clientes: {e}")

    def update_table(self, data):
        """Actualizar la tabla con los resultados de la base de datos."""
        self.table_widget.setRowCount(len(data))
        for row, cliente in enumerate(data):
            for col, value in enumerate(cliente):
                self.table_widget.setItem(row, col, QTableWidgetItem(str(value)))

    # Exportar a PDF (el método existente sigue siendo compatible)
    def export_to_pdf(self):
        """Exportar la tabla de proveedores como un archivo PDF bien formateado con ajuste de ancho y paginación."""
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
        title = Paragraph("Reporte de Proveedores", title_style)
        elements.append(title)
        elements.append(Paragraph("<br/><br/>", styles["Normal"]))  # Espacio

        # Obtener datos de la tabla
        data = [["ID", "Nombre", "Apellido", "Sexo", "Teléfono", "Email", "Dirección", "Fecha Registro"]]  # Encabezados
        for row in range(self.table_widget.rowCount()):
            data.append([
                self.table_widget.item(row, col).text() if self.table_widget.item(row, col) else ""
                for col in range(self.table_widget.columnCount())
            ])

        # Ajustar anchos de columnas dinámicamente según contenido
        column_widths = [max(len(str(row[col])) for row in data) * 6 for col in range(len(data[0]))]
        max_width = letter[0] - 50  # Ancho máximo disponible en la página
        scale_factor = min(max_width / sum(column_widths), 1)  # Escalar si excede el ancho
        column_widths = [w * scale_factor for w in column_widths]

        # Crear tabla con estilo
        table = Table(data, colWidths=column_widths)
        table_style = TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D32F2F")),  # Fondo rojo oscuro para encabezados
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),  # Texto blanco en encabezados
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),  # Alinear al centro
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),  # Fuente para encabezados
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),  # Fuente para el resto
            ("FONTSIZE", (0, 0), (-1, -1), 10),  # Tamaño de fuente
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),  # Líneas de la tabla
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F9F9F9")),  # Fondo claro para filas
        ])
        table.setStyle(table_style)

        # Manejar paginación automática
        elements.append(table)

        # Generar PDF
        try:
            doc.build(elements)
            QMessageBox.information(self, "Éxito", f"El reporte se ha exportado exitosamente")
        except Exception as e:
            self.show_error(f"No se pudo exportar el PDF: {e}")
            
    def show_error(self, message):
        """Mostrar un mensaje de error."""
        QMessageBox.critical(self, "Error", message)
    def show_window(self):
        """Mostrar la ventana de forma modal"""
        self.setModal(True)
        self.showMaximized()# La ventana será modal
        self.exec()
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ClientesApp()
    sys.exit(app.exec())

