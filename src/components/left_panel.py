from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QPushButton, QGroupBox,
                           QListWidget, QSlider, QLabel, QHBoxLayout, QFileDialog, QMessageBox)
import os

class LeftPanel(QWidget):
    open_image_signal = pyqtSignal()
    model_selected_signal = pyqtSignal(str)
    conf_threshold_changed = pyqtSignal(float)  # 添加置信度阈值变化信号
    iou_threshold_changed = pyqtSignal(float)   # 添加IOU阈值变化信号
    open_folder_signal = pyqtSignal()  # 添加打开文件夹信号

    def __init__(self, parent=None):
        super(LeftPanel, self).__init__(parent)
        self.initUI()

    def initUI(self):
        # 创建主布局
        left_layout = QVBoxLayout(self)
        left_layout.setSpacing(15)  # 增加组件之间的间距
        left_layout.setContentsMargins(10, 10, 10, 10)  # 设置边距
        
        # 文件管理组
        file_group = QGroupBox("文件管理")
        file_layout = QVBoxLayout()
        file_layout.setSpacing(10)  # 增加按钮之间的间距
        
        # 添加文件按钮
        self.btn_open_image = QPushButton("打开图片")
        self.btn_open_video = QPushButton("打开视频")
        self.btn_open_folder = QPushButton("打开文件夹")
        
        # 设置按钮最小高度
        for btn in [self.btn_open_image, self.btn_open_video, self.btn_open_folder]:
            btn.setMinimumHeight(35)
        
        file_layout.addWidget(self.btn_open_image)
        file_layout.addWidget(self.btn_open_video)
        file_layout.addWidget(self.btn_open_folder)
        file_group.setLayout(file_layout)
        
        # 模型选择组
        model_group = QGroupBox("模型选择")
        model_layout = QVBoxLayout()
        model_layout.setSpacing(10)  # 增加组件之间的间距
        
        # 添加按钮布局
        model_btn_layout = QHBoxLayout()
        
        # 选择模型文件按钮
        self.btn_select_model = QPushButton("选择模型文件")
        self.btn_select_model.clicked.connect(self.select_model_file)
        model_btn_layout.addWidget(self.btn_select_model)
        
        # 选择模型文件夹按钮
        self.btn_select_model_dir = QPushButton("选择模型文件夹")
        self.btn_select_model_dir.clicked.connect(self.select_model_dir)
        model_btn_layout.addWidget(self.btn_select_model_dir)
        
        model_layout.addLayout(model_btn_layout)
        
        # 当前选择的模型显示
        self.current_model_label = QLabel("当前模型: 未选择")
        self.current_model_label.setWordWrap(True)  # 允许文本换行
        model_layout.addWidget(self.current_model_label)
        
        # 模型列表
        self.model_list = QListWidget()
        self.model_list.itemClicked.connect(self.on_model_selected)
        model_layout.addWidget(self.model_list)
        
        model_group.setLayout(model_layout)

        # 阈值控制组
        threshold_group = QGroupBox("检测阈值")
        threshold_layout = QVBoxLayout()
        threshold_layout.setSpacing(10)

        # 置信度阈值控制
        conf_layout = QVBoxLayout()
        conf_label = QLabel("置信度阈值")
        self.conf_threshold = QSlider(Qt.Horizontal)
        self.conf_threshold.setMinimum(0)
        self.conf_threshold.setMaximum(100)
        self.conf_threshold.setValue(50)  # 默认值50%
        self.conf_threshold.setTickPosition(QSlider.TicksBelow)
        self.conf_threshold.setTickInterval(10)
        conf_layout.addWidget(conf_label)
        conf_layout.addWidget(self.conf_threshold)
        threshold_layout.addLayout(conf_layout)

        # IOU阈值控制
        iou_layout = QVBoxLayout()
        iou_label = QLabel("IOU阈值")
        self.iou_threshold = QSlider(Qt.Horizontal)
        self.iou_threshold.setMinimum(0)
        self.iou_threshold.setMaximum(100)
        self.iou_threshold.setValue(45)  # 默认值45%
        self.iou_threshold.setTickPosition(QSlider.TicksBelow)
        self.iou_threshold.setTickInterval(10)
        iou_layout.addWidget(iou_label)
        iou_layout.addWidget(self.iou_threshold)
        threshold_layout.addLayout(iou_layout)

        threshold_group.setLayout(threshold_layout)
        
        left_layout.addWidget(file_group)
        left_layout.addWidget(model_group)
        left_layout.addWidget(threshold_group)
        left_layout.addStretch()

        # 连接信号
        self.btn_open_image.clicked.connect(self.open_image_signal.emit)
        self.btn_open_folder.clicked.connect(self.open_folder_signal.emit)  # 连接文件夹按钮信号
        self.model_list.currentTextChanged.connect(self.model_selected_signal.emit)
        
        # 连接滑块信号
        self.conf_threshold.valueChanged.connect(self.on_conf_changed)
        self.iou_threshold.valueChanged.connect(self.on_iou_changed)

    def set_model_list(self, model_files):
        self.model_list.clear()
        for model_file in model_files:
            self.model_list.addItem(model_file)
        if model_files:
            self.model_list.setCurrentRow(0)

    def open_image(self):
        self.open_image_signal.emit() 

    def on_conf_changed(self, value):
        """处理置信度阈值变化"""
        self.conf_threshold.setToolTip(f"{value}%")  # 更新tooltip
        self.conf_threshold_changed.emit(value / 100.0)

    def on_iou_changed(self, value):
        """处理IOU阈值变化"""
        self.iou_threshold.setToolTip(f"{value}%")  # 更新tooltip
        self.iou_threshold_changed.emit(value / 100.0)

    def select_model_file(self):
        """选择单个模型文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择模型文件", "", "模型文件 (*.pt)"
        )
        if file_path:
            # 清空列表并添加新选择的模型
            self.model_list.clear()
            model_name = os.path.basename(file_path)
            self.model_list.addItem(model_name)
            self.current_model_label.setText(f"当前模型: {model_name}")
            # 发送完整路径
            self.model_selected_signal.emit(file_path)
            # 获取主窗口实例并调用log方法
            main_window = self.window()
            if hasattr(main_window, 'log'):
                main_window.log(f"已选择模型: {model_name}")
            
    def select_model_dir(self):
        """选择模型文件夹"""
        dir_path = QFileDialog.getExistingDirectory(self, "选择模型文件夹")
        if dir_path:
            # 清空列表
            self.model_list.clear()
            
            # 获取文件夹中的所有.pt文件
            model_files = [f for f in os.listdir(dir_path) if f.endswith('.pt')]
            
            if not model_files:
                QMessageBox.warning(self, "警告", "所选文件夹中没有找到模型文件！")
                return
                
            # 添加所有模型到列表
            for model_file in model_files:
                self.model_list.addItem(model_file)
            
            # 获取主窗口实例并调用log方法
            main_window = self.window()
            if hasattr(main_window, 'log'):
                main_window.log(f"已加载 {len(model_files)} 个模型文件")
            
    def on_model_selected(self, item):
        """处理模型选择事件"""
        model_name = item.text()
        self.current_model_label.setText(f"当前模型: {model_name}")
        
        # 获取当前选择的文件夹路径（如果有）
        current_dir = None
        for i in range(self.model_list.count()):
            if self.model_list.item(i).text() == model_name:
                # 如果是从文件夹加载的模型，需要构建完整路径
                if self.model_list.count() > 1:  # 如果列表中有多个模型，说明是从文件夹加载的
                    # 获取父窗口
                    main_window = self.window()
                    if hasattr(main_window, 'current_model_path'):
                        current_dir = os.path.dirname(main_window.current_model_path)
                    if current_dir:
                        model_path = os.path.join(current_dir, model_name)
                        self.model_selected_signal.emit(model_path)
                    else:
                        self.model_selected_signal.emit(model_name)
                else:
                    # 如果是单个文件，直接发送模型名称
                    self.model_selected_signal.emit(model_name)
                break
        
        # 获取主窗口实例并调用log方法
        main_window = self.window()
        if hasattr(main_window, 'log'):
            main_window.log(f"已选择模型: {model_name}") 