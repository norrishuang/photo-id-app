# 证件照规格配置
# 尺寸单位: 像素 (基于 300 DPI)

PHOTO_SPECS = {
    # 中国
    "cn_id": {
        "name": "中国身份证",
        "width": 358,
        "height": 441,
        "bg_color": (255, 255, 255),
        "description": "26×32mm, 白色背景"
    },
    "cn_passport": {
        "name": "中国护照",
        "width": 390,
        "height": 567,
        "bg_color": (255, 255, 255),
        "description": "33×48mm, 白色背景"
    },
    
    # 美国
    "us_visa": {
        "name": "美国签证",
        "width": 600,
        "height": 600,
        "bg_color": (255, 255, 255),
        "description": "51×51mm, 白色背景"
    },
    "us_passport": {
        "name": "美国护照",
        "width": 600,
        "height": 600,
        "bg_color": (255, 255, 255),
        "description": "2×2英寸, 白色背景"
    },
    
    # 欧洲申根
    "schengen": {
        "name": "申根签证",
        "width": 413,
        "height": 531,
        "bg_color": (255, 255, 255),
        "description": "35×45mm, 白色/浅灰背景"
    },
    
    # 英国
    "uk_visa": {
        "name": "英国签证",
        "width": 413,
        "height": 531,
        "bg_color": (255, 255, 255),
        "description": "35×45mm, 白色/浅灰背景"
    },
    
    # 日本
    "jp_visa": {
        "name": "日本签证",
        "width": 531,
        "height": 531,
        "bg_color": (255, 255, 255),
        "description": "45×45mm, 白色背景"
    },
    
    # 韩国
    "kr_visa": {
        "name": "韩国签证",
        "width": 413,
        "height": 531,
        "bg_color": (255, 255, 255),
        "description": "35×45mm, 白色背景"
    },
    
    # 澳大利亚
    "au_visa": {
        "name": "澳大利亚签证",
        "width": 413,
        "height": 531,
        "bg_color": (255, 255, 255),
        "description": "35×45mm, 白色背景"
    },
    
    # 加拿大
    "ca_visa": {
        "name": "加拿大签证",
        "width": 420,
        "height": 540,
        "bg_color": (255, 255, 255),
        "description": "35×45mm, 白色背景"
    },
    
    # 新加坡
    "sg_visa": {
        "name": "新加坡签证",
        "width": 400,
        "height": 514,
        "bg_color": (255, 255, 255),
        "description": "35×45mm, 白色背景"
    },
    
    # 泰国
    "th_visa": {
        "name": "泰国签证",
        "width": 472,
        "height": 591,
        "bg_color": (255, 255, 255),
        "description": "4×6cm, 白色背景"
    },
}

def get_all_specs():
    """返回所有规格列表"""
    return [
        {"id": k, **v} for k, v in PHOTO_SPECS.items()
    ]

def get_spec(spec_id: str):
    """获取指定规格"""
    return PHOTO_SPECS.get(spec_id)
