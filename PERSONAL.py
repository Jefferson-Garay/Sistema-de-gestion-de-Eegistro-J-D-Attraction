import sys
import pymysql
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

class PersonalWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gestión de Personal")
        self.setGeometry(100, 100, 900, 600)
        self.setStyleSheet("background-color: #fff;")  # Fondo blanco

        # Establecer la conexión con la base de datos
        self.connection = self.verificar_conexion()

        if self.connection:
            self.cursor = self.connection.cursor()

        # Layout principal
        self.layout = QVBoxLayout()

        # Título de la ventana
        self.title_label = QLabel("Gestión de Personal")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("""
            color: #333;
            font-size: 22px;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            font-weight: bold;
            margin-bottom: 20px;
        """)
        self.layout.addWidget(self.title_label)

        # Formulario para crear/editar personal
        self.form_layout = QVBoxLayout()
        
        self.nombre_input = QLineEdit(self)
        self.nombre_input.setPlaceholderText("Nombre")
        self.nombre_input.setStyleSheet(self.input_style())
        self.nombre_input.setFixedHeight(30)
        self.form_layout.addWidget(self.nombre_input)
        
        self.apellido_input = QLineEdit(self)
        self.apellido_input.setPlaceholderText("Apellido")
        self.apellido_input.setStyleSheet(self.input_style())
        self.apellido_input.setFixedHeight(30)
        self.form_layout.addWidget(self.apellido_input)
        
        self.sexo_input = QLineEdit(self)
        self.sexo_input.setPlaceholderText("Sexo")
        self.sexo_input.setStyleSheet(self.input_style())
        self.sexo_input.setFixedHeight(30)
        self.form_layout.addWidget(self.sexo_input)

        self.rol_input = QLineEdit(self)
        self.rol_input.setPlaceholderText("Rol")
        self.rol_input.setStyleSheet(self.input_style())
        self.rol_input.setFixedHeight(30)
        self.form_layout.addWidget(self.rol_input)

        self.edad_input = QLineEdit(self)
        self.edad_input.setPlaceholderText("Edad")
        self.edad_input.setStyleSheet(self.input_style())
        self.edad_input.setFixedHeight(30)
        self.form_layout.addWidget(self.edad_input)

        self.telefono_input = QLineEdit(self)
        self.telefono_input.setPlaceholderText("Teléfono")
        self.telefono_input.setStyleSheet(self.input_style())
        self.telefono_input.setFixedHeight(30)
        self.form_layout.addWidget(self.telefono_input)

        self.fecha_nacimiento_input = QLineEdit(self)
        self.fecha_nacimiento_input.setPlaceholderText("Fecha de Nacimiento (YYY-MMM-DDD)")
        self.fecha_nacimiento_input.setStyleSheet(self.input_style())
        self.fecha_nacimiento_input.setFixedHeight(30)
        self.form_layout.addWidget(self.fecha_nacimiento_input)

        self.direccion_input = QLineEdit(self)
        self.direccion_input.setPlaceholderText("Dirección")
        self.direccion_input.setStyleSheet(self.input_style())
        self.direccion_input.setFixedHeight(30)
        self.form_layout.addWidget(self.direccion_input)

        self.fecha_inicio_input = QLineEdit(self)
        self.fecha_inicio_input.setPlaceholderText("Fecha de Inicio (YYY-MMM-DDD)")
        self.fecha_inicio_input.setStyleSheet(self.input_style())
        self.fecha_inicio_input.setFixedHeight(30)
        self.form_layout.addWidget(self.fecha_inicio_input)

        self.estado_input = QLineEdit(self)
        self.estado_input.setPlaceholderText("Estado")
        self.estado_input.setStyleSheet(self.input_style())
        self.estado_input.setFixedHeight(30)
        self.form_layout.addWidget(self.estado_input)

        self.layout.addLayout(self.form_layout)

        # Botones para gestionar personal
        self.button_layout = QHBoxLayout()
        
        self.add_button = QPushButton("Registrar Personal", self)
        self.add_button.setStyleSheet(self.button_style())
        self.add_button.setIcon(QIcon("add_icon.png"))  # Agrega tu icono aquí
        self.add_button.clicked.connect(self.register_personal)
        self.button_layout.addWidget(self.add_button)

        self.edit_button = QPushButton("Editar Personal", self)
        self.edit_button.setStyleSheet(self.button_style())
        self.edit_button.setIcon(QIcon("edit_icon.png"))  # Agrega tu icono aquí
        self.edit_button.clicked.connect(self.edit_personal)
        self.button_layout.addWidget(self.edit_button)

        self.delete_button = QPushButton("Eliminar Personal", self)
        self.delete_button.setStyleSheet(self.button_style())
        self.delete_button.setIcon(QIcon("delete_icon.png"))  # Agrega tu icono aquí
        self.delete_button.clicked.connect(self.delete_personal)
        self.button_layout.addWidget(self.delete_button)

        # Botón de limpiar
        self.clear_button = QPushButton("Limpiar", self)
        self.clear_button.setStyleSheet(self.button_style())
        self.clear_button.clicked.connect(self.clear_form_fields)
        self.button_layout.addWidget(self.clear_button)

        self.layout.addLayout(self.button_layout)

        # Tabla de personal (para mostrar los datos registrados)
        self.table = QTableWidget(self)
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels(["Nombre", "Apellido", "Sexo", "Rol", "Edad", "Teléfono", "Fecha Nacimiento", "Dirección", "Fecha Inicio", "Estado"])

        # Estilo para la tabla
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: transparent;
                border: none;
                font-size: 14px;
            }
            QHeaderView::section {
                background-color: transparent;
                padding: 8px;
                font-weight: bold;
                border: none;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #ddd;
            }
            QTableWidget::item:selected {
                background-color: #e60000;
                color: white;
            }
        """)

        # Permitir selección por fila
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        # Conectar la selección de la tabla a una función
        self.table.selectionModel().selectionChanged.connect(self.on_table_selection)

        self.layout.addWidget(self.table)

        # Mostrar la interfaz
        self.setLayout(self.layout)

        # Cargar los empleados desde la base de datos
        self.load_personal()

    def input_style(self):
        """Define el estilo para los campos de entrada"""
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
        """Estilo para los botones"""
        return """
            QPushButton {
                background-color: #e60000;
                color: white;
                padding: 10px;
                font-size: 14px;
                border-radius: 5px;
                min-width: 150px;
                margin: 0 10px;
            }
            QPushButton:hover {
                background-color: #cc0000;
            }
        """

    def verificar_conexion(self):
        """Método para verificar la conexión a la base de datos."""
        try:
            # Establecer conexión con la base de datos
            connection = pymysql.connect(
                host='localhost',  # Dirección del servidor de la base de datos
                user='root',    # Nombre de usuario para la base de datos
                password='123456789',  # Contraseña de la base de datos
                database='peluqueria'  # Nombre de la base de datos
            )
            print("Conexión exitosa a la base de datos.")
            return connection
        except pymysql.MySQLError as e:
            print(f"Error al conectar a la base de datos: {e}")
            return None

    def load_personal(self):
        """Cargar los datos de personal desde la base de datos a la tabla."""
        if self.connection:
            self.cursor.execute("SELECT nombre, apellido, sexo, rol, edad, telefono, fecha_nacimiento, direccion, fecha_inicio, estado FROM empleados")
            personal = self.cursor.fetchall()
            self.table.setRowCount(len(personal))
            for row, empleado in enumerate(personal):
                for col, data in enumerate(empleado):
                    self.table.setItem(row, col, QTableWidgetItem(str(data)))

    def on_table_selection(self):
        """Cuando se selecciona una fila, muestra los datos en los campos de texto."""
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            # Obtener los valores de la fila seleccionada
            nombre = self.table.item(selected_row, 0).text()
            apellido = self.table.item(selected_row, 1).text()
            sexo = self.table.item(selected_row, 2).text()
            rol = self.table.item(selected_row, 3).text()
            edad = self.table.item(selected_row, 4).text()
            telefono = self.table.item(selected_row, 5).text()
            fecha_nacimiento = self.table.item(selected_row, 6).text()
            direccion = self.table.item(selected_row, 7).text()
            fecha_inicio = self.table.item(selected_row, 8).text()
            estado = self.table.item(selected_row, 9).text()

            # Colocar los valores en los campos de texto
            self.nombre_input.setText(nombre)
            self.apellido_input.setText(apellido)
            self.sexo_input.setText(sexo)
            self.rol_input.setText(rol)
            self.edad_input.setText(edad)
            self.telefono_input.setText(telefono)
            self.fecha_nacimiento_input.setText(fecha_nacimiento)
            self.direccion_input.setText(direccion)
            self.fecha_inicio_input.setText(fecha_inicio)
            self.estado_input.setText(estado)

    def register_personal(self):
        """Registrar un nuevo empleado en la base de datos."""
        # Obtener los datos de los campos
        nombre = self.nombre_input.text()
        apellido = self.apellido_input.text()
        sexo = self.sexo_input.text()
        rol = self.rol_input.text()
        edad = self.edad_input.text()
        telefono = self.telefono_input.text()
        fecha_nacimiento = self.fecha_nacimiento_input.text()
        direccion = self.direccion_input.text()
        fecha_inicio = self.fecha_inicio_input.text()
        estado = self.estado_input.text()

        if self.connection:
            try:
                # Ingresar los datos en la base de datos
                self.cursor.execute("""
                    INSERT INTO empleados (nombre, apellido, sexo, rol, edad, telefono, fecha_nacimiento, direccion, fecha_inicio, estado)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (nombre, apellido, sexo, rol, edad, telefono, fecha_nacimiento, direccion, fecha_inicio, estado))
                self.connection.commit()
                print("Empleado registrado correctamente.")
                self.load_personal()  # Actualizar la tabla
                self.clear_form_fields()
            except pymysql.MySQLError as e:
                print(f"Error al registrar el empleado: {e}")

    def edit_personal(self):
        """Editar los datos de un empleado."""
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            # Obtener los valores de la fila seleccionada
            nombre_original = self.table.item(selected_row, 0).text()
            
            # Obtener los nuevos datos de los campos
            nombre = self.nombre_input.text()
            apellido = self.apellido_input.text()
            sexo = self.sexo_input.text()
            rol = self.rol_input.text()
            edad = self.edad_input.text()
            telefono = self.telefono_input.text()
            fecha_nacimiento = self.fecha_nacimiento_input.text()
            direccion = self.direccion_input.text()
            fecha_inicio = self.fecha_inicio_input.text()
            estado = self.estado_input.text()

            if self.connection:
                try:
                    # Actualizar el registro en la base de datos
                    self.cursor.execute("""
                        UPDATE empleados 
                        SET nombre = %s, apellido = %s, sexo = %s, rol = %s, edad = %s, telefono = %s, fecha_nacimiento = %s, direccion = %s, fecha_inicio = %s, estado = %s
                        WHERE nombre = %s
                    """, (nombre, apellido, sexo, rol, edad, telefono, fecha_nacimiento, direccion, fecha_inicio, estado, nombre_original))
                    self.connection.commit()
                    print("Empleado actualizado correctamente.")
                    self.load_personal()  # Actualizar la tabla
                    self.clear_form_fields()
                except pymysql.MySQLError as e:
                    print(f"Error al actualizar el empleado: {e}")
        else:
            QMessageBox.warning(self, "Seleccionar fila", "Por favor, selecciona una fila de la tabla para editar.")

    def delete_personal(self):
        """Eliminar los datos de un empleado."""
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            # Confirmar la eliminación
            confirm = QMessageBox.question(self, "Eliminar empleado", "¿Estás seguro de que deseas eliminar este empleado?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            
            if confirm == QMessageBox.StandardButton.Yes:
                # Obtener el nombre del empleado seleccionado
                nombre = self.table.item(selected_row, 0).text()

                if self.connection:
                    try:
                        # Eliminar el registro de la base de datos
                        self.cursor.execute("DELETE FROM empleados WHERE nombre = %s", (nombre,))
                        self.connection.commit()
                        print("Empleado eliminado correctamente.")
                        self.load_personal()  # Actualizar la tabla
                    except pymysql.MySQLError as e:
                        print(f"Error al eliminar el empleado: {e}")
        else:
            QMessageBox.warning(self, "Seleccionar fila", "Por favor, selecciona una fila de la tabla para eliminar.")


    def clear_form_fields(self):
        """Limpiar todos los campos del formulario."""
        self.nombre_input.clear()
        self.apellido_input.clear()
        self.sexo_input.clear()
        self.rol_input.clear()
        self.edad_input.clear()
        self.telefono_input.clear()
        self.fecha_nacimiento_input.clear()
        self.direccion_input.clear()
        self.fecha_inicio_input.clear()
        self.estado_input.clear()

    def show_window(self):
        """Mostrar la ventana de forma modal"""
        self.setModal(True)
        self.showMaximized()# La ventana será modal
        self.exec()