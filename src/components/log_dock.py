from PyQt5.QtWidgets import QDockWidget, QTextEdit

class LogDock(QDockWidget):
    def __init__(self, parent=None):
        super().__init__("日志", parent)
        self.setObjectName("log_dock")
        
        # 创建日志文本框
        self.log_widget = QTextEdit()
        self.log_widget.setReadOnly(True)
        self.setWidget(self.log_widget)
        
    def append_log(self, message):
        self.log_widget.append(message)