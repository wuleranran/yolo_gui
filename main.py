import sys
import qdarkstyle
from qdarkstyle.light.palette import LightPalette
from PyQt5.QtCore import Qt, QTimer, QDateTime, QSize
from PyQt5.QtGui import QPalette, QColor, QPixmap, QImage
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QPushButton, QTextEdit,
                             QGroupBox, QCheckBox, QRadioButton, QComboBox, QLabel,
                             QVBoxLayout, QHBoxLayout, QGridLayout, QStyleFactory,
                             QTabWidget, QSizePolicy, QProgressBar, QTableWidget,
                             QLineEdit, QSpinBox, QDateTimeEdit, QSlider,
                           QScrollBar, QMenu, QMenuBar, QAction, QFileDialog,
                           QSplitter, QFrame, QListWidget, QTreeWidget, QTreeWidgetItem,
                           QDockWidget, QToolBar, QStatusBar, QMessageBox,
                           QTableWidgetItem, QColorDialog)
import os
from src.components.log_dock import LogDock
from src.components.prop_dock import PropDock
from src.components.menu_bar import MenuBar
from src.components.tool_bar import ToolBar
from src.components.status_bar import StatusBar
from src.components.center_panel import CenterPanel
from src.components.left_panel import LeftPanel
from src.components.right_panel import RightPanel
from ultralytics import YOLO
import cv2
import numpy as np
import logging
from datetime import datetime
import json

# 在 macOS 上禁用 IMK 警告
if sys.platform == 'darwin':
    os.environ['OBJC_DISABLE_INITIALIZE_FORK_SAFETY'] = 'YES'

