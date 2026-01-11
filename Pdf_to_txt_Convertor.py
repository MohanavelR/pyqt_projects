from PyQt5.QtWidgets import (QApplication, 
QDialog, QWidget, QMainWindow,QSpinBox,
QHBoxLayout,QVBoxLayout,QLabel,QFileDialog,QPushButton,QTextEdit,QProgressBar
)
from PyQt5.QtGui import QIcon,QFont
from PyQt5.QtCore import Qt, QThread, pyqtSignal,QTimer
import sys
import os
import PyPDF2
import time

class PDFExtractorThread(QThread):
     finished=pyqtSignal(str,int)
     progress=pyqtSignal(int,int,int)
     error = pyqtSignal(str)
     def __init__(self,path):
        super().__init__()
        self.path=path
     def run(self):
        try:
            text_content,pages_length=self.extract_pdf_to_text()
            self.finished.emit( text_content,pages_length)
        except Exception as e:
            self.error.emit(str(e))       
     def extract_pdf_to_text(self):
         text_content=""
         with open(self.path,"rb") as file:
            pdf_reader=PyPDF2.PdfReader(file)
            pages=pdf_reader.pages
            pages_length=len(pages)  
            for page_num,page in enumerate(pages):
                self.progress.emit(int((page_num + 1) / pages_length * 100),page_num+1,pages_length)
                page_content=page.extract_text() or ""
                text_content+=page_content
                text_content+=f'\n\n{"=="*20} {page_num+1}/{pages_length} {"=="*20}\n\n'
         return text_content,pages_length     
                




class PDFReader(QWidget):
    BUTTON_STYLE_TEMPLATE = """
        QPushButton {{
            background-color: {base};
            color: white;
            font-family: "Noto Sans CJK HK";
            font-size: 14px;
            height:20px;
            font-weight: medium;
            padding: 8px 14px;
            border-radius: 6px;
        }}
        QPushButton:hover {{
            background-color: {hover};
        }}
        """
    TEXT_STYLE="font-family:Noto Sans CJK HK;font-size:16px"    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PDF Reader")
        self.setGeometry(50, 50, 900, 600)
        self.vbox=QVBoxLayout()
        self.create_btn()
        self.upload_btn.clicked.connect(self.open_file_dialog)
        self.progress_bar=QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_label=QLabel('0/0')
        self.progress_label.setStyleSheet("font-family:Noto Sans CJK HK;font-size:13px")
        self.progress_label.setAlignment(Qt.AlignCenter)
        self.progress_label.setVisible(False)
        self.vbox.addWidget(self.progress_label)
        self.vbox.addWidget(self.progress_bar)
        self.setStyleSheet("background-color:black;color:white;")
        self.setFont(QFont("Noto Sans CJK HK", 10, QFont.Medium))
        self.create_text_display_box()
        # self.progress_bar.setValue(20)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #353142;
                border-radius: 5px;
                text-align: center;
                height: 30px;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
            }
        """)
        
        self.setLayout(self.vbox)
        self.show()
    
    
    def create_btn(self):
        self.upload_btn=QPushButton("Upload")
        self.copy_btn=QPushButton("Copy")
        self.clear_btn=QPushButton("Clear")
        
        self.upload_btn.setFixedHeight(40)
        self.upload_btn.setStyleSheet(self.BUTTON_STYLE_TEMPLATE.format(base="#10B981", hover="#059669"))
        
        self.copy_btn.setStyleSheet(self.BUTTON_STYLE_TEMPLATE.format(base="#3B82F6", hover="#2563EB"))
        self.copy_btn.clicked.connect(self.copy_text)
        
        self.clear_btn.setStyleSheet(self.BUTTON_STYLE_TEMPLATE.format(base="#EF4444", hover="#DC2626"))   
        self.clear_btn.clicked.connect(self.clear_text)
        
        self.file_name=QLabel("No selected")
        self.file_name.setStyleSheet(self.TEXT_STYLE)
        hbox=QHBoxLayout()
        hbox.addWidget(self.upload_btn)
        hbox.addWidget(self.file_name)
        self.vbox.addLayout(hbox)
        hbox=QHBoxLayout()
        hbox.addWidget(self.copy_btn)
        hbox.addWidget(self.clear_btn)
        # hbox.addWidget(self.save_btn)
        self.vbox.addLayout(hbox)
    
    
    def open_file_dialog(self):
        file_path,_=QFileDialog.getOpenFileName()
        if file_path and os.path.exists(file_path):
             self.extract_text(file_path)
    
    
    
    def extract_text(self,file_path):
        self.upload_btn.setEnabled(False)
        self.upload_btn.setText("Loading...")
        self.clear_btn.setEnabled(False)
        self.copy_btn.setEnabled(False)
        self.textDisplay.clear()
        self.progress_bar.setVisible(True)
        self.progress_label.setVisible(True)
        self.extractThread=PDFExtractorThread(file_path)
        self.extractThread.progress.connect(self.on_progressing)
        self.extractThread.finished.connect(self.on_finished)
        self.extractThread.error.connect(self.on_Error)
        self.extractThread.start()
        filename=os.path.basename(file_path)
        filesize=os.path.getsize(file_path)
        self.file_name.setText(f"{filename} | {self.get_readable_file_size(filesize)} ")
    def get_readable_file_size(self,file_size):

        if file_size < 1024 * 1024:
            size_kb = file_size / 1024
            return f"{size_kb:.2f} KB"
        else:
            size_mb = file_size / (1024 * 1024)
            return f"{size_mb:.2f} MB"    
    
    def on_progressing(self,percentage,current,total):
        self.progress_label.setText(f"{current}/{total}")
        self.progress_bar.setValue(percentage)
    
    def on_Error(self,e):
        
        self.file_name.setStyleSheet("color:red;"+self.TEXT_STYLE)
        self.file_name.setText(e)
        self.upload_btn.setEnabled(True)
        self.upload_btn.setText("Upload")
        self.clear_btn.setEnabled(True)
        self.copy_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False) 
    
    def on_finished(self,text_content,page_num):
        self.upload_btn.setEnabled(True)
        self.upload_btn.setText("Upload")
        self.clear_btn.setEnabled(True)
        self.copy_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False)     
        self.textDisplay.setText(text_content)
        
    def create_text_display_box(self):
         self.textDisplay=QTextEdit()
         self.textDisplay.setStyleSheet("border:1px solid #353142;background-color:#2d2936 ")
         self.textDisplay.setPlaceholderText("Select a PDF file to view extracted text")
         self.textDisplay.setFont(QFont("Noto Sans CJK HK", 11, QFont.Medium))
         self.vbox.addWidget(self.textDisplay)
        
    def copy_text(self):
        text=self.textDisplay.toPlainText()   
        clibBoard=QApplication.clipboard()
        if text:
          self.copy_btn.setText("Copying..")
          
          
          clibBoard.setText(text)
          QTimer.singleShot(1000, lambda: self.copy_btn.setText("Copied!"))
          QTimer.singleShot(5000, lambda: self.copy_btn.setText("Copy"))
    
    
    def clear_text(self):
      self.file_name.setText("No selected")
      self.copy_btn.setText("Copy")      
      self.file_name.setStyleSheet("color:white;"+self.TEXT_STYLE)
      self.textDisplay.clear()



app = QApplication(sys.argv)
window = PDFReader()
sys.exit(app.exec_())


