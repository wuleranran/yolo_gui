from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QGroupBox, QLabel,
                           QCheckBox, QComboBox, QScrollArea)

class RightPanel(QWidget):
    advanced_settings_changed = pyqtSignal()  # 添加高级设置变化信号
    category_filter_changed = pyqtSignal()    # 添加类别过滤变化信号

    def __init__(self, parent=None):
        super(RightPanel, self).__init__(parent)
        self.main_window = parent  # 保存对主窗口的直接引用
        self.initUI()
        self.is_video = False

    def initUI(self):
        # 创建主布局
        right_layout = QVBoxLayout(self)
        right_layout.setSpacing(15)  # 增加组件之间的间距
        right_layout.setContentsMargins(10, 10, 10, 10)  # 设置边距
        
        # 检测结果统计
        stats_group = QGroupBox("检测统计")
        stats_layout = QVBoxLayout()
        stats_layout.setSpacing(10)  # 增加组件之间的间距
        
        # 添加统计信息
        self.total_detections_label = QLabel("总检测数: 0")
        self.current_frame_label = QLabel("当前帧: 0")
        self.fps_label = QLabel("FPS: 0")
        self.processing_time_label = QLabel("处理时间: 0ms")
        self.processing_time_label.setFixedWidth(120)
        
        # 设置标签样式
        for label in [self.total_detections_label, self.current_frame_label, 
                     self.fps_label, self.processing_time_label]:
            label.setStyleSheet("font-size: 12px; font-weight: bold;")
            label.setMinimumHeight(25)
            stats_layout.addWidget(label)
        
        stats_group.setLayout(stats_layout)
        
        # 类别过滤器
        filter_group = QGroupBox("类别过滤")
        filter_layout = QVBoxLayout()
        filter_layout.setSpacing(8)

        # 创建滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(140)  # 设置最小高度
        
        # 创建容器widget
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(8)
        
        # 添加类别复选框
        self.category_checkboxes = []
        # 初始时添加一个占位复选框，后续会通过update_categories更新
        checkbox = QCheckBox("等待模型加载...")
        checkbox.setChecked(True)
        checkbox.setEnabled(True)  # 设置为可用状态
        self.category_checkboxes.append(checkbox)
        scroll_layout.addWidget(checkbox)
        
        scroll.setWidget(scroll_content)
        filter_layout.addWidget(scroll)
        filter_group.setLayout(filter_layout)
        
        # 高级设置
        advanced_group = QGroupBox("高级设置")
        advanced_layout = QVBoxLayout()
        advanced_layout.setSpacing(10)  # 增加组件之间的间距
        
        # 创建复选框
        self.advanced_checkboxes = [
            QCheckBox("显示检测框"),
            QCheckBox("显示标签"),
            QCheckBox("显示置信度")
        ]
        
        # 设置默认值
        self.advanced_checkboxes[0].setChecked(True)
        self.advanced_checkboxes[1].setChecked(True)
        self.advanced_checkboxes[2].setChecked(True)
        
        # 连接信号
        for checkbox in self.advanced_checkboxes:
            checkbox.stateChanged.connect(self.on_advanced_settings_changed)
            advanced_layout.addWidget(checkbox)
        
        # 添加颜色设置
        color_label = QLabel("边界框颜色:")
        color_label.setStyleSheet("font-size: 12px; font-weight: bold;")
        color_label.setMinimumHeight(25)  # 设置标签最小高度
        
        self.color_combo = QComboBox()
        self.color_combo.addItems(["红色", "绿色", "蓝色", "黄色", "自定义"])
        self.color_combo.setMinimumHeight(30)  # 设置下拉框最小高度
        self.color_combo.setStyleSheet("font-size: 12px;")
        # 连接颜色变化信号
        self.color_combo.currentTextChanged.connect(self.on_color_changed)
        
        advanced_layout.addWidget(color_label)
        advanced_layout.addWidget(self.color_combo)
        
        advanced_group.setLayout(advanced_layout)
        
        right_layout.addWidget(stats_group)
        right_layout.addWidget(filter_group)
        right_layout.addWidget(advanced_group)
        right_layout.addStretch() 

    def update_stats(self, total_detections, processing_time, current_frame=None, fps=None):
        """更新统计信息"""
        self.total_detections_label.setText(f"总检测数: {total_detections}")
        self.processing_time_label.setText(f"处理时间: {processing_time:.1f}ms")
        
        if self.is_video and current_frame is not None and fps is not None:
            self.current_frame_label.setText(f"当前帧: {current_frame}")
            self.fps_label.setText(f"FPS: {fps:.1f}")
            self.current_frame_label.show()
            self.fps_label.show()
        else:
            self.current_frame_label.hide()
            self.fps_label.hide()

    def set_input_type(self, is_video):
        """设置输入类型（图片/视频）"""
        self.is_video = is_video
        if not is_video:
            self.current_frame_label.hide()
            self.fps_label.hide()
        else:
            self.current_frame_label.show()
            self.fps_label.show()

    def update_categories(self, class_names):
        """更新类别复选框"""
        # 清除现有的复选框
        for checkbox in self.category_checkboxes:
            checkbox.deleteLater()
        self.category_checkboxes.clear()
        
        # 获取滚动区域的布局
        scroll = self.findChild(QScrollArea)
        if scroll:
            scroll_content = scroll.widget()
            scroll_layout = scroll_content.layout()
            
            # 清除现有布局中的所有项目
            while scroll_layout.count():
                item = scroll_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            # 添加新的复选框
            for class_name in class_names:
                checkbox = QCheckBox(class_name)
                checkbox.setChecked(True)
                # 断开之前的连接（如果有的话）
                try:
                    checkbox.stateChanged.disconnect()
                except:
                    pass
                # 重新连接信号
                checkbox.stateChanged.connect(self.on_category_filter_changed)
                self.category_checkboxes.append(checkbox)
                scroll_layout.addWidget(checkbox)

    def on_advanced_settings_changed(self):
        """处理高级设置变化"""
        # 如果正在处理视频，不触发重新检测
        if not self.is_video:
            self.advanced_settings_changed.emit()
            # 如果是批量处理模式，重新处理当前图片
            if hasattr(self.main_window, 'center_panel'):
                if self.main_window.center_panel.tab_widget.currentIndex() == 1:  # 批量处理标签页
                    if (self.main_window.center_panel.current_image_index >= 0 and 
                        self.main_window.center_panel.current_image_index < len(self.main_window.center_panel.image_list)):
                        image_path = self.main_window.center_panel.image_list[self.main_window.center_panel.current_image_index]
                        if image_path in self.main_window.center_panel.processed_results:
                            self.main_window.center_panel.display_detection_results(
                                image_path, 
                                self.main_window.center_panel.processed_results[image_path]
                            )

    def on_category_filter_changed(self):
        """处理类别过滤变化"""
        # 如果正在处理视频，不触发重新检测
        if not self.is_video:
            self.category_filter_changed.emit()
            # 如果是批量处理模式，重新处理当前图片
            if hasattr(self.main_window, 'center_panel'):
                if self.main_window.center_panel.tab_widget.currentIndex() == 1:  # 批量处理标签页
                    if (self.main_window.center_panel.current_image_index >= 0 and 
                        self.main_window.center_panel.current_image_index < len(self.main_window.center_panel.image_list)):
                        image_path = self.main_window.center_panel.image_list[self.main_window.center_panel.current_image_index]
                        if image_path in self.main_window.center_panel.processed_results:
                            self.main_window.center_panel.display_detection_results(
                                image_path, 
                                self.main_window.center_panel.processed_results[image_path]
                            )

    def on_color_changed(self):
        """处理颜色变化"""
        # 如果正在处理视频，不触发重新检测
        if not self.is_video:
            self.advanced_settings_changed.emit()
            # 如果是批量处理模式，重新处理当前图片
            if hasattr(self.main_window, 'center_panel'):
                if self.main_window.center_panel.tab_widget.currentIndex() == 1:  # 批量处理标签页
                    if (self.main_window.center_panel.current_image_index >= 0 and 
                        self.main_window.center_panel.current_image_index < len(self.main_window.center_panel.image_list)):
                        image_path = self.main_window.center_panel.image_list[self.main_window.center_panel.current_image_index]
                        if image_path in self.main_window.center_panel.processed_results:
                            self.main_window.center_panel.display_detection_results(
                                image_path, 
                                self.main_window.center_panel.processed_results[image_path]
                            )

    def reset_all_settings(self):
        """重置所有设置到默认状态"""
        # 重置高级设置
        for checkbox in self.advanced_checkboxes:
            checkbox.setChecked(True)
        
        # 重置类别过滤
        for checkbox in self.category_checkboxes:
            checkbox.setChecked(True)
        
        # 重置颜色设置
        self.color_combo.setCurrentText("绿色")
        
        # 重置统计信息
        self.update_stats(0, 0)
        
        # 如果有属性面板，也重置
        if hasattr(self.main_window, 'prop_dock'):
            self.main_window.prop_dock.update_file_info({})
            self.main_window.prop_dock.update_media_info({})
            self.main_window.prop_dock.update_detection_info({}) 