from PyQt5.QtWidgets import (QApplication, 
QDialog, QWidget, QHeaderView,QMessageBox,
QMainWindow,QSpinBox,QHBoxLayout,QVBoxLayout,QLabel,QLineEdit,QPushButton,QTableWidget,QTableWidgetItem
)
from PyQt5.QtGui import QIcon,QFont
from PyQt5.QtCore import Qt, QThread, pyqtSignal,QTimer
import sys
import mysql.connector as mc






class Window(QWidget):
    TITLE="User Management System"
    FONT_FAMILY="Noto Sans CJK HK"
    BASE_STYLES={"button":"""QPushButton {{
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
        }}""","edit_box":f"background-color:#353142;height:25px;font-family:{FONT_FAMILY};padding:5px; font-size:15px",
        "label":f"font-family:{FONT_FAMILY};font-size:15px;",
        
        }
    def __init__(self):
        super().__init__()
        self.setWindowTitle(self.TITLE)
        self.users=None
        self.selected_id=None
        self.mainVbox=QVBoxLayout()
        self.setGeometry(50, 50, 900, 600)
        self.message_label=QLabel("")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setStyleSheet(self.BASE_STYLES['label'])
        self.title_label=QLabel(self.TITLE)
        self.db= mc.connect(host="localhost",user="root",password="",port=3306,database="user_pyqt5_management")
        self.cursor=self.db.cursor(dictionary=True)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.show()
        self.setStyleSheet("background-color:black;color:white")
        self.title_label.setFont(QFont(self.FONT_FAMILY,20,300))
        self.mainVbox.addWidget(self.title_label)
        self.hbox_form=QHBoxLayout()
        self.hbox_btn=QHBoxLayout()        
        self.hbox_list=QHBoxLayout()
        self.mainVbox.addLayout(self.hbox_form)
        self.mainVbox.addWidget(self.message_label)
        self.mainVbox.addLayout(self.hbox_btn)
        self.mainVbox.addLayout(self.hbox_list)
        self.create_form()
        self.create_btn()
        self.create_table_widget()
        self.table_widget.setStyleSheet(f"font-family:{self.FONT_FAMILY};font-size:16px")
        self.table_widget.cellClicked.connect(self.row_clicked)

        self.setTableData()
        self.setLayout(self.mainVbox)
    
    def create_form(self):
        vbox_1=QVBoxLayout()
        vbox_2=QVBoxLayout()
        # name
        hbox=QHBoxLayout()
        name_label=QLabel("Name:")
        self.name_edit=QLineEdit()
        name_label.setStyleSheet(self.BASE_STYLES['label'])
        self.name_edit.setStyleSheet(self.BASE_STYLES['edit_box'])
        hbox.addWidget(name_label)
        hbox.addWidget(self.name_edit)
        vbox_1.addLayout(hbox)
        # Age
        hbox=QHBoxLayout()
        age_label=QLabel("Age:")
        self.age_edit=QSpinBox()
        self.age_edit.setRange(1, 120)
        age_label.setStyleSheet(self.BASE_STYLES['label'])
        self.age_edit.setStyleSheet(self.BASE_STYLES['edit_box'])
        hbox.addWidget(age_label)
        hbox.addWidget(self.age_edit)
        vbox_1.addLayout(hbox)

        # email
        hbox=QHBoxLayout()
        email_label=QLabel("Email:")
        self.email_edit=QLineEdit()
        email_label.setStyleSheet(self.BASE_STYLES['label'])
        self.email_edit.setStyleSheet(self.BASE_STYLES['edit_box'])
        hbox.addWidget(email_label)
        hbox.addWidget(self.email_edit)
        vbox_1.addLayout(hbox)
        # ========================
        hbox=QHBoxLayout()
        phone_label=QLabel("Phone:")
        self.phone_edit=QLineEdit()
        phone_label.setStyleSheet(self.BASE_STYLES['label'])
        self.phone_edit.setStyleSheet(self.BASE_STYLES['edit_box'])
        hbox.addWidget(phone_label)
        hbox.addWidget(self.phone_edit)
        vbox_2.addLayout(hbox)
        
        hbox=QHBoxLayout()
        city_label=QLabel("City:")
        self.city_edit=QLineEdit()
        city_label.setStyleSheet(self.BASE_STYLES['label'])
        self.city_edit.setStyleSheet(self.BASE_STYLES['edit_box'])
        hbox.addWidget(city_label)
        hbox.addWidget(self.city_edit)
        vbox_2.addLayout(hbox)

        hbox=QHBoxLayout()
        state_label=QLabel("State:")
        self.state_edit=QLineEdit()
        state_label.setStyleSheet(self.BASE_STYLES['label'])
        self.state_edit.setStyleSheet(self.BASE_STYLES['edit_box'])
        hbox.addWidget(state_label)
        hbox.addWidget(self.state_edit)
        vbox_2.addLayout(hbox)
        
        self.hbox_form.addLayout(vbox_1)
        self.hbox_form.addLayout(vbox_2)

    def create_btn(self):
        self.save_btn = self.styled_button("Save", "#28a745", "#218838")
        self.save_btn.clicked.connect(self.saveData)
        self.update_btn = self.styled_button("Update", "#007bff", "#0069d9")
        self.update_btn.setEnabled(False)
        self.update_btn.clicked.connect(self.update_data)
        self.delete_btn = self.styled_button("Delete", "#dc3545", "#c82333")
        self.delete_btn.setEnabled(False)
        self.delete_btn.clicked.connect(self.delete_data)
        self.clear_btn = self.styled_button("Clear", "#6c757d", "#5a6268")
        self.clear_btn.clicked.connect(self.clear_data)
        self.save_btn.setShortcut("Ctrl+S")
        self.update_btn.setShortcut("Ctrl+U")
        self.delete_btn.setShortcut("Del")
        self.clear_btn.setShortcut("Ctrl+L")
        self.hbox_btn.addWidget(self.save_btn)
        self.hbox_btn.addWidget(self.update_btn)
        self.hbox_btn.addWidget(self.delete_btn)
        self.hbox_btn.addWidget(self.clear_btn)

    def styled_button(self, text, base, hover):
        btn = QPushButton(text)
        btn.setStyleSheet(
            self.BASE_STYLES["button"].format(base=base, hover=hover)
        )
        return btn

    def create_table_widget(self):
        self.table_widget=QTableWidget()
        self.table_widget.setStyleSheet("border:1px solid #353142; ")
        # self.table_widget.rowCount(6)
        # ===============
        self.table_widget.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_widget.verticalHeader().setVisible(False)

        # ==================
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.hbox_list.addWidget(self.table_widget)

    def setTableData(self):
        try:
            self.cursor.execute("select * from users")
            self.users=self.cursor.fetchall()
            if self.users:
                headers = list(self.users[0].keys())
                headers.pop(0)
                self.table_widget.setColumnCount(len(headers))
                self.table_widget.setRowCount(len(self.users))
                self.table_widget.setHorizontalHeaderLabels(headers)
                self.table_widget.setSelectionMode(QTableWidget.SingleSelection)
                for row, user in enumerate(self.users):
                     for col, key in enumerate(headers):
                           self.table_widget.setItem(row, col, QTableWidgetItem(str(user[key])))
            else:
                self.table_widget.setRowCount(0)
        except Exception as e:
           self.message_set(str(e),False)
    def saveData(self):
        name=self.name_edit.text().strip()
        age=self.age_edit.value()
        email=self.email_edit.text().strip()
        city=self.city_edit.text().strip()
        phone=self.phone_edit.text().strip()
        state=self.state_edit.text().strip()   
        if not all([name, age, email, city, phone, state]):
            self.message_set("Fill The All fields",False)
        else:
            try:
                self.cursor.execute("insert into users(name, age, email, city, phone, state) values(%s,%s,%s,%s,%s,%s)",(name, age, email, city, phone, state))
                self.db.commit()
                self.message_set("User successfully added. ",True)
                self.setTableData()
                self.clear_data() 
            except Exception as e:
                 self.message_set(str(e),False)      
    def row_clicked(self, row, column):
        row = self.table_widget.currentRow()
        if row < 0:
           return
        try:
         self.delete_btn.setEnabled(True)
         self.update_btn.setEnabled(True)
         self.save_btn.setEnabled(False)
         user=self.users[row]
         self.selected_id=user["id"]
         self.name_edit .setText(user['name'])
         self.age_edit.setValue(user['age'])
         self.email_edit.setText(user['email'])
         self.phone_edit.setText(user['phone'])
         self.city_edit.setText(user['city'])
         self.state_edit.setText(user['state'])
        except Exception as e :
             self.message_set(str(e),False)
    def clear_data(self):
        self.name_edit.setText("")
        self.age_edit.setValue(0)
        self.email_edit.setText("")
        self.city_edit.setText("")
        self.phone_edit.setText("")
        self.state_edit.setText("") 
        self.delete_btn.setEnabled(False)
        self.update_btn.setEnabled(False)
        self.save_btn.setEnabled(True)
        self.selected_id=None
    def update_data(self):    
        name=self.name_edit.text().strip()
        age=self.age_edit.value()
        email=self.email_edit.text().strip()
        city=self.city_edit.text().strip()
        phone=self.phone_edit.text().strip()
        state=self.state_edit.text().strip()   
        if not all([name, age, email, city, phone, state]):
              self.message_set("Fill The All fields",False)
        else:
            try:
                self.cursor.execute("UPDATE users SET name=%s,age=%s,email=%s,city=%s,phone=%s,state=%s WHERE id=%s",(name, age, email, city, phone, state, self.selected_id))
                self.db.commit()
                self.message_set("Updated Successfully",True)
                self.setTableData()
                self.clear_data()
            except Exception as e:
                 self.message_set(str(e),False) 
    def delete_data(self):
        try:
          
           reply = QMessageBox.question(
               self, "Confirm Delete",
               "Are you sure?",
               QMessageBox.Yes | QMessageBox.No
           )
           
           if reply == QMessageBox.Yes:  
            self.cursor.execute("DELETE FROM users WHERE id = %s;",(self.selected_id,))
            self.db.commit()
            self.message_set("Deleted successfully",True)
            self.setTableData()
            self.clear_data()
        except Exception as e:
                self.message_set(str(e),False) 
    def message_set(self,message,success):
     color = "green" if success else "red"
     self.message_label.setStyleSheet(
         f"{self.BASE_STYLES['label']} color:{color};"
     )  
     self.message_label.setText(message)
     QTimer.singleShot(5000, lambda: self.message_label.setText(""))


app = QApplication(sys.argv)
window = Window()
sys.exit(app.exec_())
