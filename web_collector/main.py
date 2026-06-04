import os
import uuid
import datetime
from fastapi import FastAPI, File, UploadFile, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
# Khởi tạo thư mục lưu video
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ============================================================
# SETTINGS
# ============================================================
CAMERA_INDEX = 0
CAMERA_FPS = 15
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# ============================================================
# EYE PATCH SETTINGS
# ============================================================
EYE_PATCH_SIZE = (24, 24)  # Width x Height for cropped eye images

app = FastAPI()
# Cấu hình CORS để cho phép frontend gọi API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Trong thực tế nên để domain cụ thể
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Phục vụ thư mục frontend dưới dạng static files
# Khi truy cập http://localhost:8000/ sẽ tự động load file index.html
app.mount("/app", StaticFiles(directory="frontend", html=True), name="frontend")
@app.post("/upload")
async def upload_video(video: UploadFile = File(...), request: Request = None):
    try:
        # Lấy IP người dùng (tuỳ chọn)
        client_ip = request.client.host if request else "unknown"
        
        # Tạo tên file duy nhất dựa trên thời gian và UUID
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        random_id = str(uuid.uuid4())[:8]
        file_extension = video.filename.split(".")[-1] if "." in video.filename else "webm"
        
        filename = f"video_{timestamp}_{random_id}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        # Lưu file xuống ổ cứng
        with open(file_path, "wb") as buffer:
            content = await video.read()
            buffer.write(content)
        return {"status": "success", "message": "Đã lưu video", "filename": filename}
    except Exception as e:
        return {"status": "error", "message": str(e)}
@app.get("/")
def read_root():
    return HTMLResponse('<h1>Hệ thống đang chạy. Truy cập <a href="/app">/app</a> để mở giao diện quay video.</h1>')
