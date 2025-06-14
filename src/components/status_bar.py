from PyQt5.QtWidgets import QStatusBar

class StatusBar(QStatusBar):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.showMessage('就绪')
    
    def update_status(self, message):
        """更新状态栏消息"""
        self.showMessage(message) 