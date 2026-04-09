import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QPushButton, QStackedWidget, QFrame, QLabel)
from PySide6.QtCore import QPropertyAnimation, QEasingCurve, Qt

from views.home import HomeView
from views.inventario import InventarioView
from views.food import FoodView

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PorkToYou - App")
        self.resize(900, 600)
        
        # Configuración del layout principal
        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)
        self.main_layout = QHBoxLayout(self.main_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # ================= SIDEBAR (BARRA LATERAL) =================
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setStyleSheet("""
            #Sidebar {
                background-color: #2c3e50;
            }
            QPushButton {
                color: white;
                background-color: transparent;
                border: none;
                padding: 15px;
                text-align: left;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #34495e;
            }
            QPushButton:checked {
                background-color: #1abc9c;
                font-weight: bold;
                border-left: 4px solid white;
            }
        """)
        
        self.sidebar_max_width = 200
        self.sidebar_min_width = 50
        self.sidebar.setMaximumWidth(self.sidebar_max_width)
        self.sidebar.setMinimumWidth(self.sidebar_min_width)
        
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        self.sidebar_layout.setContentsMargins(0, 0, 0, 0)
        self.sidebar_layout.setSpacing(0)
        
        self.toggle_btn = QPushButton("☰ Menu")
        self.toggle_btn.clicked.connect(self.toggle_sidebar)
        self.sidebar_layout.addWidget(self.toggle_btn)
        
        # Opciones/Rutas

        # Botón del menu lateral
        self.btn_home = QPushButton("🏠 Home")
        self.btn_products = QPushButton("📦 Inventario")
        self.btn_food = QPushButton("🌾 Alimento")
        
        self.btn_home.setCheckable(True)
        self.btn_products.setCheckable(True)
        self.btn_food.setCheckable(True)
        
        # Conexión de los botones a la función navigate_to para dirigir a las vistas
        self.btn_home.clicked.connect(lambda: self.navigate_to(0, self.btn_home))
        self.btn_products.clicked.connect(lambda: self.navigate_to(1, self.btn_products))
        self.btn_food.clicked.connect(lambda: self.navigate_to(2, self.btn_food))
        
        self.sidebar_layout.addWidget(self.btn_home)
        self.sidebar_layout.addWidget(self.btn_products)
        self.sidebar_layout.addWidget(self.btn_food)
        self.sidebar_layout.addStretch()
        
        # ================= STACKED WIDGET (ROUTER Y VISTAS) =================
        self.content_area = QStackedWidget()
        
        # Agregar vistas creadas arriba al StackedWidget (las 'rutas')
        self.content_area.addWidget(HomeView())
        self.content_area.addWidget(InventarioView())
        self.content_area.addWidget(FoodView())
        

        self.btn_home.setChecked(True)
        
        self.main_layout.addWidget(self.sidebar)
        self.main_layout.addWidget(self.content_area)
        
        self.is_sidebar_expanded = True
        
    def toggle_sidebar(self):
        self.animation = QPropertyAnimation(self.sidebar, b"maximumWidth")
        self.animation.setDuration(250)
        self.animation.setEasingCurve(QEasingCurve.InOutQuart)
        
        if self.is_sidebar_expanded:
            self.animation.setStartValue(self.sidebar_max_width)
            self.animation.setEndValue(self.sidebar_min_width)
            self.toggle_btn.setText("☰")
            self.btn_home.setText("🏠")
            self.btn_products.setText("📦")
            self.btn_food.setText("🌾")
            self.is_sidebar_expanded = False
        else:
            self.animation.setStartValue(self.sidebar_min_width)
            self.animation.setEndValue(self.sidebar_max_width)
            self.toggle_btn.setText("☰ Menu")
            self.btn_home.setText("🏠 Home")
            self.btn_products.setText("📦 Productos")
            self.btn_food.setText("🌾 Alimento")
            self.is_sidebar_expanded = True
            
        self.animation.start()

    def navigate_to(self, index, button):
        self.btn_home.setChecked(False)
        self.btn_products.setChecked(False)
        self.btn_food.setChecked(False)
        
        button.setChecked(True)
        
        self.content_area.setCurrentIndex(index)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
