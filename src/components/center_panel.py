from PyQt5.QtCore import Qt, QSize, QThread, pyqtSignal
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget,
                           QTabWidget, QListWidget, QListWidgetItem, QPushButton,
                           QFileDialog, QSplitter, QScrollArea, QProgressBar,
                           QMessageBox, QFrame, QTableWidgetItem, QSizePolicy)
from PyQt5.QtGui import QPixmap, QImage, QIcon
import os
import cv2
import time

class ProcessThread(QThread):
    progress_updated = pyqtSignal(int)
    processing_finished = pyqtSignal()
    error_occurred = pyqtSignal(str)
    result_ready = pyqtSignal(str, object)  # 添加结果信号
    
    def __init__(self, parent, image_list, model, conf_threshold, iou_threshold):
        super().__init__(parent)
        self.image_list = image_list
        self.model = model
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.is_running = True
        
    def run(self):
        try:
            total_images = len(self.image_list)
            for i, image_path in enumerate(self.image_list):
                if not self.is_running:
                    break
                    
                try:
                    image = cv2.imread(image_path)
                    if image is not None:
                        # 使用模型进行检测
                        results = self.model(image, conf=self.conf_threshold, iou=self.iou_threshold)[0]
                        # 发送处理结果
                        self.result_ready.emit(image_path, results)
                        
                except Exception as e:
                    self.error_occurred.emit(f"处理图片 {os.path.basename(image_path)} 时出错: {str(e)}")
                
                # 更新进度
                progress = int((i + 1) / total_images * 100)
                self.progress_updated.emit(progress)
                time.sleep(0.1)
                
            self.processing_finished.emit()
            
        except Exception as e:
            self.error_occurred.emit(f"批量处理过程中出错: {str(e)}")
            
    def stop(self):
        self.is_running = False

