from PyQt5.QtWidgets import QDockWidget, QTreeWidget, QTreeWidgetItem, QLabel, QVBoxLayout, QWidget, QPushButton
from PyQt5.QtCore import Qt, QSize, QPoint, QEvent
from PyQt5.QtGui import QFont, QColor, QIcon

class PropDock(QDockWidget):
    def __init__(self, parent=None):
        super().__init__("属性", parent)
        self.setObjectName("prop_dock")
        self.setMinimumWidth(300)  # 设置最小宽度
        
        # 设置停靠窗口特性
        self.setFeatures(QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetMovable)
        
        # 创建主容器
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(2, 2, 2, 2)  # 减小边距
        layout.setSpacing(2)  # 减小间距
        
        # 创建标题标签
        self.title_label = QLabel("文件信息")
        self.title_label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                font-weight: bold;
                padding: 2px;
            }
        """)
        layout.addWidget(self.title_label)
        
        # 创建属性树
        self.prop_widget = QTreeWidget()
        self.prop_widget.setHeaderLabels(["属性", "值"])
        self.prop_widget.setStyleSheet("""
            QTreeWidget {
                border: none;
                background-color: transparent;
            }
            QTreeWidget::item {
                height: 20px;
                padding: 1px;
            }
            QHeaderView::section {
                padding: 2px;
                border: none;
            }
        """)
        self.prop_widget.setColumnWidth(0, 120)  # 减小属性列宽度
        layout.addWidget(self.prop_widget)
        
        self.setWidget(container)
        
        # 初始化属性组
        self.init_property_groups()
        
        # 默认折叠
        self.setVisible(False)
        
        # 创建展开按钮
        self.expand_button = QPushButton()
        self.expand_button.setFixedSize(16, 60)  # 减小按钮大小
        self.expand_button.setText("<")
        self.expand_button.setStyleSheet("""
            QPushButton {
                background-color: #E0E0E0;
                border: none;
                border-radius: 2px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #BDBDBD;
            }
        """)
        self.expand_button.clicked.connect(self.toggle_visibility)
        
        # 将按钮添加到父窗口
        if parent:
            self.expand_button.setParent(parent)
            self.update_button_position()
            parent.installEventFilter(self)
    
    def update_button_position(self):
        """更新按钮位置"""
        if self.parent():
            # 获取父窗口的几何信息
            parent_rect = self.parent().rect()
            # 计算按钮位置
            x = parent_rect.right() - self.expand_button.width()
            y = (parent_rect.height() - self.expand_button.height()) // 2
            # 设置按钮位置
            self.expand_button.move(x, y)
    
    def toggle_visibility(self):
        """切换属性面板的可见性"""
        self.setVisible(not self.isVisible())
        if self.isVisible():
            self.expand_button.setText("<")
        else:
            self.expand_button.setText(">")
    
    def resizeEvent(self, event):
        """处理窗口大小改变事件"""
        super().resizeEvent(event)
        self.update_button_position()
    
    def moveEvent(self, event):
        """处理窗口移动事件"""
        super().moveEvent(event)
        self.update_button_position()
    
    def showEvent(self, event):
        """处理显示事件"""
        super().showEvent(event)
        self.update_button_position()
    
    def hideEvent(self, event):
        """处理隐藏事件"""
        super().hideEvent(event)
        self.update_button_position()

    def eventFilter(self, obj, event):
        if obj == self.parent() and event.type() in (QEvent.Resize, QEvent.Move):
            self.update_button_position()
        return super().eventFilter(obj, event)
    
    def init_property_groups(self):
        """初始化属性组"""
        # 文件信息组
        self.file_group = QTreeWidgetItem(self.prop_widget, ["文件信息"])
        self.file_group.setExpanded(True)
        self.add_property(self.file_group, "文件名", "-")
        self.add_property(self.file_group, "文件类型", "-")
        self.add_property(self.file_group, "文件大小", "-")
        self.add_property(self.file_group, "创建时间", "-")
        
        # 媒体信息组
        self.media_group = QTreeWidgetItem(self.prop_widget, ["媒体信息"])
        self.media_group.setExpanded(True)
        self.add_property(self.media_group, "分辨率", "-")
        self.add_property(self.media_group, "帧率", "-")
        self.add_property(self.media_group, "时长", "-")
        self.add_property(self.media_group, "总帧数", "-")
        
        # 检测信息组
        self.detection_group = QTreeWidgetItem(self.prop_widget, ["检测信息"])
        self.detection_group.setExpanded(True)
        self.add_property(self.detection_group, "检测时间", "-")
        self.add_property(self.detection_group, "检测数量", "-")
        self.add_property(self.detection_group, "置信度阈值", "-")
        self.add_property(self.detection_group, "IOU阈值", "-")
        
        # 设置组标题样式
        for group in [self.file_group, self.media_group, self.detection_group]:
            font = QFont()
            font.setBold(True)
            group.setFont(0, font)
            group.setFont(1, font)
    
    def add_property(self, parent, name, value):
        """添加属性项"""
        item = QTreeWidgetItem(parent, [name, str(value)])
        return item
    
    def update_file_info(self, file_info):
        """更新文件信息"""
        for key, value in file_info.items():
            self.update_property(self.file_group, key, value)
    
    def update_media_info(self, media_info):
        """更新媒体信息"""
        for key, value in media_info.items():
            self.update_property(self.media_group, key, value)
    
    def update_detection_info(self, detection_info):
        """更新检测信息"""
        for key, value in detection_info.items():
            self.update_property(self.detection_group, key, value)
    
    def update_property(self, group, name, value):
        """更新属性值"""
        for i in range(group.childCount()):
            item = group.child(i)
            if item.text(0) == name:
                item.setText(1, str(value))
                return 