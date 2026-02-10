"""
证件照处理核心模块
- 人脸检测
- 背景去除
- 智能裁剪
"""

import io
import logging
import numpy as np
from PIL import Image
from rembg import remove
import mediapipe as mp

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 初始化 MediaPipe 人脸检测
mp_face_detection = mp.solutions.face_detection


def detect_face(image: Image.Image) -> dict | None:
    """
    检测人脸位置
    返回: {"x": 中心x, "y": 中心y, "width": 宽, "height": 高, ...} 或 None
    """
    img_array = np.array(image.convert("RGB"))
    ih, iw = img_array.shape[:2]
    
    logger.info(f"开始人脸检测，图片尺寸: {iw}x{ih}")
    
    with mp_face_detection.FaceDetection(
        model_selection=1,  # 1 for full range (2m+), 0 for short range (<2m)
        min_detection_confidence=0.3  # 降低置信度阈值
    ) as face_detection:
        results = face_detection.process(img_array)
        
        if not results.detections:
            logger.warning("未检测到人脸")
            return None
        
        # 取第一个检测到的人脸
        detection = results.detections[0]
        bbox = detection.location_data.relative_bounding_box
        score = detection.score[0] if detection.score else 0
        
        face_info = {
            "x": int((bbox.xmin + bbox.width / 2) * iw),
            "y": int((bbox.ymin + bbox.height / 2) * ih),
            "width": int(bbox.width * iw),
            "height": int(bbox.height * ih),
            "top": int(bbox.ymin * ih),
            "left": int(bbox.xmin * iw),
            "bottom": int((bbox.ymin + bbox.height) * ih),
            "right": int((bbox.xmin + bbox.width) * iw),
            "confidence": score,
        }
        
        logger.info(f"检测到人脸: 位置({face_info['x']}, {face_info['y']}), "
                   f"大小({face_info['width']}x{face_info['height']}), "
                   f"置信度: {score:.2f}")
        
        return face_info


def remove_background(image: Image.Image, bg_color: tuple = (255, 255, 255)) -> Image.Image:
    """
    去除背景并替换为指定颜色
    """
    logger.info("开始去除背景...")
    
    # 使用 rembg 去除背景
    img_no_bg = remove(image)
    
    # 创建纯色背景
    background = Image.new("RGBA", img_no_bg.size, (*bg_color, 255))
    
    # 合成
    background.paste(img_no_bg, mask=img_no_bg.split()[3])
    
    logger.info("背景去除完成")
    return background.convert("RGB")


