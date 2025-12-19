import os
import json
import uuid
import base64
from datetime import datetime, timezone
# 必须安装: pip install st-click-detector
from st_click_detector import click_detector

import streamlit as st
import uuid as _uuid

# --- Rerun 兼容性处理 ---
try:
    from streamlit.runtime.scriptrunner.script_runner import RerunException
except Exception:
    RerunException = None

def safe_rerun():
    """兼容不同 Streamlit 版本的重运行函数"""
    try:
        st.rerun()
    except Exception:
        if RerunException is not None:
            raise RerunException()
        st.session_state.setdefault("_rerun_token", "")
        st.session_state["_rerun_token"] = _uuid.uuid4().hex
        st.stop()

# --- 路径配置 ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMAGES_DIR = os.path.join(DATA_DIR, "images")
PANELS_FILE = os.path.join(DATA_DIR, "panels.json")

# --- 文件与数据操作 ---
def ensure_dirs():
    os.makedirs(IMAGES_DIR, exist_ok=True)

def load_panels():
    if not os.path.exists(PANELS_FILE):
        return []
    with open(PANELS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_panels(panels):
    with open(PANELS_FILE, "w", encoding="utf-8") as f:
        json.dump(panels, f, ensure_ascii=False, indent=2)

def save_uploaded_image(uploaded_file, filename=None):
    if uploaded_file is None:
        return None
    if filename is None:
        ext = os.path.splitext(uploaded_file.name)[1]
        filename = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(IMAGES_DIR, filename)
    with open(path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return filename

def image_data_uri(filename):
    path = os.path.join(IMAGES_DIR, filename)
    if not os.path.exists(path):
        # 返回一个透明像素作为占位，防止报错
        return "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
    with open(path, "rb") as f:
        data = f.read()
    b64 = base64.b64encode(data).decode("ascii")
    ext = os.path.splitext(filename)[1].lower().lstrip('.')
    return f"data:image/{ext};base64,{b64}"

# --- 时间与逻辑计算 ---
def now_iso():
    return datetime.now(timezone.utc).isoformat()

def age_days(iso_ts):
    try:
        dt = datetime.fromisoformat(iso_ts)
    except Exception:
        return 0
    delta = datetime.now(timezone.utc) - dt
    # 至少为0天
    return max(0, delta.days)

def compute_metrics(days):
    """
    根据天数计算视觉参数：
    1. Grid Span (指数增长 1.5^days)
    2. Font Size (随天数变大)
    3. Color (随天数变红)
    """
    # 1. Span: 每天放大为之前的 1.5 倍 (指数级)
    # Math: 1.5^0=1, 1.5^1=1.5, 1.5^2=2.25, 1.5^3=3.375...
    # 限制最大 span 为 8，防止撑破屏幕
    raw_span = 1.5 ** days
    span = min(max(1, int(raw_span)), 8)
    
    # 2. Font Size: 基础 14px，每天增加 2px，上限 36px
    font_size = min(14 + (days * 2), 36)
    
    # 3. Color Shift: 白色 -> 红色
    # 每天减少 50 的 Green/Blue 通道值，迅速变红
    color_val = max(0, 255 - (days * 50))
    # 格式: rgb(255, 200, 200) -> rgb(255, 0, 0)
    text_color = f"rgb(255, {color_val}, {color_val})"
    
    return span, font_size, text_color

# --- CRUD 操作 ---
def create_panel(panels, image_file, creator, keywords):
    filename = save_uploaded_image(image_file)
    panel = {
        "id": uuid.uuid4().hex,
        "image": filename,
        "creator": creator,
        "keywords": keywords,
        "created_at": now_iso(),
    }
    panels.append(panel)
    save_panels(panels)
    return panel

def update_panel(panels, panel_id, new_image_file, creator, keywords, update_date):
    for p in panels:
        if p["id"] == panel_id:
            if new_image_file is not None:
                filename = save_uploaded_image(new_image_file)
                p["image"] = filename
            p["creator"] = creator
            p["keywords"] = keywords
            if update_date:
                p["created_at"] = now_iso()
            save_panels(panels)
            return p
    return None

def delete_panel(panels, panel_id):
    for i, p in enumerate(panels):
        if p["id"] == panel_id:
            try:
                path = os.path.join(IMAGES_DIR, p.get("image", ""))
                if os.path.exists(path):
                    os.remove(path)
            except Exception:
                pass
            panels.pop(i)
            save_panels(panels)
            return True
    return False

# --- 核心渲染函数 ---
def render_photo_wall(panels):
    items = []
    for p in panels:
        days = age_days(p.get("created_at", now_iso()))
        
        # 获取视觉参数
        span, font_size, text_color = compute_metrics(days)
        
        img_uri = image_data_uri(p.get("image")) if p.get("image") else ""
        created = p.get("created_at", "")
        creator = p.get("creator", "")
        keywords = p.get("keywords", "")
        
        # 动态样式注入
        style_attr = f"grid-column: span {span}; grid-row: span {span};"
        text_style = f"font-size: {font_size}px; color: {text_color};"
        
        # 使用 <a> 标签包裹，onclick 阻止跳转，由 click_detector 捕获 ID
        html = f"""
        <a class="panel" id="{p['id']}" href="#" onclick="event.preventDefault();" style="{style_attr}">
          <div class="meta top" style="{text_style}">{creator} · {days}d ago</div>
          <img src="{img_uri}" /> 
          <div class="meta bottom" style="{text_style}">{keywords}</div>
        </a>
        """
        items.append(html)

    # CSS 样式
    css = """
    <style>
    .wall { 
        display: grid; 
        grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); 
        grid-auto-rows: 140px; 
        grid-gap: 8px; 
        padding-bottom: 50px;
    }
    a.panel { 
        display: block;
        position: relative; 
        overflow: hidden; 
        border-radius: 8px; 
        background: #f0f0f0; 
        text-decoration: none; 
        transition: transform 0.2s, box-shadow 0.2s;
    }
    a.panel:hover { 
        transform: scale(1.03); 
        box-shadow: 0 8px 20px rgba(0,0,0,0.25); 
        z-index: 10; 
        border: 3px solid #ff4b4b; 
    }
    .panel img { 
        width: 100%; 
        height: 100%; 
        object-fit: cover; 
        display: block; 
        pointer-events: none; 
    }
    .meta { 
        position: absolute; 
        left: 0; right: 0; 
        padding: 8px 10px; 
        font-weight: bold;
        text-shadow: 0 1px 3px rgba(0,0,0,0.9); /* 强阴影，保证红字清晰 */
        pointer-events: none; 
        font-family: sans-serif;
        line-height: 1.2;
    }
    .meta.top { 
        top: 0; 
        background: linear-gradient(180deg, rgba(0,0,0,0.8), rgba(0,0,0,0)); 
    }
    .meta.bottom { 
        bottom: 0; 
        background: linear-gradient(0deg, rgba(0,0,0,0.8), rgba(0,0,0,0)); 
    }
    </style>
    """
    
    content = f'<div class="wall">{"".join(items)}</div>'
    clicked_id = click_detector(css + content, key="photo_wall_component")
    
    return clicked_id

# --- 主函数 ---
def main():
    st.set_page_config(page_title="Panels", layout="wide")
    ensure_dirs()

    panels = load_panels()

    if "selected_panel" not in st.session_state:
        st.session_state["selected_panel"] = None

    # 处理 URL 参数，方便分享链接
    params = st.query_params
    if "select" in params:
        try:
            val = params["select"]
            url_id = val[0] if isinstance(val, list) else val
            if any(p["id"] == url_id for p in panels):
                st.session_state["selected_panel"] = url_id
        except Exception:
            pass

    selected_id = st.session_state.get("selected_panel")

    # --- 侧边栏 ---
    st.sidebar.title("操作面板")
    
    if selected_id:
        editing = next((x for x in panels if x["id"] == selected_id), None)
        if editing is None:
            st.sidebar.error("Panel 不存在")
            st.session_state["selected_panel"] = None
            safe_rerun()
        else:
            st.sidebar.success(f"编辑中: {editing.get('keywords')}")
            with st.sidebar.form("edit_panel_form"):
                # 显示当前图片
                st.image(image_data_uri(editing.get("image")), use_container_width=True)
                
                new_uploaded = st.file_uploader("替换图片", type=["png", "jpg", "jpeg"])
                new_creator = st.text_input("创建人", value=editing.get("creator", ""))
                new_keywords = st.text_input("关键词", value=editing.get("keywords", ""))
                # 勾选更新时间意味着“重置”了面板大小和颜色
                update_date = st.checkbox("更新时间（重置大小与颜色）")
                
                if st.form_submit_button("保存修改"):
                    update_panel(panels, editing["id"], new_uploaded, new_creator, new_keywords, update_date)
                    st.sidebar.success("已保存")
                    safe_rerun()
            
            st.sidebar.divider()
            col1, col2 = st.sidebar.columns(2)
            if col1.button("删除 Panel", type="primary"):
                delete_panel(panels, selected_id)
                st.session_state["selected_panel"] = None
                st.query_params.clear()
                safe_rerun()
            if col2.button("取消"):
                st.session_state["selected_panel"] = None
                st.query_params.clear()
                safe_rerun()
    else:
        with st.sidebar.form("create_panel_form"):
            st.write("新建 Panel")
            uploaded = st.file_uploader("上传图片", type=["png", "jpg", "jpeg"])
            creator = st.text_input("创建人")
            keywords = st.text_input("关键词")
            if st.form_submit_button("创建"):
                if not uploaded:
                    st.error("请上传图片")
                else:
                    create_panel(panels, uploaded, creator, keywords)
                    st.success("创建成功")
                    safe_rerun()

    # --- 主界面 ---
    st.title("Panels")

    if selected_id:
        # === A模式: 详情/编辑预览视图 ===
        sel = next((x for x in panels if x["id"] == selected_id), None)
        if sel:
            if st.button("← 返回"):
                st.session_state["selected_panel"] = None
                st.query_params.clear()
                safe_rerun()
            
            st.divider()
            st.subheader(f"{sel.get('keywords', '无标题')}")
            st.image(
                image_data_uri(sel.get("image")), 
                caption=f"创建人: {sel.get('creator')} | 更新于: {sel.get('created_at', '')[:10]}",
                use_container_width=True
            )
    else:
        # === B模式: 照片墙视图 ===
        if panels:
            st.caption("提示：越久未更新的项目，面板越大、字号越大、文字越红。")
            
            # --- 检索/筛选栏 (备用交互方案) ---
            panel_options = {p["id"]: f"{p.get('keywords')} - {p.get('creator')} ({p.get('created_at','')[:10]})" for p in panels}
            
            col_search, col_dummy = st.columns([2, 2])
            with col_search:
                # 下拉框：允许用户直接输入文字进行搜索
                selected_opt = st.selectbox(
                    "检索", 
                    options=[""] + list(panel_options.keys()),
                    format_func=lambda x: panel_options.get(x, "在此输入关键词搜索..."),
                    help="直接输入关键词可筛选列表，选中后进入编辑模式"
                )
            
            # 如果用户通过下拉框选中了项目，直接跳转
            if selected_opt != "":
                st.session_state["selected_panel"] = selected_opt
                st.query_params["select"] = selected_opt
                safe_rerun()

            # --- 渲染照片墙 ---
            clicked_id = render_photo_wall(panels)
            
            # 如果用户直接点击了图片，处理跳转
            if clicked_id:
                st.session_state["selected_panel"] = clicked_id
                st.query_params["select"] = clicked_id
                safe_rerun()
                
        else:
            st.info("👈 暂无项目，请在侧边栏创建第一个 Panel。")

if __name__ == "__main__":
    main()