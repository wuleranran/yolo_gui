from PyQt5.QtWidgets import QToolBar, QAction
from PyQt5.QtCore import Qt, QSize
import qdarkstyle
from qdarkstyle.light.palette import LightPalette
from qdarkstyle.dark.palette import DarkPalette

class ToolBar(QToolBar):
    def __init__(self, parent=None):
        super(ToolBar, self).__init__(parent)
        self.parent = parent
        self.is_dark_theme = True  # 默认使用暗色主题
        self.initUI()

    def initUI(self):
        self.setMovable(False)
        self.setIconSize(QSize(24, 24))
        
        # 创建动作字典
        self.actions = {}
        
        # 添加打开按钮
        self.actions['打开'] = QAction('打开', self.parent)
        self.addAction(self.actions['打开'])
        
        # 添加保存按钮
        self.actions['保存'] = QAction('保存', self.parent)
        self.addAction(self.actions['保存'])
        
        self.addSeparator()
        
        # 添加开始检测按钮
        self.actions['开始检测'] = QAction('开始检测', self.parent)
        self.addAction(self.actions['开始检测'])
        
        # 添加停止检测按钮
        self.actions['停止检测'] = QAction('停止检测', self.parent)
        self.actions['停止检测'].setEnabled(False)
        self.addAction(self.actions['停止检测'])
        
        self.addSeparator()
        
        # 添加主题切换按钮
        self.actions['主题切换'] = QAction('主题切换', self.parent)
        self.addAction(self.actions['主题切换'])
        
        # 添加还原窗口按钮
        self.actions['还原窗口'] = QAction('还原窗口', self.parent)
        self.actions['还原窗口'].triggered.connect(self.parent.restoreDockWindows)
        self.addAction(self.actions['还原窗口'])
