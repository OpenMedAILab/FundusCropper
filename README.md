## 本工具用于自动批量处理眼底图像，去除黑色背景，提取圆形眼底区域，并统一调整为指定尺寸的正方形图像，且具有图形界面（GUI）
### 1.准备图片
#### 将需要处理的眼底图片放在一个文件夹中，例如：

```
    D:\eye_images\
    ├── patient1_eye1.jpg
    ├── patient1_eye2.jpg
    ├── patient2_eye1.jpg
    └── patient2_eye2.jpg
```
### 2.运行

#### python UI.py -i /path/to/eye_images或者在pycharm下直接运行

### 3.依赖库
##### 使用pip安装
```
    pip install opencv-python
    pip install numpy
    pip install pillow
    pip install tkinter  
```