def crop_id_photo(
    image: Image.Image,
    target_width: int,
    target_height: int,
    face_info: dict
) -> Image.Image:
    """
    智能裁剪证件照
    
    证件照标准（基于人脸高度）：
    - 头部（含头发）占照片高度约 60-70%
    - 头顶到照片顶边：约 3-5mm (约 7-10%)
    - 人脸水平居中
    
    由于 MediaPipe 检测的是脸部区域（不含头发），
    我们需要向上扩展约 30% 来包含头发
    """
    img_w, img_h = image.size
    target_ratio = target_width / target_height
    
    face_height = face_info["height"]
    face_width = face_info["width"]
    face_center_x = face_info["x"]
    face_center_y = face_info["y"]
    face_top = face_info["top"]
    
    logger.info(f"原图尺寸: {img_w}x{img_h}")
    logger.info(f"人脸: 中心({face_center_x}, {face_center_y}), 高度={face_height}")
    
    # 估算完整头部高度（脸 + 头发 + 额头）
    # MediaPipe 人脸框通常只包含眉毛到下巴，头发部分需要额外计算
    # 完整头部高度约为人脸高度的 1.4 倍
    head_height = face_height * 1.4
    
    # 估算头顶位置（向上扩展）
    head_top = face_top - (head_height - face_height) * 0.8  # 80%向上
    head_top = max(0, head_top)
    
    # 证件照中，头部应占总高度的约 65-70%
    # 头顶留白约 8%
    ideal_photo_height = head_height / 0.65
    ideal_photo_width = ideal_photo_height * target_ratio
    
    logger.info(f"估算头部高度: {head_height:.0f}, 理想照片高度: {ideal_photo_height:.0f}")
    
    # 如果理想尺寸超出图片，需要调整
    if ideal_photo_width > img_w:
        ideal_photo_width = img_w
        ideal_photo_height = ideal_photo_width / target_ratio
    
    if ideal_photo_height > img_h:
        ideal_photo_height = img_h
        ideal_photo_width = ideal_photo_height * target_ratio
    
    crop_width = ideal_photo_width
    crop_height = ideal_photo_height
    
    # 水平位置：人脸居中
    crop_left = face_center_x - crop_width / 2
    crop_left = max(0, min(crop_left, img_w - crop_width))
    
    # 垂直位置：头顶留约 8% 空间
    top_margin = crop_height * 0.08
    crop_top = head_top - top_margin
    crop_top = max(0, min(crop_top, img_h - crop_height))
    
    # 确保人脸在裁剪区域内
    crop_bottom = crop_top + crop_height
    face_bottom = face_info["bottom"]
    
    # 如果人脸底部被裁掉，向上移动裁剪框
    if face_bottom > crop_bottom - crop_height * 0.1:  # 留10%底部空间
        crop_top = face_bottom + crop_height * 0.1 - crop_height
        crop_top = max(0, crop_top)
    
    logger.info(f"裁剪区域: ({crop_left:.0f}, {crop_top:.0f}) - "
               f"({crop_left + crop_width:.0f}, {crop_top + crop_height:.0f})")
    
    # 执行裁剪
    crop_box = (
        int(crop_left),
        int(crop_top),
        int(crop_left + crop_width),
        int(crop_top + crop_height)
    )
    
    cropped = image.crop(crop_box)
    
    # 缩放到目标尺寸
    result = cropped.resize((target_width, target_height), Image.Resampling.LANCZOS)
    
    logger.info(f"输出尺寸: {target_width}x{target_height}")
    
    return result


def smart_crop_without_face(
    image: Image.Image,
    target_width: int,
    target_height: int
) -> Image.Image:
    """
    无人脸检测时的智能裁剪（居中裁剪）
    """
    img_w, img_h = image.size
    target_ratio = target_width / target_height
    current_ratio = img_w / img_h
    
    if current_ratio > target_ratio:
        # 图片更宽，裁剪两边
        new_width = int(img_h * target_ratio)
        left = (img_w - new_width) // 2
        crop_box = (left, 0, left + new_width, img_h)
    else:
        # 图片更高，裁剪上方（假设人在中下部）
        new_height = int(img_w / target_ratio)
        top = int((img_h - new_height) * 0.3)  # 偏上裁剪
        crop_box = (0, top, img_w, top + new_height)
    
    cropped = image.crop(crop_box)
    return cropped.resize((target_width, target_height), Image.Resampling.LANCZOS)


def process_id_photo(
    image_data: bytes,
    target_width: int,
    target_height: int,
    bg_color: tuple = (255, 255, 255)
) -> bytes:
    """
    完整的证件照处理流程
    
    1. 检测人脸
    2. 去除背景
    3. 智能裁剪
    4. 返回结果
    """
    # 加载图片
    image = Image.open(io.BytesIO(image_data))
    
    logger.info(f"加载图片: {image.size}, 模式: {image.mode}")
    
    # 处理 EXIF 旋转
    try:
        from PIL import ImageOps
        image = ImageOps.exif_transpose(image)
        logger.info(f"EXIF 旋转后: {image.size}")
    except Exception as e:
        logger.warning(f"EXIF 处理失败: {e}")
    
    # 转换为 RGB
    if image.mode != "RGB":
        image = image.convert("RGB")
    
    # 1. 检测人脸（在原图上检测）
    face_info = detect_face(image)
    
    # 2. 去除背景
    image_no_bg = remove_background(image, bg_color)
    
    # 3. 智能裁剪
    if face_info:
        result = crop_id_photo(image_no_bg, target_width, target_height, face_info)
    else:
        logger.warning("未检测到人脸，使用智能居中裁剪")
        result = smart_crop_without_face(image_no_bg, target_width, target_height)
    
    # 输出为 JPEG
    output = io.BytesIO()
    result.save(output, format="JPEG", quality=95)
    output.seek(0)
    
    return output.getvalue()