class CenterPanel(QWidget):
    def __init__(self, parent=None):
        super(CenterPanel, self).__init__(parent)
        self.parent = parent
        self.image_list = []
        self.current_image_index = -1
        self.process_thread = None
        self.processed_results = {}  # 存储处理结果
        self.initUI()
        
        # 连接左侧面板的信号
        if self.parent and hasattr(self.parent, 'left_panel'):
            self.parent.left_panel.open_folder_signal.connect(self.select_folder)

    def initUI(self):
        # 创建主布局
        center_layout = QVBoxLayout(self)
        center_layout.setSpacing(5)  # 减小间距
        center_layout.setContentsMargins(2, 2, 2, 2)  # 减小边距
        
        # 图像显示区域
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("border: 1px solid #cccccc;")  # 减小边框
        self.image_label.setMinimumSize(400, 300)  # 设置最小尺寸
        self.image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)  # 设置大小策略
        self.image_label.setText("请选择图片或视频文件")  # 设置占位符文本
        
        # 检测结果表格
        self.result_table = QTableWidget()
        self.result_table.setColumnCount(5)
        self.result_table.setHorizontalHeaderLabels(["类别", "置信度", "位置", "大小", "ID"])
        self.result_table.horizontalHeader().setStretchLastSection(True)
        self.result_table.verticalHeader().setDefaultSectionSize(30)
        self.result_table.setFixedHeight(120)  # 固定表格高度为120像素
        
        # 添加标签页
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane { 
                border: 1px solid #cccccc;
                margin: 0px;
            }
            QFrame {
                border: none;
                margin: 0px;
            }
        """)
        
        # 连接标签页切换信号
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        
        # 实时检测标签页
        realtime_tab = QWidget()
        realtime_layout = QVBoxLayout()
        realtime_layout.setContentsMargins(2, 2, 2, 2)  # 减小边距
        realtime_layout.setSpacing(2)  # 减小间距
        realtime_layout.addWidget(self.image_label)
        realtime_tab.setLayout(realtime_layout)
        
        # 批量处理标签页
        batch_tab = QWidget()
        batch_layout = QVBoxLayout()
        batch_layout.setContentsMargins(2, 2, 2, 2)  # 减小边距
        batch_layout.setSpacing(2)  # 减小间距
        
        # 创建批量处理的水平布局
        batch_h_layout = QHBoxLayout()
        batch_h_layout.setSpacing(2)  # 减小间距
        batch_h_layout.setContentsMargins(0, 0, 0, 0)  # 移除边距
        
        # 左侧预览区域
        left_panel = QFrame()
        # left_panel.setFrameStyle(QFrame.NoFrame)  # 移除边框
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(2, 2, 2, 2)  # 减小边距
        left_layout.setSpacing(2)  # 减小间距
        
        # 添加选择文件夹按钮
        self.select_folder_btn = QPushButton("选择文件夹")
        self.select_folder_btn.clicked.connect(self.select_folder)
        left_layout.addWidget(self.select_folder_btn)
        
        # 创建预览列表
        self.preview_list = QListWidget()
        self.preview_list.setViewMode(QListWidget.IconMode)
        self.preview_list.setIconSize(QSize(50, 50))
        self.preview_list.setResizeMode(QListWidget.Adjust)
        self.preview_list.setSpacing(2)  # 减小间距
        self.preview_list.setWrapping(True)
        self.preview_list.setMovement(QListWidget.Static)
        self.preview_list.setGridSize(QSize(75, 75))
        self.preview_list.itemClicked.connect(self.on_preview_clicked)
        left_layout.addWidget(self.preview_list)
        
        # 右侧显示区域
        right_panel = QFrame()
        # right_panel.setFrameStyle(QFrame.NoFrame)  # 移除边框
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(2, 2, 2, 2)  # 减小边距
        right_layout.setSpacing(2)  # 减小间距
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setFrameStyle(QFrame.NoFrame)  # 移除边框
        scroll_area.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)  # 设置大小策略
        
        # 创建显示标签
        self.batch_image_label = QLabel()
        self.batch_image_label.setAlignment(Qt.AlignCenter)
        self.batch_image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)  # 设置大小策略
        self.batch_image_label.setMinimumSize(400, 300)  # 设置最小尺寸
        self.batch_image_label.setStyleSheet("border: 1px solid #cccccc;")
        self.batch_image_label.setText("请选择文件夹进行批量处理")  # 设置占位符文本
        
        scroll_area.setWidget(self.batch_image_label)
        right_layout.addWidget(scroll_area)
        
        # 添加进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        right_layout.addWidget(self.progress_bar)
        
        # 添加处理按钮
        self.process_btn = QPushButton("开始处理")
        self.process_btn.clicked.connect(self.toggle_batch_processing)
        right_layout.addWidget(self.process_btn)
        
        # 设置左右面板的比例
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)  # 防止面板被完全折叠
        splitter.setHandleWidth(2)  # 减小分隔条宽度
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setSizes([180, 600])
        
        batch_h_layout.addWidget(splitter)
        batch_tab.setLayout(batch_h_layout)
        
        # 添加标签页
        self.tab_widget.addTab(realtime_tab, "实时检测")
        self.tab_widget.addTab(batch_tab, "批量处理")
        
        # 添加到主布局
        center_layout.addWidget(self.tab_widget)
        center_layout.addWidget(self.result_table)

    def select_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, "选择图片文件夹")
        if folder_path:
            self.image_list = []
            self.preview_list.clear()
            
            # 支持的图片格式
            image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.gif')
            
            # 遍历文件夹中的所有图片
            for file_name in os.listdir(folder_path):
                if file_name.lower().endswith(image_extensions):
                    file_path = os.path.join(folder_path, file_name)
                    self.image_list.append(file_path)
                    
                    # 创建预览项
                    item = QListWidgetItem()
                    pixmap = QPixmap(file_path)
                    scaled_pixmap = pixmap.scaled(80, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)  # 减小预览图大小
                    item.setIcon(QIcon(scaled_pixmap))
                    item.setText(file_name)
                    item.setSizeHint(QSize(80, 80))  # 减小项目大小
                    self.preview_list.addItem(item)
            
            if self.image_list:
                self.parent.log(f"已加载 {len(self.image_list)} 张图片")
                self.process_btn.setEnabled(True)
                # 切换到批量处理标签页
                self.tab_widget.setCurrentIndex(1)  # 1 是批量处理标签页的索引
            else:
                self.parent.log("未找到图片文件", level='warning')
                self.process_btn.setEnabled(False)

    def on_tab_changed(self, index):
        """处理标签页切换事件"""
        # 重置右侧面板的所有设置
        if hasattr(self.parent, 'right_panel'):
            self.parent.right_panel.reset_all_settings()
        
        # 清空结果表格
        self.result_table.setRowCount(0)
        
        if index == 0:  # 实时检测标签页
            # 清空图片显示
            self.image_label.clear()
            self.image_label.setText("请选择图片或视频文件")
            
        elif index == 1:  # 批量处理标签页
            # 清空批量处理显示
            self.batch_image_label.clear()
            self.batch_image_label.setText("请选择文件夹进行批量处理")
            
            # 如果有当前显示的图片，重新处理以应用新设置
            if self.current_image_index >= 0 and self.current_image_index < len(self.image_list):
                image_path = self.image_list[self.current_image_index]
                if image_path in self.processed_results:
                    self.display_detection_results(image_path, self.processed_results[image_path])

    def on_preview_clicked(self, item):
        index = self.preview_list.row(item)
        if 0 <= index < len(self.image_list):
            self.current_image_index = index
            image_path = self.image_list[index]
            
            # 更新文件信息
            file_info = {
                "文件名": os.path.basename(image_path),
                "文件类型": os.path.splitext(image_path)[1][1:].upper(),
                "文件大小": f"{os.path.getsize(image_path) / 1024:.1f} KB",
                "创建时间": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getctime(image_path)))
            }
            self.parent.prop_dock.update_file_info(file_info)
            
            # 如果已经有处理结果，显示处理后的图片和相关信息
            if image_path in self.processed_results:
                results = self.processed_results[image_path]
                self.display_detection_results(image_path, results)
                
                # 更新检测统计信息
                start_time = time.time()
                elapsed = (time.time() - start_time) * 1000  # 转换为毫秒
                self.parent.right_panel.update_stats(
                    total_detections=len(results.boxes),
                    processing_time=elapsed
                )
                
                # 更新类别过滤复选框 - 保持复选框可用
                if hasattr(self.parent.model, 'names'):
                    for checkbox in self.parent.right_panel.category_checkboxes:
                        checkbox.setEnabled(True)  # 始终保持复选框可用
                
                # 更新检测阈值显示
                self.parent.left_panel.conf_threshold.setValue(int(self.parent.conf_threshold * 100))
                self.parent.left_panel.iou_threshold.setValue(int(self.parent.iou_threshold * 100))
                
            else:
                # 否则显示原始图片
                self.display_image(image_path)
                # 清空统计信息
                self.parent.right_panel.update_stats(0, 0)

    def display_image(self, image_path):
        # 读取图片
        image = cv2.imread(image_path)
        if image is not None:
            # 清除占位符文本
            self.batch_image_label.clear()
            
            # 转换为RGB格式
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_image.shape
            bytes_per_line = ch * w
            
            # 创建QImage
            qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
            
            # 创建QPixmap并显示
            pixmap = QPixmap.fromImage(qt_image)
            
            # 让图片适应标签大小，而不是改变标签大小
            scaled_pixmap = pixmap.scaled(
                self.batch_image_label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.batch_image_label.setPixmap(scaled_pixmap)

    def toggle_batch_processing(self):
        if self.process_thread and self.process_thread.isRunning():
            # 如果正在处理，则停止
            self.process_thread.stop()
            self.process_btn.setText("开始处理")
            self.progress_bar.setVisible(False)
        else:
            # 开始新的处理
            if not self.image_list:
                QMessageBox.warning(self, "警告", "请先选择包含图片的文件夹！")
                return
                
            if not self.parent.model:
                QMessageBox.warning(self, "警告", "请先选择模型！")
                return
                
            self.start_batch_processing()

    def start_batch_processing(self):
        self.process_btn.setText("停止处理")
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.processed_results.clear()  # 清空之前的结果
        
        # 创建并启动处理线程
        self.process_thread = ProcessThread(
            self,
            self.image_list,
            self.parent.model,
            self.parent.conf_threshold,
            self.parent.iou_threshold
        )
        
        # 连接信号
        self.process_thread.progress_updated.connect(self.update_progress)
        self.process_thread.processing_finished.connect(self.on_processing_finished)
        self.process_thread.error_occurred.connect(self.on_processing_error)
        self.process_thread.result_ready.connect(self.on_result_ready)  # 连接结果信号
        
        # 启动线程
        self.process_thread.start()

    def update_progress(self, value):
        self.progress_bar.setValue(value)

    def on_processing_finished(self):
        self.process_btn.setText("开始处理")
        self.progress_bar.setVisible(False)
        QMessageBox.information(self, "完成", "批量处理已完成！")

    def on_processing_error(self, error_message):
        self.parent.log(error_message, level='error')
        QMessageBox.warning(self, "错误", error_message)
        self.process_btn.setText("开始处理")
        self.progress_bar.setVisible(False)

    def closeEvent(self, event):
        # 确保在关闭窗口时停止处理线程
        if self.process_thread and self.process_thread.isRunning():
            self.process_thread.stop()
            self.process_thread.wait()
        super().closeEvent(event)

    def update_result_table(self, results):
        self.result_table.setRowCount(0)
        for i, (box, conf, cls) in enumerate(results):
            self.result_table.insertRow(i)
            label = self.parent.model.names[int(cls)]
            x1, y1, x2, y2 = map(int, box)
            w_box, h_box = x2-x1, y2-y1
            
            self.result_table.setItem(i, 0, QTableWidgetItem(label))
            self.result_table.setItem(i, 1, QTableWidgetItem(f'{conf:.2f}'))
            self.result_table.setItem(i, 2, QTableWidgetItem(f'({x1},{y1})'))
            self.result_table.setItem(i, 3, QTableWidgetItem(f'{w_box}x{h_box}'))
            self.result_table.setItem(i, 4, QTableWidgetItem(str(i+1)))

    def on_result_ready(self, image_path, results):
        # 存储处理结果
        self.processed_results[image_path] = results
        
        # 如果是当前显示的图片，更新显示
        if image_path == self.image_list[self.current_image_index]:
            self.display_detection_results(image_path, results)

    def display_detection_results(self, image_path, results):
        # 读取原始图片
        image = cv2.imread(image_path)
        if image is not None:
            # 清除占位符文本
            self.batch_image_label.clear()
            
            # 获取高级设置
            show_box = self.parent.right_panel.advanced_checkboxes[0].isChecked()
            show_label = self.parent.right_panel.advanced_checkboxes[1].isChecked()
            show_conf = self.parent.right_panel.advanced_checkboxes[2].isChecked()
            
            # 获取颜色设置
            color_name = self.parent.right_panel.color_combo.currentText()
            if color_name == "自定义" and hasattr(self.parent, 'custom_color'):
                color = self.parent.custom_color
            else:
                color_map = {
                    "红色": (0, 0, 255),
                    "绿色": (0, 255, 0),
                    "蓝色": (255, 0, 0),
                    "黄色": (0, 255, 255)
                }
                color = color_map.get(color_name, (0, 255, 0))
            
            # 获取类别过滤设置 - 修复逻辑
            enabled_class_names = []
            for checkbox in self.parent.right_panel.category_checkboxes:
                if checkbox.isChecked():
                    enabled_class_names.append(checkbox.text())
                    
            # 绘制检测结果
            detection_image = image.copy()
            filtered_results = []
            
            for box, conf, cls in zip(results.boxes.xyxy.cpu().numpy(),
                                    results.boxes.conf.cpu().numpy(),
                                    results.boxes.cls.cpu().numpy()):
                class_id = int(cls)
                label = self.parent.model.names[class_id]
                
                # 如果有启用的类别且当前类别不在启用列表中，跳过
                if enabled_class_names and label not in enabled_class_names:
                    continue
                    
                filtered_results.append((box, conf, cls))
                x1, y1, x2, y2 = map(int, box)
                
                if show_box:
                    cv2.rectangle(detection_image, (x1, y1), (x2, y2), color, 2)
                
                if show_label or show_conf:
                    text = []
                    if show_label:
                        text.append(label)
                    if show_conf:
                        text.append(f'{conf:.2f}')
                    text = ' '.join(text)
                    cv2.putText(detection_image, text, (x1, y1-10),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            
            # 显示处理后的图片
            rgb_image = cv2.cvtColor(detection_image, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_image.shape
            bytes_per_line = ch * w
            qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qt_image)
            
            # 让图片适应标签大小，而不是改变标签大小
            scaled_pixmap = pixmap.scaled(
                self.batch_image_label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.batch_image_label.setPixmap(scaled_pixmap)
            
            # 更新结果表格
            self.update_result_table(filtered_results) 