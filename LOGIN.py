import sys
import pymysql
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QLabel, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap
from MAIN import MainApp  # Asegúrate de que MainApp esté definido en MAIN.py


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema de Gestión de Peluquería")
        self.setGeometry(100, 100, 1024, 600)
        self.db_connection = self.connect_to_database()
        self.setup_ui()

    def connect_to_database(self):
        """Conecta con la base de datos MySQL."""
        try:
            connection = pymysql.connect(
                host="localhost",  # Cambia si no usas localhost
                user="root",       # Cambia "root" por tu usuario de MySQL
                password="123456789",  # Cambia "123456789" por tu contraseña de MySQL
                database="peluqueria"  # Cambia "peluqueria" por tu base de datos
            )
            return connection
        except pymysql.MySQLError as e:
            QMessageBox.critical(self, "Error de Base de Datos", f"No se pudo conectar a MySQL: {str(e)}")
            sys.exit()

    def setup_ui(self):
        """Configura la interfaz de usuario principal."""
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Sección izquierda (fondo blanco)
        left_widget = QWidget(self)
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_widget.setStyleSheet("background-color: #FFFFFF;")

        image_label = QLabel(self)
        pixmap = QPixmap("LOGO.jpg")  # Cambia la ruta a tu imagen
        pixmap = pixmap.scaled(500, 600, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        image_label.setPixmap(pixmap)
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(image_label)

        # Sección derecha (fondo rojo)
        right_widget = QWidget(self)
        right_layout = QVBoxLayout(right_widget)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_widget.setStyleSheet("background-color: #D32F2F;")

        title_label = QLabel("Bienvenido de nuevo")
        title_label.setFont(QFont("Montserrat", 22, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #FFFFFF; margin-bottom: 20px;")  # Texto blanco
        right_layout.addWidget(title_label, alignment=Qt.AlignmentFlag.AlignCenter)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Usuario")
        self.username_input.setStyleSheet(""" 
            padding: 12px; border: none; border-radius: 8px;
            background-color: #FFFFFF; font-size: 14px; color: #333333; 
            margin-bottom: 15px; width: 270px; box-shadow: 0px 2px 4px rgba(0, 0, 0, 0.2);
        """)
        right_layout.addWidget(self.username_input, alignment=Qt.AlignmentFlag.AlignCenter)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Contraseña")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet(""" 
            padding: 12px; border: none; border-radius: 8px; 
            background-color: #FFFFFF; font-size: 14px; color: #333333;
            margin-bottom: 20px; width: 270px; box-shadow: 0px 2px 4px rgba(0, 0, 0, 0.2);
        """)
        right_layout.addWidget(self.password_input, alignment=Qt.AlignmentFlag.AlignCenter)

        # Campos de registro (inicialmente ocultos)
        self.nombre_input = QLineEdit()
        self.nombre_input.setPlaceholderText("Nombre Completo")
        self.nombre_input.setStyleSheet(""" 
            padding: 12px; border: 1px solid #D32F2F; border-radius: 8px;
            background-color: #FFFFFF; font-size: 14px; color: #333333;
            margin-bottom: 10px; width: 270px;
        """)
        self.nombre_input.setVisible(False)
        right_layout.addWidget(self.nombre_input, alignment=Qt.AlignmentFlag.AlignCenter)

        self.telefono_input = QLineEdit()
        self.telefono_input.setPlaceholderText("Teléfono")
        self.telefono_input.setStyleSheet(""" 
            padding: 12px; border: 1px solid #D32F2F; border-radius: 8px;
            background-color: #FFFFFF; font-size: 14px; color: #333333;
            margin-bottom: 10px; width: 270px;
        """)
        self.telefono_input.setVisible(False)
        right_layout.addWidget(self.telefono_input, alignment=Qt.AlignmentFlag.AlignCenter)

        self.direccion_input = QLineEdit()
        self.direccion_input.setPlaceholderText("Dirección")
        self.direccion_input.setStyleSheet(""" 
            padding: 12px; border: 1px solid #D32F2F; border-radius: 8px;
            background-color: #FFFFFF; font-size: 14px; color: #333333; 
            margin-bottom: 20px; width: 270px;
        """)
        self.direccion_input.setVisible(False)
        right_layout.addWidget(self.direccion_input, alignment=Qt.AlignmentFlag.AlignCenter)

        # Botón de Iniciar Sesión
        self.login_button = QPushButton("Iniciar Sesión")
        self.login_button.setStyleSheet(""" 
            background-color: #000000; color: white; font-size: 14px;
            padding: 12px; border: none; border-radius: 8px; font-weight: bold; 
            width: 270px; margin-bottom: 15px; box-shadow: 0px 3px 6px rgba(0, 0, 0, 0.2);
        """)
        self.login_button.clicked.connect(self.authenticate_user)
        right_layout.addWidget(self.login_button, alignment=Qt.AlignmentFlag.AlignCenter)

        # Botón de Crear Cuenta
        self.register_button = QPushButton("Crear Cuenta")
        self.register_button.setStyleSheet(""" 
            background-color: #000000; color: white; font-size: 14px;
            padding: 12px; border: none; border-radius: 8px; font-weight: bold; 
            width: 270px; box-shadow: 0px 3px 6px rgba(0, 0, 0, 0.2);
        """)
        self.register_button.clicked.connect(self.show_register_fields)
        right_layout.addWidget(self.register_button, alignment=Qt.AlignmentFlag.AlignCenter)

        # Ajuste de las proporciones de las mitades
        main_layout.addWidget(left_widget, stretch=1)
        main_layout.addWidget(right_widget, stretch=1)

    def authenticate_user(self):
        """Verifica las credenciales en la base de datos."""
        username = self.username_input.text()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(self, "Campos Vacíos", "Por favor, complete todos los campos.")
            return

        try:
            cursor = self.db_connection.cursor()
            query = "SELECT * FROM users WHERE usuario = %s AND contrasena = %s"
            cursor.execute(query, (username, password))
            user = cursor.fetchone()

            if user:
                
                self.open_main_app()  # Abre la ventana principal
            else:
                QMessageBox.critical(self, "Error de Inicio", "Credenciales incorrectas.")
        except pymysql.MySQLError as e:
            QMessageBox.critical(self, "Error de Base de Datos", f"Error al autenticar: {str(e)}")

    def open_main_app(self):
        """Abre la ventana principal después del login exitoso."""
        try:
            self.close()  # Cierra la ventana de login
            print("Cerrando ventana de login.")
            self.main_app = MainApp()  # Asegúrate de que MainApp esté definido correctamente
            print("Instanciando la clase MainApp.")
            self.main_app.showMaximized()  # Muestra la ventana principal
            print("Ventana principal mostrada.")
        except Exception as e:
            print(f"Error al abrir la ventana principal: {e}")
            QMessageBox.critical(self, "Error", f"No se pudo abrir la ventana principal: {str(e)}")
     # Muestra la ventana principal

    def show_register_fields(self):
        """Muestra los campos adicionales para registro y el botón de registrar."""
        # Hacer visibles los campos adicionales de registro
        self.nombre_input.setVisible(True)
        self.telefono_input.setVisible(True)
        self.direccion_input.setVisible(True)

        # Cambiar el texto del botón de "Crear Cuenta" a "Registrar"
        self.register_button.setText("Registrar")
        self.register_button.clicked.disconnect()
        self.register_button.clicked.connect(self.register_user)

        # Cambiar el texto del botón de "Iniciar Sesión" a "Regresar"
        self.login_button.setText("Regresar")
        self.login_button.clicked.disconnect()
        self.login_button.clicked.connect(self.show_login_fields)

    def show_login_fields(self):
        """Regresa a los campos de inicio de sesión."""
        # Hacer invisibles los campos de registro
        self.nombre_input.setVisible(False)
        self.telefono_input.setVisible(False)
        self.direccion_input.setVisible(False)

        # Cambiar el texto del botón de "Regresar" a "Iniciar Sesión"
        self.login_button.setText("Iniciar Sesión")
        self.login_button.clicked.disconnect()
        self.login_button.clicked.connect(self.authenticate_user)

        # Cambiar el texto del botón de "Registrar" a "Crear Cuenta"
        self.register_button.setText("Crear Cuenta")
        self.register_button.clicked.disconnect()
        self.register_button.clicked.connect(self.show_register_fields)

    def register_user(self):
        """Registra un nuevo usuario en la base de datos."""
        username = self.username_input.text()
        password = self.password_input.text()
        nombre = self.nombre_input.text()
        telefono = self.telefono_input.text()
        direccion = self.direccion_input.text()

        if not username or not password or not nombre or not telefono or not direccion:
            QMessageBox.warning(self, "Campos Vacíos", "Por favor, complete todos los campos.")
            return

        try:
            cursor = self.db_connection.cursor()
            query = """
                        INSERT INTO users (usuario, contrasena, nombre, telefono, direccion)
                        VALUES (%s, %s, %s, %s, %s)
                    """
            cursor.execute(query, (username, password, nombre, telefono, direccion))
            self.db_connection.commit()
            
            self.show_login_fields()  # Regresar al inicio de sesión después de un registro exitoso
        except pymysql.MySQLError as e:
            QMessageBox.critical(self, "Error de Base de Datos", f"No se pudo registrar el usuario: {str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())

