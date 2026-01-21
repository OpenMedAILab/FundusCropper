import os
import glob
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import threading
import sys


class EyeFundusCropperGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("眼底图像圆形区域裁剪工具")
        self.root.geometry("900x700")

        # 设置变量
        self.input_folders = []
        self.output_folder = ""
        self.processing = False
        self.target_size = 1024  # 输出尺寸
        self.processed_files = set()

        # 创建界面
        self.setup_ui()

    def setup_ui(self):
        # 标题
        title_label = tk.Label(
            self.root,
            text="眼底图像圆形区域裁剪工具",
            font=("Arial", 18, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        title_label.pack(pady=20)

        # 主框架
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 左侧控制面板
        control_frame = tk.LabelFrame(main_frame, text="控制面板",
                                      font=("Arial", 12, "bold"),
                                      bg='white', padx=10, pady=10)
        control_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # 右侧预览面板
        preview_frame = tk.LabelFrame(main_frame, text="预览",
                                      font=("Arial", 12, "bold"),
                                      bg='white', padx=10, pady=10)
        preview_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # 设置控制面板
        self.setup_control_panel(control_frame)

        # 设置预览面板
        self.setup_preview_panel(preview_frame)

    def setup_control_panel(self, parent):
        # 文件夹选择部分
        folder_frame = tk.Frame(parent, bg='white')
        folder_frame.pack(fill=tk.X, pady=(0, 10))

        # 输入文件夹
        tk.Label(folder_frame, text="输入文件夹:", bg='white',
                 font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(0, 5))

        self.input_listbox = tk.Listbox(folder_frame, height=3, bg='#f9f9f9')
        self.input_listbox.pack(fill=tk.X, pady=(0, 5))

        input_buttons_frame = tk.Frame(folder_frame, bg='white')
        input_buttons_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Button(input_buttons_frame, text="添加文件夹", command=self.add_input_folder,
                  bg='#3498db', fg='white', relief=tk.RAISED).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        tk.Button(input_buttons_frame, text="移除选中", command=self.remove_input_folder,
                  bg='#e74c3c', fg='white', relief=tk.RAISED).pack(side=tk.RIGHT, fill=tk.X, expand=True)

        # 输出文件夹
        tk.Label(folder_frame, text="输出文件夹:", bg='white',
                 font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(0, 5))

        output_frame = tk.Frame(folder_frame, bg='white')
        output_frame.pack(fill=tk.X, pady=(0, 10))

        self.output_var = tk.StringVar()
        output_entry = tk.Entry(output_frame, textvariable=self.output_var,
                                bg='#f9f9f9', state='readonly', width=30)
        output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        tk.Button(output_frame, text="选择", command=self.select_output_folder,
                  bg='#2ecc71', fg='white', relief=tk.RAISED).pack(side=tk.RIGHT)

        # 参数设置
        param_frame = tk.Frame(parent, bg='white')
        param_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(param_frame, text="输出尺寸设置:", bg='white',
                 font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(0, 5))

        size_frame = tk.Frame(param_frame, bg='white')
        size_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(size_frame, text="输出大小:", bg='white').pack(side=tk.LEFT)
        self.size_var = tk.StringVar(value="1024")
        size_options = ["256", "512", "1024", "2048"]
        size_menu = ttk.Combobox(size_frame, textvariable=self.size_var,
                                 values=size_options, state="readonly", width=10)
        size_menu.pack(side=tk.LEFT, padx=(5, 0))

        # 去重选项
        dedupe_frame = tk.Frame(param_frame, bg='white')
        dedupe_frame.pack(fill=tk.X, pady=(5, 0))

        self.dedupe_var = tk.BooleanVar(value=True)
        tk.Checkbutton(dedupe_frame, text="自动去重（避免重复处理）",
                       variable=self.dedupe_var, bg='white').pack(anchor=tk.W)

        # 处理按钮
        process_frame = tk.Frame(parent, bg='white')
        process_frame.pack(fill=tk.X, pady=(10, 0))

        self.process_btn = tk.Button(process_frame, text="开始批量裁剪", command=self.start_batch_process,
                                     bg='#2ecc71', fg='white', font=("Arial", 12, "bold"),
                                     relief=tk.RAISED, height=2)
        self.process_btn.pack(fill=tk.X)

        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(parent, variable=self.progress_var,
                                            maximum=100, length=200)
        self.progress_bar.pack(fill=tk.X, pady=(10, 5))

        # 状态标签
        self.status_label = tk.Label(parent, text="就绪", bg='white', fg='#7f8c8d',
                                     font=("Arial", 10))
        self.status_label.pack()

    def setup_preview_panel(self, parent):
        # 预览图像显示区域
        self.preview_canvas = tk.Canvas(parent, bg='white', width=400, height=400)
        self.preview_canvas.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 预览信息
        info_frame = tk.Frame(parent, bg='white')
        info_frame.pack(fill=tk.X, pady=(0, 10))

        self.preview_info = tk.Label(info_frame, text="", bg='white',
                                     font=("Arial", 10))
        self.preview_info.pack()

        # 预览控制按钮
        preview_btn_frame = tk.Frame(parent, bg='white')
        preview_btn_frame.pack(fill=tk.X)

        tk.Button(preview_btn_frame, text="预览裁剪效果", command=self.preview_crop,
                  bg='#9b59b6', fg='white', relief=tk.RAISED).pack(fill=tk.X)

    def add_input_folder(self):
        folder = filedialog.askdirectory(title="选择包含眼底图像的文件夹")
        if folder and folder not in self.input_folders:
            self.input_folders.append(folder)
            self.update_input_listbox()

    def remove_input_folder(self):
        selection = self.input_listbox.curselection()
        if selection:
            index = selection[0]
            self.input_folders.pop(index)
            self.update_input_listbox()

    def update_input_listbox(self):
        self.input_listbox.delete(0, tk.END)
        for folder in self.input_folders:
            folder_name = os.path.basename(folder)
            self.input_listbox.insert(tk.END, f"{folder_name} ({folder})")

    def select_output_folder(self):
        """选择输出文件夹"""
        folder = filedialog.askdirectory(title="选择输出文件夹")
        if folder:
            self.output_folder = folder
            self.output_var.set(folder)

    def get_image_files(self, folder, extensions=None):
        if extensions is None:
            extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}

        image_files = []
        seen_files = set()  # 用于跟踪已看到的文件

        # 转换为Path对象
        folder_path = Path(folder)

        # 递归搜索所有文件
        for file_path in folder_path.rglob('*'):
            if file_path.is_file():
                # 获取文件扩展名
                ext = file_path.suffix.lower()
                if ext in extensions:
                    # 获取文件的规范化路径
                    normalized_path = str(file_path.resolve()).lower()

                    # 检查是否已经处理过
                    if self.dedupe_var.get() and normalized_path in seen_files:
                        continue

                    seen_files.add(normalized_path)
                    image_files.append(str(file_path))

        return image_files

    def detect_circular_roi(self, image, threshold_value=20):
        # 转换为灰度图
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # 创建二值掩码：非黑色区域为前景
        _, binary = cv2.threshold(gray, threshold_value, 255, cv2.THRESH_BINARY)

        # 形态学操作去除噪点
        kernel = np.ones((5, 5), np.uint8)
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)

        # 查找轮廓
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if not contours:
            return None, None

        # 找到最大轮廓（眼底区域）
        largest_contour = max(contours, key=cv2.contourArea)

        # 计算最小外接圆
        (center_x, center_y), radius = cv2.minEnclosingCircle(largest_contour)
        center_x, center_y, radius = int(center_x), int(center_y), int(radius)

        # 创建圆形掩码
        mask = np.zeros_like(gray)
        cv2.circle(mask, (center_x, center_y), radius, 255, -1)

        return (center_x, center_y, radius), mask

    def crop_circular_region(self, image, center, radius, target_size=1024):
        center_x, center_y = center

        # 计算正方形边界
        x1 = max(0, center_x - radius)
        y1 = max(0, center_y - radius)
        x2 = min(image.shape[1], center_x + radius)
        y2 = min(image.shape[0], center_y + radius)

        # 确保是正方形
        size = min(x2 - x1, y2 - y1)
        if size <= 0:
            return None

        # 重新计算边界
        x1 = max(0, center_x - size // 2)
        y1 = max(0, center_y - size // 2)
        x2 = x1 + size
        y2 = y1 + size

        # 调整边界确保不超出图像范围
        if x2 > image.shape[1]:
            diff = x2 - image.shape[1]
            x1 -= diff
            x2 -= diff
        if y2 > image.shape[0]:
            diff = y2 - image.shape[0]
            y1 -= diff
            y2 -= diff

        # 裁剪正方形区域
        square_crop = image[y1:y2, x1:x2]

        # 创建圆形掩码
        mask = np.zeros((size, size), dtype=np.uint8)
        cv2.circle(mask, (size // 2, size // 2), size // 2, 255, -1)

        # 应用掩码去除圆形外的区域
        if len(square_crop.shape) == 3:
            mask_3channel = cv2.merge([mask, mask, mask])
            circular_crop = cv2.bitwise_and(square_crop, mask_3channel)
        else:
            circular_crop = cv2.bitwise_and(square_crop, square_crop, mask=mask)

        # 调整到目标尺寸
        resized = cv2.resize(circular_crop, (target_size, target_size),
                             interpolation=cv2.INTER_LANCZOS4)

        return resized

    def process_single_image(self, image_path, output_path, target_size=1024):
        try:
            # 检查文件是否已处理
            normalized_path = str(Path(image_path).resolve()).lower()
            if self.dedupe_var.get() and normalized_path in self.processed_files:
                return False, f"跳过已处理文件: {image_path}"

            # 标记为已处理
            self.processed_files.add(normalized_path)

            # 读取图像
            image = cv2.imread(str(image_path))
            if image is None:
                return False, f"无法读取图像: {image_path}"

            # 检测圆形区域
            circle_info, mask = self.detect_circular_roi(image)
            if circle_info is None:
                return False, f"未检测到圆形眼底区域: {image_path}"

            center_x, center_y, radius = circle_info

            # 裁剪并调整大小
            result = self.crop_circular_region(image, (center_x, center_y), radius, target_size)
            if result is None:
                return False, f"裁剪失败: {image_path}"

            # 保存结果
            cv2.imwrite(str(output_path), result)

            return True, f"成功裁剪: 圆心({center_x},{center_y}), 半径{radius}, 尺寸{target_size}x{target_size}"

        except Exception as e:
            return False, f"处理失败: {str(e)}"

    def preview_crop(self):
        if not self.input_folders:
            messagebox.showwarning("警告", "请先添加输入文件夹")
            return

        # 查找第一个图片文件
        image_path = None
        for folder in self.input_folders:
            files = self.get_image_files(folder)
            if files:
                image_path = files[0]
                break

        if not image_path:
            messagebox.showwarning("警告", "未找到图片文件")
            return

        try:
            # 读取图像
            image = cv2.imread(image_path)
            if image is None:
                messagebox.showerror("错误", f"无法读取图片: {image_path}")
                return

            # 检测圆形区域
            circle_info, mask = self.detect_circular_roi(image)
            if circle_info is None:
                messagebox.showwarning("警告", f"未检测到圆形眼底区域: {image_path}")
                return

            center_x, center_y, radius = circle_info

            # 获取目标尺寸
            try:
                target_size = int(self.size_var.get())
            except:
                target_size = 1024

            # 裁剪并调整大小
            result = self.crop_circular_region(image, (center_x, center_y), radius, target_size)
            if result is None:
                messagebox.showerror("错误", "裁剪失败")
                return

            # 显示结果
            self.display_preview(result, image_path, circle_info, target_size)

        except Exception as e:
            messagebox.showerror("错误", f"预览时出错: {str(e)}")

    def display_preview(self, result, image_path, circle_info, target_size):
        # 将OpenCV图像转换为PIL图像
        result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(result_rgb)

        # 调整大小以适应预览区域
        canvas_width = self.preview_canvas.winfo_width()
        canvas_height = self.preview_canvas.winfo_height()

        if canvas_width > 1 and canvas_height > 1:
            # 计算缩放比例
            img_width, img_height = pil_image.size
            scale = min(canvas_width / img_width, canvas_height / img_height) * 0.9

            new_width = int(img_width * scale)
            new_height = int(img_height * scale)

            if new_width > 0 and new_height > 0:
                pil_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # 显示图像
        photo = ImageTk.PhotoImage(pil_image)
        self.preview_canvas.delete("all")
        self.preview_canvas.create_image(
            canvas_width // 2, canvas_height // 2,
            image=photo, anchor=tk.CENTER
        )
        self.preview_canvas.image = photo  # 保持引用

        # 更新信息
        center_x, center_y, radius = circle_info
        info_text = (f"文件: {os.path.basename(image_path)}\n"
                     f"检测到圆形区域: 圆心({center_x},{center_y}), 半径{radius}\n"
                     f"输出尺寸: {target_size}x{target_size}")
        self.preview_info.config(text=info_text)

    def batch_process(self):
        if not self.input_folders:
            self.update_status("请先添加输入文件夹")
            return

        if not self.output_folder:
            self.update_status("请选择输出文件夹")
            return

        # 重置已处理文件集合
        self.processed_files.clear()

        # 收集所有图片文件（使用改进的方法避免重复）
        image_files = []
        for folder in self.input_folders:
            folder_files = self.get_image_files(folder)
            image_files.extend(folder_files)

        # 去重（确保即使在不同文件夹中有相同文件也不会重复处理）
        if self.dedupe_var.get():
            # 使用文件路径的规范化版本去重
            unique_files = []
            seen_paths = set()

            for file_path in image_files:
                normalized_path = str(Path(file_path).resolve()).lower()
                if normalized_path not in seen_paths:
                    seen_paths.add(normalized_path)
                    unique_files.append(file_path)

            image_files = unique_files

        if not image_files:
            self.update_status("未找到图片文件")
            return

        # 获取目标尺寸
        try:
            target_size = int(self.size_var.get())
        except:
            target_size = 1024

        total_files = len(image_files)
        self.update_status(f"找到 {total_files} 个图片文件（已去重），开始处理...")

        # 创建输出文件夹
        output_base = Path(self.output_folder)
        output_base.mkdir(exist_ok=True)

        processed = 0
        failed = 0
        skipped = 0

        for i, input_path in enumerate(image_files):
            if not self.processing:
                break

            img_path = Path(input_path)

            # 生成输出文件名
            rel_path = None
            for input_folder in self.input_folders:
                try:
                    rel_path = img_path.relative_to(input_folder)
                    break
                except ValueError:
                    continue

            if rel_path:
                # 保持相对路径结构
                output_subdir = output_base / rel_path.parent
                output_subdir.mkdir(parents=True, exist_ok=True)
                output_filename = f"cropped_{rel_path.name}"
                output_path = output_subdir / output_filename
            else:
                # 使用简单文件名
                base_name = img_path.stem
                extension = img_path.suffix.lower()
                output_filename = f"cropped_{base_name}{extension}"
                output_path = output_base / output_filename

            # 避免文件名冲突
            counter = 1
            original_output_path = output_path
            while output_path.exists():
                output_path = original_output_path.parent / f"{original_output_path.stem}_{counter}{original_output_path.suffix}"
                counter += 1

            # 处理图片
            success, message = self.process_single_image(input_path, output_path, target_size)

            if success:
                processed += 1
            elif "跳过已处理文件" in message:
                skipped += 1
            else:
                failed += 1

            # 更新进度
            progress = (i + 1) / total_files * 100
            self.progress_var.set(progress)
            self.update_status(f"处理进度: {i + 1}/{total_files} ({progress:.1f}%) - {message}")
            self.root.update_idletasks()

        # 处理完成
        self.processing = False
        self.process_btn.config(state=tk.NORMAL, text="开始批量裁剪")

        summary = f"处理完成！\n成功: {processed} 个文件\n失败: {failed} 个文件\n跳过: {skipped} 个文件\n输出尺寸: {target_size}x{target_size}"
        messagebox.showinfo("完成", summary)
        self.update_status("处理完成")

    def start_batch_process(self):
        """开始批量处理"""
        if not self.processing:
            self.processing = True
            self.process_btn.config(state=tk.DISABLED, text="处理中...")

            # 在新线程中处理
            thread = threading.Thread(target=self.batch_process)
            thread.daemon = True
            thread.start()
        else:
            self.processing = False
            self.process_btn.config(state=tk.NORMAL, text="开始批量裁剪")

    def update_status(self, message):
        """更新状态信息"""
        self.status_label.config(text=message)
        self.root.update_idletasks()


def main():
    """主函数"""
    # 创建主窗口
    root = tk.Tk()

    # 创建应用程序
    app = EyeFundusCropperGUI(root)

    # 运行主循环
    root.mainloop()

def crop_eye_fundus_image(input_path, output_path, target_size=1024):
    try:
        # 读取图像
        image = cv2.imread(input_path)
        if image is None:
            return False, f"无法读取图像: {input_path}"

        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # 创建二值掩码：非黑色区域为前景
        _, binary = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)

        # 形态学操作去除噪点
        kernel = np.ones((5, 5), np.uint8)
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)

        # 查找轮廓
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if not contours:
            return False, f"未检测到眼底区域: {input_path}"

        # 找到最大轮廓（眼底区域）
        largest_contour = max(contours, key=cv2.contourArea)

        # 计算最小外接圆
        (center_x, center_y), radius = cv2.minEnclosingCircle(largest_contour)
        center_x, center_y, radius = int(center_x), int(center_y), int(radius)

        # 计算正方形边界
        size = radius * 2
        x1 = max(0, int(center_x - radius))
        y1 = max(0, int(center_y - radius))
        x2 = min(image.shape[1], int(center_x + radius))
        y2 = min(image.shape[0], int(center_y + radius))

        # 调整边界确保正方形
        actual_size = min(x2 - x1, y2 - y1)
        if actual_size <= 0:
            return False, f"裁剪区域无效: {input_path}"

        # 重新计算中心
        x1 = max(0, int(center_x - actual_size // 2))
        y1 = max(0, int(center_y - actual_size // 2))
        x2 = x1 + actual_size
        y2 = y1 + actual_size

        # 裁剪正方形区域
        square_crop = image[y1:y2, x1:x2]

        # 创建圆形掩码
        mask = np.zeros((actual_size, actual_size), dtype=np.uint8)
        cv2.circle(mask, (actual_size // 2, actual_size // 2), actual_size // 2, 255, -1)

        # 应用掩码去除圆形外的区域
        if len(square_crop.shape) == 3:
            mask_3channel = cv2.merge([mask, mask, mask])
            circular_crop = cv2.bitwise_and(square_crop, mask_3channel)
        else:
            circular_crop = cv2.bitwise_and(square_crop, square_crop, mask=mask)

        # 调整到目标尺寸
        resized = cv2.resize(circular_crop, (target_size, target_size),
                             interpolation=cv2.INTER_LANCZOS4)

        # 保存结果
        cv2.imwrite(output_path, resized)

        return True, f"成功裁剪: 尺寸{target_size}x{target_size}"

    except Exception as e:
        return False, f"处理失败: {str(e)}"


def batch_crop_eye_images_simple(input_folders, output_folder, target_size=1024, deduplicate=True):

    # 创建输出文件夹
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)

    # 收集所有图片文件
    all_images = []
    seen_paths = set()

    for folder in input_folders:
        for ext in ['.jpg', '.jpeg', '.png', '.bmp']:
            pattern = os.path.join(folder, '**', f'*{ext}')
            files = glob.glob(pattern, recursive=True)

            for file_path in files:
                if deduplicate:
                    # 获取规范化路径
                    normalized_path = os.path.abspath(file_path).lower()
                    if normalized_path in seen_paths:
                        continue
                    seen_paths.add(normalized_path)

                all_images.append(file_path)

    all_images = sorted(all_images)

    if not all_images:
        print("未找到图片文件!")
        return

    print(f"找到 {len(all_images)} 个图片文件（已去重）")
    print("开始处理...")

    processed = 0
    failed = 0

    for i, img_path in enumerate(all_images, 1):
        img_path_obj = Path(img_path)

        # 生成输出文件名
        base_name = img_path_obj.stem
        extension = img_path_obj.suffix.lower()
        output_filename = f"cropped_{base_name}{extension}"
        output_file = output_path / output_filename

        # 避免文件名冲突
        counter = 1
        while output_file.exists():
            output_file = output_path / f"{base_name}_{counter}{extension}"
            counter += 1

        # 处理图片
        print(f"\r处理进度: {i}/{len(all_images)} ({i / len(all_images) * 100:.1f}%)", end="")

        success, message = crop_eye_fundus_image(img_path, str(output_file), target_size)

        if success:
            processed += 1
        else:
            failed += 1
            print(f"\n失败: {img_path_obj.name} - {message}")

    print(f"\n\n处理完成!")
    print(f"总计: {len(all_images)} 个文件")
    print(f"成功: {processed} 个")
    print(f"失败: {failed} 个")
    print(f"输出尺寸: {target_size}x{target_size}")


if __name__ == "__main__":
    try:
        import cv2
        import numpy as np
    except ImportError as e:
        print(f"错误: 缺少必要的库 - {e}")
        print("请安装: pip install opencv-python numpy pillow")
        sys.exit(1)

    # 运行图形界面
    main()