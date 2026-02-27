import sys
import os
from PyQt6.QtWidgets import (QApplication, QLabel, QWidget, QPushButton, 
                             QFileDialog, QVBoxLayout, QHBoxLayout)
from PyQt6.QtGui import QPixmap, QWheelEvent
from PyQt6.QtCore import Qt

class CarpinteroViewer(QWidget):
    def __init__(self):
        super().__init__()

        # Carpeta oficial
        self.carpeta = "C:/Carpintero_Veiwer/"
        
        # Validar si existe la carpeta para que no truene
        if not os.path.exists(self.carpeta):
            os.makedirs(self.carpeta)

        self.imagenes = [f for f in os.listdir(self.carpeta) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
        self.indice = 0
        self.zoom_factor = 1.0

        self.setWindowTitle("Carpintero Viewer 🪚")
        self.setMinimumSize(900, 700)

        # --- DISEÑO (LAYOUTS) ---
        self.layout_principal = QVBoxLayout(self)

        # Label para mostrar la imagen (ahora se estira sola)
        self.label = QLabel("Suelta una imagen aquí o usa los botones")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("background-color: #222; border-radius: 10px;")
        self.layout_principal.addWidget(self.label)

        # Contenedor de botones
        layout_botones = QHBoxLayout()

        estilo_boton = """
            QPushButton {
                font-size: 14px;
                color: white;
                background-color: #444;
                border: 2px solid #8B4513;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #8B4513; }
        """

        self.btn_anterior = QPushButton("← Anterior")
        self.btn_anterior.setStyleSheet(estilo_boton)
        self.btn_anterior.clicked.connect(self.mostrar_anterior)

        self.btn_siguiente = QPushButton("Siguiente →")
        self.btn_siguiente.setStyleSheet(estilo_boton)
        self.btn_siguiente.clicked.connect(self.mostrar_siguiente)

        self.btn_cargar = QPushButton("📂 Abrir Carpeta/Imagen")
        self.btn_cargar.setStyleSheet(estilo_boton)
        self.btn_cargar.clicked.connect(self.cargar_imagen)

        layout_botones.addWidget(self.btn_anterior)
        layout_botones.addWidget(self.btn_siguiente)
        layout_botones.addWidget(self.btn_cargar)

        self.layout_principal.addLayout(layout_botones)

        # Carga inicial si hay imágenes
        if self.imagenes:
            self.mostrar_imagen()

    def mostrar_imagen(self):
        if not self.imagenes: 
            self.label.setText("No hay imágenes en la carpeta.")
            return
        ruta = os.path.join(self.carpeta, self.imagenes[self.indice])
        self.pixmap_original = QPixmap(ruta)
        self.ajustar_imagen_a_ventana()

    def ajustar_imagen_a_ventana(self):
        if hasattr(self, "pixmap_original") and not self.pixmap_original.isNull():
            # Escalamos la imagen para que quepa en el label actual respetando el zoom
            ancho = int(self.label.width() * self.zoom_factor)
            alto = int(self.label.height() * self.zoom_factor)
            
            pixmap_zoom = self.pixmap_original.scaled(
                self.label.size(), 
                Qt.AspectRatioMode.KeepAspectRatio, 
                Qt.TransformationMode.SmoothTransformation
            )
            self.label.setPixmap(pixmap_zoom)

    def wheelEvent(self, event: QWheelEvent):
        paso = 0.1
        if event.angleDelta().y() > 0:
            self.zoom_factor += paso
        else:
            self.zoom_factor = max(0.1, self.zoom_factor - paso)
        
        if hasattr(self, "pixmap_original"):
            ancho = int(self.label.width() * self.zoom_factor)
            alto = int(self.label.height() * self.zoom_factor)
            pixmap_zoom = self.pixmap_original.scaled(
                self.label.size(), 
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.label.setPixmap(pixmap_zoom)

    def mostrar_anterior(self):
        if not self.imagenes: return
        self.indice = (self.indice - 1) % len(self.imagenes)
        self.zoom_factor = 1.0
        self.mostrar_imagen()

    def mostrar_siguiente(self):
        if not self.imagenes: return
        self.indice = (self.indice + 1) % len(self.imagenes)
        self.zoom_factor = 1.0
        self.mostrar_imagen()

    def cargar_imagen(self):
        archivo, _ = QFileDialog.getOpenFileName(self, "Seleccionar imagen", "", "Imágenes (*.png *.jpg *.jpeg)")
        if archivo:
            carpeta = os.path.dirname(archivo)
            imagenes = [f for f in os.listdir(carpeta) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
            nombre_actual = os.path.basename(archivo)
            self.carpeta = carpeta
            self.imagenes = imagenes
            self.indice = self.imagenes.index(nombre_actual)
            self.zoom_factor = 1.0
            self.mostrar_imagen()

    def resizeEvent(self, event):
        self.ajustar_imagen_a_ventana()
        super().resizeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = CarpinteroViewer()
    ventana.show()
    sys.exit(app.exec())