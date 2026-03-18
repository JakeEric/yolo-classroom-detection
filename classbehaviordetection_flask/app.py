"""
YOLOv8 学生课堂行为检测 - Flask 检测服务
"""
from flask import Flask, request, jsonify, send_file
from flask_socketio import SocketIO, emit
from flask_cors import CORS
from ultralytics import YOLO
import os
import time
import uuid
import json

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# ===== 配置 =====
MODEL_PATH = os.environ.get("MODEL_PATH", "weights/best.pt")
CONF_THRESHOLD = float(os.environ.get("CONF_THRESHOLD", "0.5"))
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# 行为类别映射
CLASS_NAMES = {
    0: "低头写字",
    1: "低头看书",
    2: "抬头听课",
    3: "转头",
    4: "举手",
    5: "站立"
}

# 加载模型
print(f"📦 加载模型: {MODEL_PATH}")
try:
    model = YOLO(MODEL_PATH)
    print("✅ 模型加载成功")
except Exception as e:
    print(f"⚠️ 模型加载失败: {e}")
    print("   请将训练好的模型权重放置到 weights/best.pt")
    model = None


@app.route("/api/health", methods=["GET"])
def health_check():
    """健康检查"""
    return jsonify({
        "status": "ok",
        "model_loaded": model is not None,
        "classes": CLASS_NAMES
    })


@app.route("/api/detect/image", methods=["POST"])
def detect_image():
    """图片检测"""
    if model is None:
        return jsonify({"error": "模型未加载"}), 500

    if "image" not in request.files:
        return jsonify({"error": "请上传图片"}), 400

    file = request.files["image"]
    conf = float(request.form.get("confidence", CONF_THRESHOLD))

    # 保存上传文件
    filename = f"{uuid.uuid4().hex}_{file.filename}"
    input_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(input_path)

    # 执行检测
    start_time = time.time()
    results = model(input_path, conf=conf)
    detect_time = round(time.time() - start_time, 3)

    # 解析结果
    detections = []
    for r in results:
        boxes = r.boxes
        for box in boxes:
            cls = int(box.cls[0])
            conf_val = float(box.conf[0])
            xyxy = box.xyxy[0].tolist()
            detections.append({
                "class": CLASS_NAMES.get(cls, f"class_{cls}"),
                "confidence": round(conf_val, 3),
                "bbox": [round(x, 1) for x in xyxy]
            })

    # 保存标注图片
    output_filename = f"result_{filename}"
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)
    results[0].save(output_path)

    return jsonify({
        "success": True,
        "detections": detections,
        "total_count": len(detections),
        "detect_time": detect_time,
        "output_image": f"/api/output/{output_filename}"
    })


@app.route("/api/detect/video", methods=["POST"])
def detect_video():
    """视频检测"""
    if model is None:
        return jsonify({"error": "模型未加载"}), 500

    if "video" not in request.files:
        return jsonify({"error": "请上传视频"}), 400

    file = request.files["video"]
    conf = float(request.form.get("confidence", CONF_THRESHOLD))

    filename = f"{uuid.uuid4().hex}_{file.filename}"
    input_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(input_path)

    # 执行视频检测
    start_time = time.time()
    results = model(input_path, conf=conf, save=True, project=OUTPUT_FOLDER)
    detect_time = round(time.time() - start_time, 3)

    # 统计检测结果
    all_detections = {}
    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            name = CLASS_NAMES.get(cls, f"class_{cls}")
            all_detections[name] = all_detections.get(name, 0) + 1

    return jsonify({
        "success": True,
        "detection_summary": all_detections,
        "total_frames": len(results),
        "detect_time": detect_time
    })


@app.route("/api/output/<filename>")
def get_output(filename):
    """获取输出文件"""
    return send_file(os.path.join(OUTPUT_FOLDER, filename))


@app.route("/api/analyze", methods=["POST"])
def ai_analyze():
    """AI 智能分析"""
    data = request.json
    detections = data.get("detections", [])

    if not detections:
        return jsonify({"error": "无检测数据"}), 400

    # 统计行为分布
    behavior_stats = {}
    for d in detections:
        cls = d["class"]
        behavior_stats[cls] = behavior_stats.get(cls, 0) + 1

    total = len(detections)
    prompt = f"""请分析以下课堂行为检测结果并给出教学建议：

检测总人数: {total}
行为分布:
{json.dumps(behavior_stats, ensure_ascii=False, indent=2)}

请从以下几个方面分析：
1. 课堂整体参与度评估
2. 学生行为分布分析
3. 教学效果评价
4. 改进建议"""

    # 调用 DeepSeek API (示例)
    if DEEPSEEK_API_KEY:
        try:
            import requests as req
            response = req.post(
                "https://api.deepseek.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "deepseek-chat",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.7
                },
                timeout=30
            )
            result = response.json()
            analysis = result["choices"][0]["message"]["content"]
        except Exception as e:
            analysis = f"AI 分析服务调用失败: {str(e)}"
    else:
        # 无 API Key 时返回本地分析
        analysis = generate_local_analysis(behavior_stats, total)

    return jsonify({
        "success": True,
        "analysis": analysis,
        "behavior_stats": behavior_stats
    })


def generate_local_analysis(stats, total):
    """本地生成简单分析"""
    lines = ["📊 课堂行为分析报告\n"]

    for behavior, count in sorted(stats.items(), key=lambda x: -x[1]):
        pct = round(count / total * 100, 1)
        lines.append(f"• {behavior}: {count} 人 ({pct}%)")

    # 参与度评估
    active_behaviors = stats.get("抬头听课", 0) + stats.get("举手", 0) + stats.get("站立", 0)
    participation = round(active_behaviors / total * 100, 1) if total > 0 else 0

    lines.append(f"\n📈 课堂参与度: {participation}%")
    if participation >= 70:
        lines.append("✅ 课堂参与度良好，大部分学生处于积极学习状态。")
    elif participation >= 40:
        lines.append("⚠️ 课堂参与度一般，建议增加互动环节。")
    else:
        lines.append("🔴 课堂参与度较低，建议调整教学方式。")

    return "\n".join(lines)


@socketio.on("connect")
def handle_connect():
    print("🔌 客户端已连接")
    emit("connected", {"status": "ok"})


@socketio.on("camera_frame")
def handle_camera_frame(data):
    """处理摄像头实时帧"""
    # 实时检测逻辑
    emit("detection_result", {"status": "processing"})


if __name__ == "__main__":
    print("🚀 YOLOv8 检测服务启动中...")
    print(f"   模型路径: {MODEL_PATH}")
    print(f"   置信度阈值: {CONF_THRESHOLD}")
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
