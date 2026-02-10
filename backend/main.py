"""
证件照生成服务 API
"""

import os
import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import Response, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from photo_specs import get_all_specs, get_spec
from processor import process_id_photo

app = FastAPI(
    title="证件照生成服务",
    description="上传照片，自动生成各类证件照",
    version="1.0.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建上传目录
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/api")
async def api_root():
    return {"message": "证件照生成服务 API", "version": "1.0.0"}


@app.get("/api/specs")
async def list_specs():
    """获取所有支持的证件照规格"""
    return get_all_specs()


@app.post("/api/process")
async def process_photo(
    file: UploadFile = File(...),
    spec_id: str = Form(...)
):
    """
    处理上传的照片，生成证件照
    
    - file: 上传的照片文件
    - spec_id: 证件照规格ID (如 cn_id, us_visa 等)
    """
    # 验证规格
    spec = get_spec(spec_id)
    if not spec:
        raise HTTPException(status_code=400, detail=f"不支持的证件照规格: {spec_id}")
    
    # 验证文件类型
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="请上传图片文件")
    
    # 读取文件
    try:
        image_data = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"读取文件失败: {str(e)}")
    
    # 处理图片
    try:
        result = process_id_photo(
            image_data=image_data,
            target_width=spec["width"],
            target_height=spec["height"],
            bg_color=spec["bg_color"]
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")
    
    # 返回处理后的图片
    return Response(
        content=result,
        media_type="image/jpeg",
        headers={
            "Content-Disposition": f'attachment; filename="{spec_id}_{uuid.uuid4().hex[:8]}.jpg"'
        }
    )


@app.post("/api/preview")
async def preview_photo(
    file: UploadFile = File(...),
    spec_id: str = Form(...)
):
    """
    预览证件照 (返回 base64)
    """
    spec = get_spec(spec_id)
    if not spec:
        raise HTTPException(status_code=400, detail=f"不支持的证件照规格: {spec_id}")
    
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="请上传图片文件")
    
    try:
        image_data = await file.read()
        result = process_id_photo(
            image_data=image_data,
            target_width=spec["width"],
            target_height=spec["height"],
            bg_color=spec["bg_color"]
        )
        
        import base64
        b64_result = base64.b64encode(result).decode()
        
        return JSONResponse({
            "success": True,
            "image": f"data:image/jpeg;base64,{b64_result}",
            "spec": spec
        })
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")


# 静态文件服务 (前端)
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
