from PyQt5.QtWidgets import QMenuBar, QAction, QMessageBox, QDockWidget
from PyQt5.QtCore import Qt

class MenuBar(QMenuBar):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.create_menus()
    
    def create_menus(self):
        # 文件菜单
        file_menu = self.addMenu('文件(&F)')
        
        open_action = QAction('打开(&O)', self.parent)
        open_action.setShortcut('Ctrl+O')
        file_menu.addAction(open_action)
        
        save_action = QAction('保存(&S)', self.parent)
        save_action.setShortcut('Ctrl+S')
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('退出(&X)', self.parent)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.parent.close)
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = self.addMenu('编辑(&E)')
        
        copy_action = QAction('复制(&C)', self.parent)
        copy_action.setShortcut('Ctrl+C')
        edit_menu.addAction(copy_action)
        
        paste_action = QAction('粘贴(&V)', self.parent)
        paste_action.setShortcut('Ctrl+V')
        edit_menu.addAction(paste_action)
        
        edit_menu.addSeparator()
        
        select_all_action = QAction('全选(&A)', self.parent)
        select_all_action.setShortcut('Ctrl+A')
        edit_menu.addAction(select_all_action)
        
        # 视图菜单
        view_menu = self.addMenu('视图(&V)')
        
        zoom_in_action = QAction('放大(&+)', self.parent)
        zoom_in_action.setShortcut('Ctrl++')
        view_menu.addAction(zoom_in_action)
        
        zoom_out_action = QAction('缩小(&-)', self.parent)
        zoom_out_action.setShortcut('Ctrl+-')
        view_menu.addAction(zoom_out_action)
        
        view_menu.addSeparator()
        
        # 添加停靠窗口控制动作
        log_dock = self.parent.findChild(QDockWidget, "log_dock")
        prop_dock = self.parent.findChild(QDockWidget, "prop_dock")
        
        if log_dock:
            log_action = log_dock.toggleViewAction()
            log_action.setText("显示日志窗口")
            view_menu.addAction(log_action)
        
        if prop_dock:
            prop_action = prop_dock.toggleViewAction()
            prop_action.setText("显示属性窗口")
            view_menu.addAction(prop_action)
        
        view_menu.addSeparator()
        
        restore_action = QAction("还原所有窗口", self.parent)
        restore_action.triggered.connect(self.parent.restoreDockWindows)
        view_menu.addAction(restore_action)
        
        # 工具菜单
        tools_menu = self.addMenu('工具(&T)')
        
        settings_action = QAction('设置(&S)', self.parent)
        settings_action.setShortcut('Ctrl+,')
        tools_menu.addAction(settings_action)
        
        tools_menu.addSeparator()
        
        calibrate_action = QAction('校准(&C)', self.parent)
        tools_menu.addAction(calibrate_action)
        
        # 帮助菜单
        help_menu = self.addMenu('帮助(&H)')
        
        about_action = QAction('关于(&A)', self.parent)
        about_action.triggered.connect(self.show_about_dialog)
        help_menu.addAction(about_action)
        
        help_menu.addSeparator()
        
        manual_action = QAction('使用手册(&M)', self.parent)
        manual_action.setShortcut('F1')
        help_menu.addAction(manual_action)
        
        check_update_action = QAction('检查更新(&U)', self.parent)
        help_menu.addAction(check_update_action)
    
    def show_about_dialog(self):
        """显示关于对话框"""
        QMessageBox.about(self.parent, "关于",
            "YOLO 目标检测系统\n\n"
            "版本: 1.0.0\n"
            "基于 YOLOv5/YOLOv8 的目标检测系统\n\n"
            "© 2025 All Rights Reserved") 