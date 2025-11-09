import sys
import pymysql
from PyQt6.QtWidgets import *
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt


class ProductosWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gestión de Productos")
        self.setGeometry(100, 100, 900, 600)
        self.setStyleSheet("background-color: #fff;")  # Fondo blanco

        # Establecer la conexión con la base de datos
        self.connection = self.verificar_conexion()

        if self.connection:
            self.cursor = self.connection.cursor()

        # Layout principal
        self.layout = QVBoxLayout()

        # Título de la ventana
        self.title_label = QLabel("Gestión de Productos")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("""
            color: #333;
            font-size: 22px;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            font-weight: bold;
            margin-bottom: 20px;
        """)
        self.layout.addWidget(self.title_label)

        # Formulario para crear/editar productos
        self.form_layout = QVBoxLayout()
        field_names = [
            "ID Producto", "Nombre", "Precio",
            "Cantidad Stock", "Descuento", "Punto Reorden"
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

        # Agregar ComboBox para Categoría
        categoria_layout = QHBoxLayout()
        self.cmb_categoria = QComboBox(self)
        self.cmb_categoria.addItem("Seleccionar categoría")
        self.cmb_categoria.setItemData(0, True, Qt.ItemDataRole.UserRole) 
        self.cmb_categoria.setStyleSheet(self.input_style())
        self.cmb_categoria.setFixedHeight(30)
        categoria_layout.addWidget(self.cmb_categoria)

        self.add_categoria_button = QPushButton("Agregar Categoría", self)
        self.add_categoria_button.setStyleSheet(self.button_style())
        self.add_categoria_button.clicked.connect(self.add_categoria)
        categoria_layout.addWidget(self.add_categoria_button, alignment=Qt.AlignmentFlag.AlignRight)

        # Agregar ComboBox para Marca
        marca_layout = QHBoxLayout()
        self.cmb_marca = QComboBox(self)
        self.cmb_marca.addItem("Seleccionar marca")
        self.cmb_marca.setItemData(0, True, Qt.ItemDataRole.UserRole) 
        self.cmb_marca.setStyleSheet(self.input_style())
        self.cmb_marca.setFixedHeight(30)
        marca_layout.addWidget(self.cmb_marca)

        self.add_marca_button = QPushButton("Agregar Marca", self)
        self.add_marca_button.setStyleSheet(self.button_style())
        self.add_marca_button.clicked.connect(self.add_marca)
        marca_layout.addWidget(self.add_marca_button, alignment=Qt.AlignmentFlag.AlignRight)

        # Añadir los layouts de Categoría y Marca al formulario
        self.form_layout.addLayout(categoria_layout)
        self.form_layout.addLayout(marca_layout)

        # Añadir el formulario al layout principal
        self.layout.addLayout(self.form_layout)

# Botones para gestionar productos
        self.button_layout = QHBoxLayout()

        self.add_button = QPushButton("Registrar Producto", self)
        self.add_button.setStyleSheet(self.button_style())
        self.add_button.setIcon(QIcon("add_icon.png"))  # Agrega tu icono aquí
        self.add_button.clicked.connect(self.register_producto)
        self.button_layout.addWidget(self.add_button)

        self.edit_button = QPushButton("Editar Producto", self)
        self.edit_button.setStyleSheet(self.button_style())
        self.edit_button.setIcon(QIcon("edit_icon.png"))  # Agrega tu icono aquí
        self.edit_button.clicked.connect(self.edit_producto)
        self.button_layout.addWidget(self.edit_button)

        self.delete_button = QPushButton("Eliminar Producto", self)
        self.delete_button.setStyleSheet(self.button_style())
        self.delete_button.setIcon(QIcon("delete_icon.png"))  # Agrega tu icono aquí
        self.delete_button.clicked.connect(self.delete_producto)
        self.button_layout.addWidget(self.delete_button)

        self.clear_button = QPushButton("Limpiar", self)
        self.clear_button.setStyleSheet(self.button_style())
        self.clear_button.clicked.connect(self.clear_form_fields)
        self.button_layout.addWidget(self.clear_button)



        self.layout.addLayout(self.button_layout)

        # Tabla de productos
        self.table = QTableWidget(self)
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([ 
            "ID Producto", "ID Categoría", "ID Marca", "Nombre", "Precio",
            "Cantidad Stock", "Descuento", "Punto Reorden"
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

        # Cargar los productos desde la base de datos
        self.load_productos()
        self.cargar_categorias_y_marcas()  # Cargar ComboBox

    def add_categoria(self):
        # Diálogo para seleccionar el tipo de categoría (Producto o Servicio)
        tipo_categoria, ok_tipo = QInputDialog.getItem(self, "Seleccionar Tipo de Categoría", 
                                                       "Seleccione el tipo de categoría:", 
                                                       ["Producto", "Servicio"], 0, False)
        if ok_tipo and tipo_categoria:
            # Diálogo para ingresar el nombre de la nueva categoría
            categoria, ok_categoria = QInputDialog.getText(self, "Nueva Categoría", 
                                                          "Ingrese el nombre de la nueva categoría:")
            if ok_categoria and categoria:
                # Diálogo para ingresar la descripción de la categoría
                descripcion, ok_descripcion = QInputDialog.getText(self, "Descripción de Categoría", 
                                                                  "Ingrese una descripción para la categoría:")
                if ok_descripcion:
                    try:
                        # Dependiendo del tipo seleccionado, se inserta en la tabla correspondiente
                        if tipo_categoria == "Producto":
                            query = "INSERT INTO categoria_productos (nombre, descripcion) VALUES (%s, %s)"
                        elif tipo_categoria == "Servicio":
                            query = "INSERT INTO categoria_productos (nombre, descripcion) VALUES (%s, %s)"
                        
                        # Ejecutar la consulta para agregar la categoría con descripción
                        self.cursor.execute(query, (categoria, descripcion))
                        self.connection.commit()

                        # Mostrar mensaje de éxito
                        QMessageBox.information(self, "Éxito", f"Categoría de tipo {tipo_categoria} agregada correctamente.")

                        # Recargar las categorías para actualizar la vista
                        self.cargar_categorias_y_marcas()  # Recargar categorías

                    except Exception as e:
                        # Mostrar error en caso de fallo
                        QMessageBox.critical(self, "Error", f"Error al agregar categoría: {e}")

    def add_marca(self):
        # Diálogo para agregar marca
        marca, ok = QInputDialog.getText(self, "Nueva Marca", "Ingrese el nombre de la nueva marca:")
        if ok and marca:
            try:
                query = "INSERT INTO marca_productos (nombre) VALUES (%s)"
                self.cursor.execute(query, (marca,))
                self.connection.commit()
                QMessageBox.information(self, "Éxito", "Marca agregada correctamente.")
                self.cargar_categorias_y_marcas()  # Recargar marcas
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error al agregar marca: {e}")

    # Resto de la clase permanece igual...


    # Método para cargar categorías y marcas en los ComboBox
    def cargar_categorias_y_marcas(self):
        try:

        
            self.cursor.execute("SELECT id_categoria, nombre FROM categoria_productos")
            categorias = self.cursor.fetchall()
            self.cmb_categoria.clear()
            for categoria in categorias:
                self.cmb_categoria.addItem(f"{categoria[1]}", categoria[0])

            # Cargar marcas
            self.cursor.execute("SELECT id_marca, nombre FROM marca_productos")
            marcas = self.cursor.fetchall()
            self.cmb_marca.clear()
            for marca in marcas:
                self.cmb_marca.addItem(f"{marca[1]}", marca[0])

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cargar categorías o marcas: {e}")

    # Función para registrar un producto
    def register_producto(self):
        try:
            id_categoria = self.cmb_categoria.currentData()
            id_marca = self.cmb_marca.currentData()
            nombre = self.input_fields[1].text()
            precio = float(self.input_fields[2].text())
            cantidad_stock = int(self.input_fields[3].text())
            descuento = float(self.input_fields[4].text())
            punto_reorden = int(self.input_fields[5].text())

            # Validar campos
            if not (id_categoria and id_marca and nombre and precio and cantidad_stock):
                QMessageBox.warning(self, "Campos incompletos", "Por favor completa todos los campos.")
                return

            # Insertar en la base de datos
            query = """
            INSERT INTO productos (id_categoria, id_marca, nombre, precio, cantidad_stock, descuento, punto_reorden)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(query, (id_categoria, id_marca, nombre, precio, cantidad_stock, descuento, punto_reorden))
            self.connection.commit()

            QMessageBox.information(self, "Éxito", "Producto registrado correctamente.")
            self.clear_form_fields()
            self.load_productos()  # Recargar tabla
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al registrar el producto: {e}")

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

    def load_productos(self):
        if self.connection:
            self.cursor.execute("SELECT * FROM productos")
            productos = self.cursor.fetchall()
            self.table.setRowCount(len(productos))
            for row, producto in enumerate(productos):
                for col, data in enumerate(producto):
                    self.table.setItem(row, col, QTableWidgetItem(str(data)))

    def on_table_selection(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            # Llenar los campos de texto
            for i, input_field in enumerate(self.input_fields):
                value = self.table.item(selected_row, i).text()
                input_field.setText(value)

            # Obtener los valores de la categoría y marca desde la tabla
            categoria_id = self.table.item(selected_row, 1).text()  # ID Categoría
            marca_id = self.table.item(selected_row, 2).text()  # ID Marca

            # Actualizar el ComboBox de categoría
            for index in range(self.cmb_categoria.count()):
                if str(self.cmb_categoria.itemData(index)) == categoria_id:
                    self.cmb_categoria.setCurrentIndex(index)
                    break

            # Actualizar el ComboBox de marca
            for index in range(self.cmb_marca.count()):
                if str(self.cmb_marca.itemData(index)) == marca_id:
                    self.cmb_marca.setCurrentIndex(index)
                    break




    def edit_producto(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            values = [field.text() for field in self.input_fields]
            
            # Asegurarse de que todos los campos estén completos
            if all(values):
                if self.connection:
                    query = """
                    UPDATE productos
                    SET id_categoria = %s, id_marca = %s, nombre = %s, precio = %s, 
                        cantidad_stock = %s, descuento = %s, punto_reorden = %s
                    WHERE id_producto = %s
                    """
                    # Orden correcto de los valores: todos excepto ID, luego ID al final
                    self.cursor.execute(query, values[1:] + [values[0]])
                    self.connection.commit()
                    self.clear_form_fields()
                    self.load_productos()
            else:
                print("Por favor, completa todos los campos antes de editar.")

    def delete_producto(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            id_producto = self.input_fields[0].text()
            if self.connection:
                query = "DELETE FROM productos WHERE id_producto = %s"
                self.cursor.execute(query, (id_producto,))
                self.connection.commit()
            self.clear_form_fields()
            self.load_productos()

    def clear_form_fields(self):
        for field in self.input_fields:
            field.clear()

    def show_window(self):
            """Mostrar la ventana de forma modal"""
            self.setModal(True)
            self.showMaximized()# La ventana será modal
            self.exec()
