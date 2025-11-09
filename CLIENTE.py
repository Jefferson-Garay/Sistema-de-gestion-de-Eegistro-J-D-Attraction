import sys
import pymysql
from PyQt6.QtWidgets import *
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt


class ClientesWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gestión de Clientes")
        self.setGeometry(100, 100, 900, 600)
        self.setStyleSheet("background-color: #fff;")  # Fondo blanco

        # Establecer la conexión con la base de datos
        self.connection = self.verificar_conexion()

        if self.connection:
            self.cursor = self.connection.cursor()

        # Layout principal
        self.layout = QVBoxLayout()

        # Título de la ventana
        self.title_label = QLabel("Gestión de Clientes")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("""
            color: #333;
            font-size: 22px;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            font-weight: bold;
            margin-bottom: 20px;
        """)
        self.layout.addWidget(self.title_label)

        # Formulario para crear/editar clientes
        self.form_layout = QVBoxLayout()
        field_names = [
            "Nombre", "Apellido", "Sexo", "Teléfono",
            "Email", "Dirección", "Fecha de Registro (YYYY-MM-DD)"
        ]
        self.input_fields = []

        # Campos de texto
        for name in field_names:
            input_field = QLineEdit(self)
            input_field.setPlaceholderText(name)
            input_field.setStyleSheet(self.input_style())
            input_field.setFixedHeight(30)  # Reducir altura de los campos
            self.input_fields.append(input_field)
            self.form_layout.addWidget(input_field)

        self.layout.addLayout(self.form_layout)

        # Botones para gestionar clientes
        self.button_layout = QHBoxLayout()

        self.add_button = QPushButton("Registrar Cliente", self)
        self.add_button.setStyleSheet(self.button_style())
        self.add_button.setIcon(QIcon("add_icon.png"))  # Agrega tu icono aquí
        self.add_button.clicked.connect(self.register_cliente)
        self.button_layout.addWidget(self.add_button)

        self.edit_button = QPushButton("Editar Cliente", self)
        self.edit_button.setStyleSheet(self.button_style())
        self.edit_button.setIcon(QIcon("edit_icon.png"))  # Agrega tu icono aquí
        self.edit_button.clicked.connect(self.edit_cliente)
        self.button_layout.addWidget(self.edit_button)

        self.delete_button = QPushButton("Eliminar Cliente", self)
        self.delete_button.setStyleSheet(self.button_style())
        self.delete_button.setIcon(QIcon("delete_icon.png"))  # Agrega tu icono aquí
        self.delete_button.clicked.connect(self.delete_cliente)
        self.button_layout.addWidget(self.delete_button)

        self.clear_button = QPushButton("Limpiar", self)
        self.clear_button.setStyleSheet(self.button_style())
        self.clear_button.clicked.connect(self.clear_form_fields)
        self.button_layout.addWidget(self.clear_button)

        self.layout.addLayout(self.button_layout)

        # Tabla de clientes
        self.table = QTableWidget(self)
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID Cliente", "Nombre", "Apellido", "Sexo", "Teléfono",
            "Email", "Dirección", "Fecha de Registro"
        ])

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: transparent;
                border: none;
                font-size: 12px;
            }
            QHeaderView::section {
                background-color: transparent;
                padding: 8px;
                font-weight: bold;
                border: none;
            }
            QTableWidget::item {
                padding: 5px;
                border-bottom: 1px solid #ddd;
            }
            QTableWidget::item:selected {
                background-color: #e60000;
                color: white;
            }
        """)

        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.selectionModel().selectionChanged.connect(self.on_table_selection)
        self.layout.addWidget(self.table)

        # Mostrar la interfaz
        self.setLayout(self.layout)

        # Cargar los clientes desde la base de datos
        self.load_clientes()

    def input_style(self):
        return """
            QLineEdit {
                background-color: transparent;
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 5px;
                font-size: 12px;
                margin-bottom: 5px;
            }
            QLineEdit:focus {
                border: 1px solid #e60000;
            }
        """

    def button_style(self):
        return """
            QPushButton {
                background-color: #e60000;
                color: white;
                padding: 8px;
                font-size: 12px;
                border-radius: 5px;
                margin: 0 5px;
            }
            QPushButton:hover {
                background-color: #cc0000;
            }
        """

    def verificar_conexion(self):
        try:
            conexion = pymysql.connect(
                host='localhost',
                user='root',
                password='123456789',
                database='peluqueria'
            )
            print("Conexión exitosa a la base de datos.")
            return conexion
        except pymysql.MySQLError as e:
            print(f"Error al conectar a la base de datos: {e}")
            return None

    def load_clientes(self):
        if self.connection:
            self.cursor.execute("SELECT * FROM clientes")
            clientes = self.cursor.fetchall()
            self.table.setRowCount(len(clientes))
            for row, cliente in enumerate(clientes):
                for col, data in enumerate(cliente):
                    self.table.setItem(row, col, QTableWidgetItem(str(data)))

    def on_table_selection(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            for i, input_field in enumerate(self.input_fields):
                value = self.table.item(selected_row, i + 1).text()  # Saltar el ID Cliente
                input_field.setText(value)

    def register_cliente(self):
        try:
            values = [field.text() for field in self.input_fields]  # Tomar los campos excepto ID
            query = """
            INSERT INTO clientes (nombre, apellido, sexo, telefono, email, direccion, fecha_registro)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(query, values)
            self.connection.commit()
            QMessageBox.information(self, "Éxito", "Cliente registrado correctamente.")
            self.clear_form_fields()
            self.load_clientes()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al registrar el cliente: {e}")

    def edit_cliente(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            id_cliente = self.table.item(selected_row, 0).text()  # Obtener ID de la tabla
            values = [field.text() for field in self.input_fields] + [id_cliente]
            query = """
            UPDATE clientes
            SET nombre = %s, apellido = %s, sexo = %s, telefono = %s,
                email = %s, direccion = %s, fecha_registro = %s
            WHERE id_cliente = %s
            """
            self.cursor.execute(query, values)
            self.connection.commit()
            QMessageBox.information(self, "Éxito", "Cliente actualizado correctamente.")
            self.clear_form_fields()
            self.load_clientes()

    def delete_cliente(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            id_cliente = self.table.item(selected_row, 0).text()  # Obtener ID de la tabla
            query = "DELETE FROM clientes WHERE id_cliente = %s"
            self.cursor.execute(query, (id_cliente,))
            self.connection.commit()
            QMessageBox.information(self, "Éxito", "Cliente eliminado correctamente.")
            self.clear_form_fields()
            self.load_clientes()

    def clear_form_fields(self):
        for field in self.input_fields:
            field.clear()
    def show_window(self):
        """Mostrar la ventana de forma modal"""
        self.setModal(True)
        self.showMaximized()# La ventana será modal
        self.exec()


