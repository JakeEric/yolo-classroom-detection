# 🎓 基于 YOLOv8 的学生课堂行为检测与分类系统

> Student Classroom Behavior Detection & Classification System Based on YOLOv8

## 📋 项目简介

本系统基于 **YOLOv8** 目标检测算法，结合 **大语言模型（DeepSeek/Qwen）**，实现对学生课堂行为的自动检测、分类与智能分析。

系统支持 **图片、视频、摄像头** 三种输入方式，可识别 **6 类** 典型课堂行为，并通过大语言模型生成课堂状态分析报告。

### 🎯 支持的行为类别

| 类别 | 说明 |
|------|------|
| 低头写字 | Head down writing |
| 低头看书 | Head down reading |
| 抬头听课 | Head up listening |
| 转头 | Turning head |
| 举手 | Raising hand |
| 站立 | Standing |

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    前端展示层 (Vue3)                       │
│           Element Plus + ECharts + Vue Router            │
├─────────────────────────────────────────────────────────┤
│                  后端业务层 (Spring Boot)                  │
│              Spring Boot + MyBatis + MySQL               │
├─────────────────────────────────────────────────────────┤
│                 算法服务层 (Flask + YOLOv8)                │
│          Python 3.9+ / Flask / PyTorch / Ultralytics     │
├─────────────────────────────────────────────────────────┤
│                     数据存储层                             │
│              MySQL + 本地文件存储 (图片/视频)               │
└─────────────────────────────────────────────────────────┘
```

## 📁 项目结构

```
yolo-classroom-detection/
├── classbehaviordetection_flask/     # 🔬 YOLOv8 检测服务 (Flask)
│   ├── app.py                       # Flask 主应用
│   ├── detect.py                    # YOLOv8 检测逻辑
│   ├── ai_analysis.py               # DeepSeek/Qwen 智能分析
│   ├── requirements.txt             # Python 依赖
│   └── weights/                     # 模型权重文件 (.pt)
│
├── classbehaviordetection_web_springboot/  # 🖥️ 后端服务 (Spring Boot)
│   ├── src/main/java/               # Java 源码
│   ├── src/main/resources/          # 配置文件
│   └── pom.xml                      # Maven 依赖
│
├── classbehaviordetection_web_vue/   # 🎨 前端界面 (Vue3)
│   ├── src/                         # Vue 源码
│   ├── public/                      # 静态资源
│   └── package.json                 # NPM 依赖
│
├── database/
│   └── yoloai.sql                   # MySQL 数据库脚本
│
├── deploy/
│   ├── docker-compose.yml           # Docker 一键部署
│   └── nginx.conf                   # Nginx 配置
│
├── docs/
│   ├── YOLO_AI系统安装部署教程.pdf     # 安装部署教程
│   └── 基于YOLOv8的学生课堂行为检测与分类系统.docx  # 设计文档
│
├── .gitignore
├── LICENSE
└── README.md
```

## 🚀 快速开始

### 环境要求

| 组件 | 版本要求 |
|------|----------|
| Python | 3.9+ |
| Node.js | 16+ |
| Java | 17+ |
| MySQL | 8.0+ |
| CUDA (可选) | 11.8+ / 12.x |

### 方式一：手动安装

#### 1️⃣ 数据库初始化

```bash
# 创建数据库
mysql -u root -p -e "CREATE DATABASE yoloai CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;"

# 导入数据
mysql -u root -p yoloai < database/yoloai.sql
```

#### 2️⃣ Flask 检测服务

```bash
cd classbehaviordetection_flask

# 创建虚拟环境
conda create --name yolo_detect python=3.12.4
conda activate yolo_detect

# 安装 PyTorch (根据 CUDA 版本选择)
# GPU 版本
pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124
# CPU 版本
# pip3 install torch torchvision torchaudio

# 安装依赖
pip install ultralytics flask flask-socketio

# 启动服务
python app.py
```

#### 3️⃣ Spring Boot 后端

```bash
cd classbehaviordetection_web_springboot

# 修改数据库配置
# 编辑 src/main/resources/application.yml

# 启动服务
mvn spring-boot:run
```

#### 4️⃣ Vue 前端

```bash
cd classbehaviordetection_web_vue

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 方式二：Docker 一键部署

```bash
# 构建并启动所有服务
cd deploy
docker-compose up -d --build

# 访问地址
# 前端: http://localhost:8080
# 后端 API: http://localhost:8081
# 检测服务: http://localhost:5000
```

## 🔧 配置说明

### Flask 检测服务配置

```python
# app.py 中的关键配置
MODEL_PATH = "weights/best.pt"       # 模型权重路径
CONF_THRESHOLD = 0.5                 # 置信度阈值
DEEPSEEK_API_KEY = "your-api-key"    # DeepSeek API Key
```

### Spring Boot 数据库配置

```yaml
# application.yml
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/yoloai?useSSL=false&serverTimezone=Asia/Shanghai
    username: root
    password: your_password
```

### DeepSeek/Qwen 智能分析配置

```python
# ai_analysis.py
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_API_KEY = "your-api-key"
```

## 📊 功能模块

### 🖼️ 图片检测
- 上传课堂图片
- 自动检测并标注行为类别
- 显示置信度和检测时间
- AI 生成课堂分析建议

### 🎬 视频检测
- 上传课堂视频
- 逐帧检测并生成标注视频
- 支持 FFmpeg 视频处理
- 检测结果统计汇总

### 📹 实时摄像头检测
- 支持本地/网络摄像头
- 实时画面检测展示
- 检测记录自动保存
- 支持多摄像头切换

### 🤖 AI 智能分析
- 课堂行为分布统计
- 学生参与度分析
- 自动生成课堂报告
- 教学改进建议

### 👤 用户管理
- 登录/注册
- 角色权限控制（管理员/普通用户）
- 检测记录个人中心

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue3 + Element Plus + ECharts + Axios |
| 后端 | Spring Boot + MyBatis + MySQL |
| 算法 | YOLOv8 + PyTorch + Flask + Flask-SocketIO |
| AI | DeepSeek / Qwen 大语言模型 |
| 视频 | FFmpeg |
| 部署 | Docker + Nginx |

## 📈 模型训练

如需训练自定义模型：

```bash
# 数据集格式 (YOLO 标注)
dataset/
├── images/
│   ├── train/
│   └── val/
├── labels/
│   ├── train/
│   └── val/
└── data.yaml

# 训练命令
yolo detect train data=data.yaml model=yolov8n.pt epochs=100 imgsz=640
```

## 📝 数据库表结构

| 表名 | 说明 |
|------|------|
| `user` | 用户信息表 |
| `imgrecords` | 图片检测记录表 |
| `videorecords` | 视频检测记录表 |
| `camerarecords` | 摄像头检测记录表 |

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 📞 联系

如有问题，请提交 [Issue](../../issues)