class YOLO_GUI(QMainWindow):
    def __init__(self):
        super(YOLO_GUI, self).__init__()
        self.model = None  # 不默认加载模型
        self.current_model_path = None
        self.current_image = None  # 保存当前图片
        self.current_results = None  # 保存当前检测结果
        self.conf_threshold = 0.5  # 默认置信度阈值
        self.iou_threshold = 0.45  # 默认IOU阈值
        self.is_video_processing = False  # 添加视频处理状态标志
        self.video_writer = None  # 添加视频写入器
        self.is_dark_theme = False  # 添加主题状态标志
        self.init_logger()
        self.initUI()

    def init_logger(self):
        log_file = os.path.join(os.path.dirname(__file__), 'yolo_gui.log')
        logging.basicConfig(
            level=logging.INFO,
            format='[%(asctime)s] %(levelname)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('YOLO_GUI')

    def log(self, message, level='info'):
        # 写入日志文件
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        formatted_message = f"[{timestamp}] {message}"
        if level == 'info':
            self.logger.info(formatted_message)
        elif level == 'warning':
            self.logger.warning(formatted_message)
        elif level == 'error':
            self.logger.error(formatted_message)
        # 显示到LogDock
        if hasattr(self, 'log_dock'):
            self.log_dock.append_log(formatted_message)

    def initUI(self):
        # 设置窗口标题和大小
        self.setWindowTitle('YOLO 目标检测系统')
        self.resize(1000, 750)
        self.setMinimumSize(1000, 750)

        # 创建中心部件
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        # 创建主布局
        self.main_layout = QHBoxLayout(self.central_widget)
        
        # 创建左侧面板
        self.left_panel = LeftPanel(self)
        self.main_layout.addWidget(self.left_panel, 7)
        
        # 创建中心区域
        self.center_panel = CenterPanel(self)
        self.main_layout.addWidget(self.center_panel, 22)
        
        # 创建右侧面板
        self.right_panel = RightPanel(self)
        self.main_layout.addWidget(self.right_panel, 8)
        
        # 创建菜单栏
        self.menu_bar = MenuBar(self)
        self.setMenuBar(self.menu_bar)
        
        # 创建工具栏
        self.tool_bar = ToolBar(self)
        self.addToolBar(self.tool_bar)
        
        # 创建状态栏
        self.status_bar = StatusBar(self)
        self.setStatusBar(self.status_bar)
        
        # 创建停靠窗口
        self.createDockWindows()

        # 连接信号
        self.left_panel.open_image_signal.connect(self.open_image)
        self.left_panel.model_selected_signal.connect(self.change_model)
        self.left_panel.btn_open_video.clicked.connect(self.open_video)
        self.left_panel.conf_threshold_changed.connect(self.on_conf_threshold_changed)
        self.left_panel.iou_threshold_changed.connect(self.on_iou_threshold_changed)
        
        # 连接高级设置和类别过滤信号
        self.right_panel.advanced_settings_changed.connect(self.on_advanced_settings_changed)
        self.right_panel.category_filter_changed.connect(self.on_category_filter_changed)
        
        # 连接颜色选择器信号
        self.right_panel.color_combo.currentTextChanged.connect(self.on_color_changed)

        # 连接工具栏信号
        self.tool_bar.actions['打开'].triggered.connect(self.open_image)
        self.tool_bar.actions['保存'].triggered.connect(self.save_results)
        self.tool_bar.actions['开始检测'].triggered.connect(self.start_video_detection)
        self.tool_bar.actions['停止检测'].triggered.connect(self.stop_video_detection)
        self.tool_bar.actions['主题切换'].triggered.connect(self.toggle_theme)
        self.tool_bar.actions['还原窗口'].triggered.connect(self.restoreDockWindows)

    def createDockWindows(self):
        # 创建日志窗口
        self.log_dock = LogDock(self)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.log_dock)
        
        # 创建属性窗口
        self.prop_dock = PropDock(self)
        self.addDockWidget(Qt.RightDockWidgetArea, self.prop_dock)
        
        # 保存初始状态
        self.saved_state = self.saveState()

    def restoreDockWindows(self):
        """还原所有停靠窗口到初始位置"""
        self.restoreState(self.saved_state)

    def showAboutDialog(self):
        """显示关于对话框"""
        QMessageBox.about(self, "关于",
            "YOLO 目标检测系统\n\n"
            "版本: 1.0.0\n"
            "基于 YOLOv5/YOLOv8 的目标检测系统\n\n"
            "© 2025 All Rights Reserved")

    def change_model(self, model_name):
        """更改当前使用的模型"""
        try:
            # 如果模型名称是完整路径，直接使用
            if os.path.isabs(model_name):
                model_path = model_name
            else:
                # 否则在models目录下查找
                model_dir = os.path.join(os.path.dirname(__file__), 'src', 'models')
                model_path = os.path.join(model_dir, model_name)
            
            if os.path.exists(model_path):
                self.model = YOLO(model_path)
                self.current_model_path = model_path
                # 更新类别复选框
                if hasattr(self.model, 'names'):
                    self.right_panel.update_categories(self.model.names.values())
                self.log(f"已加载模型: {model_name}")
            else:
                QMessageBox.warning(self, "警告", f"模型文件不存在: {model_path}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载模型失败: {str(e)}")
            self.log(f"加载模型失败: {str(e)}", level='error')

    def on_advanced_settings_changed(self):
        """处理高级设置变化"""
        if hasattr(self, 'current_image') and self.current_image is not None:
            self.process_current_image()

    def on_category_filter_changed(self):
        """处理类别过滤变化"""
        if hasattr(self, 'current_image') and self.current_image is not None:
            self.process_current_image()

    def on_color_changed(self, color_name):
        """处理颜色选择变化"""
        if color_name == "自定义":
            # 打开颜色选择对话框
            color = QColorDialog.getColor()
            if color.isValid():
                # 将QColor转换为BGR格式（OpenCV使用BGR）
                self.custom_color = (color.blue(), color.green(), color.red())
                # 更新当前颜色
                self.current_color = self.custom_color
            else:
                # 如果用户取消选择，恢复到上一个颜色
                self.right_panel.color_combo.setCurrentText("绿色")
        else:
            # 使用预定义的颜色
            color_map = {
                "红色": (0, 0, 255),
                "绿色": (0, 255, 0),
                "蓝色": (255, 0, 0),
                "黄色": (0, 255, 255)
            }
            self.current_color = color_map.get(color_name, (0, 255, 0))
        
        # 如果当前有图片，重新处理
        if hasattr(self, 'current_image') and self.current_image is not None:
            self.process_current_image()

    def on_conf_threshold_changed(self, value):
        """处理置信度阈值变化"""
        self.conf_threshold = value
        self.log(f"置信度阈值已更新: {value:.2f}")
        # 如果当前有图片，重新进行检测
        if hasattr(self, 'current_image') and self.current_image is not None:
            self.process_current_image()

    def on_iou_threshold_changed(self, value):
        """处理IOU阈值变化"""
        self.iou_threshold = value
        self.log(f"IOU阈值已更新: {value:.2f}")
        # 如果当前有图片，重新进行检测
        if hasattr(self, 'current_image') and self.current_image is not None:
            self.process_current_image()

    def process_current_image(self):
        """处理当前图片"""
        if self.current_image is None or self.model is None:
            return

        # 使用当前阈值进行检测
        start_time = datetime.now()
        results = self.model(self.current_image, conf=self.conf_threshold, iou=self.iou_threshold)[0]
        elapsed = (datetime.now() - start_time).total_seconds() * 1000
        self.current_results = results
        
        # 更新检测信息
        detection_info = {
            "检测时间": f"{elapsed:.1f} ms",
            "检测数量": len(results.boxes),
            "置信度阈值": f"{self.conf_threshold:.2f}",
            "IOU阈值": f"{self.iou_threshold:.2f}"
        }
        self.prop_dock.update_detection_info(detection_info)
        
        # 创建用于显示的图片副本
        detection_img = self.current_image.copy()
        
        # 获取高级设置
        show_box = self.right_panel.advanced_checkboxes[0].isChecked()
        show_label = self.right_panel.advanced_checkboxes[1].isChecked()
        show_conf = self.right_panel.advanced_checkboxes[2].isChecked()
        
        # 获取颜色设置
        color_name = self.right_panel.color_combo.currentText()
        if color_name == "自定义" and hasattr(self, 'custom_color'):
            color = self.custom_color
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
        for checkbox in self.right_panel.category_checkboxes:
            if checkbox.isChecked():
                enabled_class_names.append(checkbox.text())
        
        # 绘制检测框
        filtered_results = []
        for box, conf, cls in zip(results.boxes.xyxy.cpu().numpy(),
                                results.boxes.conf.cpu().numpy(),
                                results.boxes.cls.cpu().numpy()):
            class_id = int(cls)
            label = self.model.names[class_id]
            
            # 如果有启用的类别且当前类别不在启用列表中，跳过
            if enabled_class_names and label not in enabled_class_names:
                continue
                
            filtered_results.append((box, conf, cls))
            x1, y1, x2, y2 = map(int, box)
            
            if show_box:
                cv2.rectangle(detection_img, (x1, y1), (x2, y2), color, 2)
            
            if show_label or show_conf:
                text = []
                if show_label:
                    text.append(label)
                if show_conf:
                    text.append(f'{conf:.2f}')
                text = ' '.join(text)
                cv2.putText(detection_img, text, (x1, y1-10), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        # 保存带检测框的图片
        self.detection_image = detection_img
        
        # 清除占位符文本
        self.center_panel.image_label.clear()
        
        # 更新显示
        rgb_img = cv2.cvtColor(detection_img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_img.shape
        bytes_per_line = ch * w
        qt_img = QImage(rgb_img.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_img)
        self.center_panel.image_label.setPixmap(pixmap.scaled(
            self.center_panel.image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
        
        # 更新表格
        table = self.center_panel.result_table
        table.setRowCount(len(filtered_results))
        for i, (box, conf, cls) in enumerate(filtered_results):
            label = self.model.names[int(cls)]
            x1, y1, x2, y2 = map(int, box)
            w_box, h_box = x2-x1, y2-y1
            table.setItem(i, 0, QTableWidgetItem(label))
            table.setItem(i, 1, QTableWidgetItem(f'{conf:.2f}'))
            table.setItem(i, 2, QTableWidgetItem(f'({x1},{y1})'))
            table.setItem(i, 3, QTableWidgetItem(f'{w_box}x{h_box}'))
            table.setItem(i, 4, QTableWidgetItem(str(i+1)))
        
        # 更新统计信息
        self.right_panel.update_stats(
            total_detections=len(filtered_results),
            processing_time=elapsed
        )

    def clear_current_state(self):
        """清理当前状态"""
        # 清理图片相关状态
        self.current_image = None
        self.current_results = None
        
        # 清理视频相关状态
        if hasattr(self, 'cap') and self.cap is not None:
            self.cap.release()
        if hasattr(self, 'timer') and self.timer is not None:
            self.timer.stop()
        if hasattr(self, 'processed_frames'):
            self.processed_frames = []
        self.is_video_processing = False
        
        # 重置工具栏按钮状态
        if hasattr(self, 'tool_bar'):
            self.tool_bar.actions['开始检测'].setEnabled(True)
            self.tool_bar.actions['停止检测'].setEnabled(False)
        
        # 清理UI显示
        self.center_panel.image_label.clear()
        self.center_panel.result_table.setRowCount(0)
        self.right_panel.update_stats(0, 0)
        
        # 清理属性面板
        if hasattr(self, 'prop_dock'):
            self.prop_dock.update_file_info({})
            self.prop_dock.update_media_info({})
            self.prop_dock.update_detection_info({})

    def open_image(self):
        # 清理当前状态
        self.clear_current_state()
        
        from PyQt5.QtWidgets import QFileDialog
        file_path, _ = QFileDialog.getOpenFileName(self, '选择图片', '', 'Images (*.png *.jpg *.jpeg *.bmp)')
        if file_path and self.model:
            # 设置输入类型为图片
            self.right_panel.set_input_type(False)
            
            # 读取图片
            self.current_image = cv2.imread(file_path)
            self.center_panel.tab_widget.setCurrentIndex(0)  # 0 是单张处理标签页的索引
            
            # 更新文件信息
            file_info = {
                "文件名": os.path.basename(file_path),
                "文件类型": os.path.splitext(file_path)[1][1:].upper(),
                "文件大小": f"{os.path.getsize(file_path) / 1024:.1f} KB",
                "创建时间": datetime.fromtimestamp(os.path.getctime(file_path)).strftime('%Y-%m-%d %H:%M:%S')
            }
            self.prop_dock.update_file_info(file_info)
            
            # 更新媒体信息
            height, width = self.current_image.shape[:2]
            media_info = {
                "分辨率": f"{width}x{height}",
                "帧率": "N/A",
                "时长": "N/A",
                "总帧数": "N/A"
            }
            self.prop_dock.update_media_info(media_info)
            
            # 处理图片
            self.process_current_image()
            
            # 记录日志
            self.log(f"打开图片: {os.path.basename(file_path)}")
        elif file_path:
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.warning(self, '未选择模型', '请先在左侧选择一个模型！')

    def save_results(self):
        """保存检测结果"""
        # 检查是否有图片检测结果或视频处理结果
        has_image_results = hasattr(self, 'current_results') and self.current_results is not None
        has_video_frames = hasattr(self, 'processed_frames') and self.processed_frames

        if not (has_image_results or has_video_frames):
            QMessageBox.warning(self, '警告', '没有可保存的检测结果！')
            return

        # 选择保存目录
        save_dir = QFileDialog.getExistingDirectory(self, '选择保存目录')
        if not save_dir:
            return

        try:
            # 生成时间戳
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # 根据输入类型决定保存内容
            if self.right_panel.is_video:  # 视频模式
                if not has_video_frames:
                    QMessageBox.warning(self, '警告', '没有可保存的视频检测结果！')
                    return
                    
                # 保存处理后的视频
                save_path = os.path.join(save_dir, f'detection_{timestamp}.mp4')
                # 获取第一帧的尺寸
                height, width = self.processed_frames[0].shape[:2]
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                video_writer = cv2.VideoWriter(save_path, fourcc, self.video_fps, (width, height))
                
                # 写入所有处理后的帧
                for frame in self.processed_frames:
                    video_writer.write(frame)
                
                video_writer.release()
                self.log(f"视频已保存到: {save_path}")
                QMessageBox.information(self, '成功', '视频已成功保存！')
            
            else:  # 图片模式
                if not has_image_results:
                    QMessageBox.warning(self, '警告', '没有可保存的图片检测结果！')
                    return
                    
                # 1. 保存带检测框的图片
                img_path = os.path.join(save_dir, f'detection_{timestamp}.jpg')
                cv2.imwrite(img_path, self.detection_image)
                
                # 2. 保存检测结果到JSON文件
                results_data = []
                for box, conf, cls in zip(self.current_results.boxes.xyxy.cpu().numpy(),
                                        self.current_results.boxes.conf.cpu().numpy(),
                                        self.current_results.boxes.cls.cpu().numpy()):
                    x1, y1, x2, y2 = map(int, box)
                    label = self.model.names[int(cls)]
                    results_data.append({
                        'label': label,
                        'confidence': float(conf),
                        'box': [x1, y1, x2, y2],
                        'size': [x2-x1, y2-y1]
                    })
                
                json_path = os.path.join(save_dir, f'detection_{timestamp}.json')
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(results_data, f, ensure_ascii=False, indent=2)
                
                self.log(f"检测结果已保存到: {save_dir}")
                QMessageBox.information(self, '成功', '检测结果已成功保存！')
            
        except Exception as e:
            self.log(f"保存失败: {str(e)}", level='error')
            QMessageBox.critical(self, '错误', f'保存失败: {str(e)}')

    def open_video(self):
        """打开视频文件"""
        # 清理当前状态
        self.clear_current_state()
        
        from PyQt5.QtWidgets import QFileDialog
        file_path, _ = QFileDialog.getOpenFileName(self, '选择视频', '', 'Videos (*.mp4 *.avi *.mov)')
        if file_path:
            # 设置输入类型为视频
            self.right_panel.set_input_type(True)
            
            # 打开视频文件
            self.cap = cv2.VideoCapture(file_path)
            if not self.cap.isOpened():
                QMessageBox.critical(self, '错误', '无法打开视频文件！')
                return
            self.center_panel.tab_widget.setCurrentIndex(0)
            
            # 获取视频信息
            self.video_fps = self.cap.get(cv2.CAP_PROP_FPS)
            self.video_frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            duration = self.video_frame_count / self.video_fps
            
            # 更新文件信息
            file_info = {
                "文件名": os.path.basename(file_path),
                "文件类型": os.path.splitext(file_path)[1][1:].upper(),
                "文件大小": f"{os.path.getsize(file_path) / 1024 / 1024:.1f} MB",
                "创建时间": datetime.fromtimestamp(os.path.getctime(file_path)).strftime('%Y-%m-%d %H:%M:%S')
            }
            self.prop_dock.update_file_info(file_info)
            
            # 更新媒体信息
            media_info = {
                "分辨率": f"{width}x{height}",
                "帧率": f"{self.video_fps:.1f} FPS",
                "时长": f"{duration:.1f} 秒",
                "总帧数": str(self.video_frame_count)
            }
            self.prop_dock.update_media_info(media_info)
            
            # 读取并显示第一帧
            ret, frame = self.cap.read()
            if ret:
                # 清除占位符文本
                self.center_panel.image_label.clear()
                
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_frame.shape
                bytes_per_line = ch * w
                qt_frame = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
                pixmap = QPixmap.fromImage(qt_frame)
                self.center_panel.image_label.setPixmap(pixmap.scaled(
                    self.center_panel.image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
            
            # 创建定时器用于更新视频帧
            self.timer = QTimer()
            self.timer.timeout.connect(self.update_video_frame)
            self.timer.start(int(1000/self.video_fps))  # 按视频帧率更新
            
            # 记录开始时间
            self.video_start_time = datetime.now()
            self.frame_count = 0
            
            # 记录日志
            self.log(f"打开视频: {os.path.basename(file_path)}")
            self.log(f"视频帧率: {self.video_fps:.1f} FPS")
            self.log(f"总帧数: {self.video_frame_count}")

    def start_video_detection(self):
        """开始视频检测"""
        if not hasattr(self, 'cap') or not self.cap.isOpened():
            QMessageBox.warning(self, '警告', '请先打开视频文件！')
            return

        if not self.model:
            QMessageBox.warning(self, '警告', '请先选择模型！')
            return

        # 初始化处理后的帧列表
        self.processed_frames = []
        
        self.is_video_processing = True
        self.tool_bar.actions['开始检测'].setEnabled(False)
        self.tool_bar.actions['停止检测'].setEnabled(True)
        self.log("开始视频检测")

    def stop_video_detection(self):
        """停止视频检测"""
        self.is_video_processing = False
        self.tool_bar.actions['开始检测'].setEnabled(True)
        self.tool_bar.actions['停止检测'].setEnabled(False)
        self.log("停止视频检测")

    def update_video_frame(self):
        """更新视频帧"""
        if not hasattr(self, 'cap') or not self.cap.isOpened():
            return
            
        ret, frame = self.cap.read()
        if not ret:
            self.timer.stop()
            self.cap.release()
            self.log("视频处理完成")
            self.is_video_processing = False
            self.tool_bar.actions['开始检测'].setEnabled(True)
            self.tool_bar.actions['停止检测'].setEnabled(False)
            return
            
        # 更新帧计数
        self.frame_count += 1
        
        # 如果正在处理视频，进行检测
        if self.is_video_processing:
            # 获取高级设置
            show_box = self.right_panel.advanced_checkboxes[0].isChecked()
            show_label = self.right_panel.advanced_checkboxes[1].isChecked()
            show_conf = self.right_panel.advanced_checkboxes[2].isChecked()
            
            # 获取颜色设置
            color_name = self.right_panel.color_combo.currentText()
            if color_name == "自定义" and hasattr(self, 'custom_color'):
                color = self.custom_color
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
            for checkbox in self.right_panel.category_checkboxes:
                if checkbox.isChecked():
                    enabled_class_names.append(checkbox.text())
            
            # 检测当前帧
            start_time = datetime.now()
            results = self.model(frame, conf=self.conf_threshold, iou=self.iou_threshold)[0]
            
            # 绘制检测框
            detection_frame = frame.copy()
            filtered_results = []
            
            for box, conf, cls in zip(results.boxes.xyxy.cpu().numpy(),
                                    results.boxes.conf.cpu().numpy(),
                                    results.boxes.cls.cpu().numpy()):
                class_id = int(cls)
                label = self.model.names[class_id]
                
                # 如果有启用的类别且当前类别不在启用列表中，跳过
                if enabled_class_names and label not in enabled_class_names:
                    continue
                    
                filtered_results.append((box, conf, cls))
                x1, y1, x2, y2 = map(int, box)
                
                if show_box:
                    cv2.rectangle(detection_frame, (x1, y1), (x2, y2), color, 2)
                
                if show_label or show_conf:
                    text = []
                    if show_label:
                        text.append(label)
                    if show_conf:
                        text.append(f'{conf:.2f}')
                    text = ' '.join(text)
                    cv2.putText(detection_frame, text, (x1, y1-10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            # 保存当前处理后的帧
            if hasattr(self, 'processed_frames'):
                self.processed_frames.append(detection_frame.copy())  # 使用copy()确保帧数据被正确保存
            
            # 更新显示
            rgb_frame = cv2.cvtColor(detection_frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_frame.shape
            bytes_per_line = ch * w
            qt_frame = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qt_frame)
            self.center_panel.image_label.setPixmap(pixmap.scaled(
                self.center_panel.image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
            
            # 更新表格
            table = self.center_panel.result_table
            table.setRowCount(len(filtered_results))
            for i, (box, conf, cls) in enumerate(filtered_results):
                label = self.model.names[int(cls)]
                x1, y1, x2, y2 = map(int, box)
                w_box, h_box = x2-x1, y2-y1
                table.setItem(i, 0, QTableWidgetItem(label))
                table.setItem(i, 1, QTableWidgetItem(f'{conf:.2f}'))
                table.setItem(i, 2, QTableWidgetItem(f'({x1},{y1})'))
                table.setItem(i, 3, QTableWidgetItem(f'{w_box}x{h_box}'))
                table.setItem(i, 4, QTableWidgetItem(str(i+1)))
            
            # 计算处理时间和FPS
            elapsed = (datetime.now() - start_time).total_seconds() * 1000
            current_fps = 1000 / elapsed if elapsed > 0 else 0
            
            # 更新统计信息
            self.right_panel.update_stats(
                total_detections=len(filtered_results),
                processing_time=elapsed,
                current_frame=self.frame_count,
                fps=current_fps
            )
            
            # 更新进度
            progress = (self.frame_count / self.video_frame_count) * 100
            self.status_bar.showMessage(f"处理进度: {progress:.1f}%")

    
    def toggle_theme(self):
        print(self.is_dark_theme)
        """切换主题"""
        if self.is_dark_theme:
            # 从暗色切换到亮色
            print("切换到亮色")
            self.setStyleSheet(qdarkstyle.load_stylesheet(qt_api='pyqt5', palette=LightPalette()))
            self.tool_bar.actions['主题切换'].setText('切换暗色')
        else:
            # 从亮色切换到暗色
            print("切换到暗色")
            self.setStyleSheet(qdarkstyle.load_stylesheet(qt_api='pyqt5'))
            self.tool_bar.actions['主题切换'].setText('切换亮色')
        
        # 切换状态
        self.is_dark_theme = not self.is_dark_theme

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = YOLO_GUI()

    # 设置样式表
    app.setStyleSheet(qdarkstyle.load_stylesheet(qt_api='pyqt5', palette=LightPalette()))

    window.show()
    sys.exit(app.exec_())