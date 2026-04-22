import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel,
    QFileDialog, QVBoxLayout, QSlider
)
from PyQt6.QtCore import Qt
from PIL import Image


class ImageResizer(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Image Resizer")
        self.setGeometry(200, 200, 420, 250)

        self.path = None
        self.mode = None  

        self.label = QLabel("No file/folder selected")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.file_btn = QPushButton("Single Image")
        self.file_btn.clicked.connect(self.choose_file)

        self.folder_btn = QPushButton("Folder")
        self.folder_btn.clicked.connect(self.choose_folder)

        self.slider_label = QLabel("Resize: 75%")
        self.slider_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setMinimum(10)
        self.slider.setMaximum(100)
        self.slider.setValue(75)
        self.slider.valueChanged.connect(self.update_label)

        self.process_btn = QPushButton("Save")
        self.process_btn.clicked.connect(self.process)

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.file_btn)
        layout.addWidget(self.folder_btn)
        layout.addWidget(self.slider_label)
        layout.addWidget(self.slider)
        layout.addWidget(self.process_btn)
        self.setLayout(layout)

    def choose_file(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "", "Images (*.png *.jpg *.jpeg)"
        )
        if file:
            self.path = file
            self.mode = "file"
            self.label.setText(f"Selected Image:\n{os.path.basename(file)}")

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder:
            self.path = folder
            self.mode = "folder"
            self.label.setText(f"Selected Folder:\n{os.path.basename(folder)}")

    def update_label(self):
        self.slider_label.setText(f"Resize: {self.slider.value()}%")

    def resize_image(self, input_path, output_path, scale):
        try:
            img = Image.open(input_path)

            new_size = (int(img.width * scale), int(img.height * scale))
            img = img.resize(new_size, Image.Resampling.LANCZOS)

            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            img.save(output_path, quality=95, optimize=True)

        except Exception as e:
            print(f"Error processing {input_path}: {e}")

    def process(self):
        if not self.path:
            self.label.setText("Please select something first!")
            return

        scale = self.slider.value() / 100

        if self.mode == "file":
            base, ext = os.path.splitext(self.path)
            new_path = f"{base}_resized{ext}"

            self.resize_image(self.path, new_path, scale)
            self.label.setText(f"Saved:\n{os.path.basename(new_path)}")

        elif self.mode == "folder":
            parent = os.path.dirname(self.path)
            folder_name = os.path.basename(self.path)
            new_folder = os.path.join(parent, f"{folder_name}_resized")

            os.makedirs(new_folder, exist_ok=True)

            count = 0

            for file in os.listdir(self.path):
                if file.lower().endswith((".png", ".jpg", ".jpeg")):
                    input_path = os.path.join(self.path, file)
                    output_path = os.path.join(new_folder, file)

                    self.resize_image(input_path, output_path, scale)
                    count += 1

            self.label.setText(f"Done! {count} images saved in:\n{folder_name}_resized")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImageResizer()
    window.show()
    sys.exit(app.exec())