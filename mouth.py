import sys
import os
import asyncio
import edge_tts
import pygame
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTextEdit,
    QPushButton, QComboBox, QLabel, QSlider, QHBoxLayout
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal

# Initialize Mixer for instant playback
pygame.mixer.init()


class ProfessionalWorker(QThread):
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, text, voice, rate, pitch):
        super().__init__()
        self.text = text
        self.voice = voice
        self.rate = rate
        self.pitch = pitch

    def run(self):
        try:
            folder = "studio_outputs"
            if not os.path.exists(folder): os.makedirs(folder)

            timestamp = datetime.now().strftime("%H%M%S")
            file_path = os.path.abspath(os.path.join(folder, f"vo_{timestamp}.mp3"))

            # Professional SSML Construction
            # Yahan hum pitch aur rate ko adjust kar rahe hain naturality ke liye
            ssml_text = f"""
            <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
                <voice name="{self.voice}">
                    <prosody rate="{self.rate}" pitch="{self.pitch}">
                        {self.text}
                    </prosody>
                </voice>
            </speak>
            """

            communicate = edge_tts.Communicate(self.text, self.voice, rate=self.rate, pitch=self.pitch)
            asyncio.run(communicate.save(file_path))
            self.finished.emit(file_path)
        except Exception as e:
            self.error.emit(str(e))


class StudioTTS(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VOICE OVER STUDIO PRO")
        self.setMinimumSize(800, 550)
        self.setStyleSheet(self.studio_theme())
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)

        # Header
        header = QLabel("PROFESSIONAL VOICE GENERATOR")
        header.setObjectName("header_label")
        layout.addWidget(header)

        # Text Input
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("Paste your script here for professional voiceover...")
        layout.addWidget(self.text_input)

        # Settings Panel
        settings_layout = QHBoxLayout()

        # Voice Selection (Top-tier Neural Voices only)
        v_layout = QVBoxLayout()
        v_layout.addWidget(QLabel("NEURAL ENGINE"))
        self.voice_box = QComboBox()
        self.voice_box.addItems([
            "en-US-AndrewNeural", "en-US-AvaNeural", "en-US-BrianNeural",
            "en-GB-SoniaNeural", "en-IN-NeerjaNeural", "en-US-EmmaNeural"
        ])
        v_layout.addWidget(self.voice_box)
        settings_layout.addLayout(v_layout)

        # Pitch Control (Fixes Robotic Flatness)
        p_layout = QVBoxLayout()
        self.pitch_label = QLabel("PITCH: 0Hz")
        p_layout.addWidget(self.pitch_label)
        self.pitch_slider = QSlider(Qt.Orientation.Horizontal)
        self.pitch_slider.setRange(-20, 20)
        self.pitch_slider.setValue(0)
        self.pitch_slider.valueChanged.connect(lambda v: self.pitch_label.setText(f"PITCH: {v}Hz"))
        p_layout.addWidget(self.pitch_slider)
        settings_layout.addLayout(p_layout)

        layout.addLayout(settings_layout)

        # Generate Button
        self.gen_btn = QPushButton("RENDER HIGH QUALITY AUDIO")
        self.gen_btn.setFixedHeight(60)
        self.gen_btn.clicked.connect(self.process_audio)
        layout.addWidget(self.gen_btn)

        self.status = QLabel("System Ready")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status)

        self.setLayout(layout)

    def studio_theme(self):
        return """
        QWidget { background-color: #121212; color: #E0E0E0; font-family: 'Segoe UI'; }
        #header_label { font-size: 22px; font-weight: bold; color: #BB86FC; margin-bottom: 10px; }
        QTextEdit { background-color: #1E1E1E; border: 1px solid #333; border-radius: 8px; padding: 15px; font-size: 15px; }
        QComboBox { background-color: #2C2C2C; border: none; padding: 8px; border-radius: 4px; min-width: 200px; }
        QPushButton { background-color: #03DAC6; color: black; font-weight: bold; border-radius: 4px; font-size: 16px; }
        QPushButton:hover { background-color: #018786; }
        QPushButton:disabled { background-color: #333; color: #666; }
        """

    def process_audio(self):
        text = self.text_input.toPlainText().strip()
        if not text: return

        self.gen_btn.setEnabled(False)
        self.status.setText("Rendering...")

        voice = self.voice_box.currentText()
        # Pitch formulation
        p_val = self.pitch_slider.value()
        pitch = f"{'+' if p_val >= 0 else ''}{p_val}Hz"

        # Human-like speed (usually slightly slower is more professional)
        rate = "+0%"

        self.worker = ProfessionalWorker(text, voice, rate, pitch)
        self.worker.finished.connect(self.on_success)
        self.worker.error.connect(self.on_error)
        self.worker.start()

    def on_success(self, path):
        self.gen_btn.setEnabled(True)
        self.status.setText("✅ Render Complete")
        pygame.mixer.music.unload()
        pygame.mixer.music.load(path)
        pygame.mixer.music.play()

    def on_error(self, err):
        self.gen_btn.setEnabled(True)
        self.status.setText(f"❌ Error: {err}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = StudioTTS()
    window.show()
    sys.exit(app.exec())