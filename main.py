import os
import json
import uuid
import mimetypes
from datetime import datetime, timezone
from nicegui import ui, app

# ==========================================
# 1. 基础配置
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMAGES_DIR = os.path.join(DATA_DIR, "images")
PANELS_FILE = os.path.join(DATA_DIR, "panels.json")

os.makedirs(IMAGES_DIR, exist_ok=True)
app.add_static_files('/images', IMAGES_DIR)

def load_panels():
    if not os.path.exists(PANELS_FILE): return []
    try:
        with open(PANELS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except: return []

def save_panels(panels):
    with open(PANELS_FILE, "w", encoding="utf-8") as f:
        json.dump(panels, f, ensure_ascii=False, indent=2)

def now_iso():
    return datetime.now(timezone.utc).isoformat()

# ==========================================
# 2. 状态管理
# ==========================================
class State:
    def __init__(self):
        self.panels = load_panels()
        self.search_term = ""
        self.selected_tag = None
        # 这里的 buffer 现在存储字典: {'name': str, 'content': bytes}
        self.pending_upload = None 
        self.dialog_ref = None 
        self.current_editing_panel = None

    def get_filtered_panels(self):
        res = self.panels
        if self.selected_tag:
            res = [p for p in res if self.selected_tag in p.get('keywords', '')]
        if self.search_term:
            q = self.search_term.lower()
            res = [p for p in res if q in p.get('keywords', '').lower() or q in p.get('creator', '').lower()]
        return res

    def get_all_tags(self):
        tags = set()
        for p in self.panels:
            kws = p.get('keywords', '').replace(',', ' ').split()
            tags.update(kws)
        return sorted(list(tags))

    # --- 核心修复：异步处理上传 ---
    async def handle_upload(self, e):
        """
        上传回调：立即读取并缓存数据，兼容同步/异步文件对象
        """
        try:
            # 1. 获取文件名 (兼容性处理)
            filename = "image.png"
            if hasattr(e, 'name'): 
                filename = e.name
            elif hasattr(e, 'file') and hasattr(e.file, 'name'): 
                filename = e.file.name

            # 2. 获取内容 (重点修复部分)
            content = b""
            if hasattr(e, 'content'):
                # 旧版或同步模式
                content = e.content.read()
            elif hasattr(e, 'file'):
                # 新版或异步模式
                if hasattr(e.file, 'read'):
                    # 尝试判断是否是协程函数
                    import inspect
                    if inspect.iscoroutinefunction(e.file.read) or inspect.iscoroutine(e.file.read):
                         # 必须 await
                         content = await e.file.read() 
                    else:
                         # 尝试直接调用，如果返回的是协程对象再 await
                         result = e.file.read()
                         if inspect.iscoroutine(result):
                             content = await result
                         else:
                             content = result

            if not content:
                ui.notify('读取文件内容为空', type='warning')
                return

            # 3. 存入 State
            self.pending_upload = {
                'name': filename,
                'content': content # 这里是 bytes，不是对象
            }
            ui.notify('图片上传成功，请点击保存', type='positive')
            
        except Exception as err:
            ui.notify(f'上传处理失败: {str(err)}', type='negative')
            print(f"Upload Error: {err}")

    def save_panel(self, creator, keywords, reset_time):
        """
        保存逻辑：现在是完全同步的，因为数据已经在 handle_upload 里读好了
        """
        # A. 新建模式
        if self.current_editing_panel is None:
            if not self.pending_upload:
                ui.notify('必须上传一张图片', type='warning')
                return
            
            # 1. 确定文件名
            original_name = self.pending_upload['name']
            ext = os.path.splitext(original_name)[1]
            if not ext: ext = mimetypes.guess_extension("image/png") or ".png"
            
            file_id = uuid.uuid4().hex
            filename = f"{file_id}{ext}"
            
            # 2. 写入文件
            with open(os.path.join(IMAGES_DIR, filename), 'wb') as f:
                f.write(self.pending_upload['content'])
            
            new_p = {
                "id": uuid.uuid4().hex, 
                "image": filename, 
                "creator": creator, 
                "keywords": keywords, 
                "created_at": now_iso()
            }
            self.panels.append(new_p)
            ui.notify('创建成功')

        # B. 编辑模式
        else:
            target = self.current_editing_panel
            # 如果有新上传，则替换
            if self.pending_upload:
                original_name = self.pending_upload['name']
                ext = os.path.splitext(original_name)[1] or ".png"
                
                filename = f"{uuid.uuid4().hex}{ext}"
                with open(os.path.join(IMAGES_DIR, filename), 'wb') as f:
                    f.write(self.pending_upload['content'])
                target['image'] = filename
            
            target['creator'] = creator
            target['keywords'] = keywords
            if reset_time:
                target['created_at'] = now_iso()
            ui.notify('更新成功')

        save_panels(self.panels)
        self.pending_upload = None # 清空
        self.dialog_ref.close()
        gallery_area.refresh()
        sidebar_tags.refresh()

    def delete_panel(self):
        if self.current_editing_panel:
            self.panels = [p for p in self.panels if p['id'] != self.current_editing_panel['id']]
            save_panels(self.panels)
            ui.notify('已删除')
            self.dialog_ref.close()
            gallery_area.refresh()
            sidebar_tags.refresh()

state = State()

# ==========================================
# 3. UI 组件
# ==========================================

def open_lightbox(panel=None):
    """万能 Lightbox"""
    state.current_editing_panel = panel
    state.pending_upload = None # 重置

    with ui.dialog() as dialog, ui.card().classes('w-full max-w-6xl h-[85vh] p-0 gap-0 overflow-hidden flex flex-row'):
        state.dialog_ref = dialog
        
        ui.button(icon='close', on_click=dialog.close).props('flat round color=white').classes('absolute top-4 right-4 z-50 bg-black/30 hover:bg-black/50')

        # 左侧：大图展示区
        with ui.element('div').classes('w-2/3 h-full bg-black flex items-center justify-center relative'):
            if panel:
                ui.image(f"/images/{panel['image']}").classes('max-w-full max-h-full object-contain')
            else:
                with ui.column().classes('items-center gap-2 opacity-50'):
                    ui.icon('add_photo_alternate', size='4rem', color='white')
                    ui.label('请在右侧上传图片').classes('text-white')

        # 右侧：操作区
        with ui.column().classes('w-1/3 h-full p-6 bg-white dark:bg-gray-800 overflow-y-auto justify-between'):
            # 表单
            with ui.column().classes('w-full gap-4'):
                ui.label('Edit Panel' if panel else 'New Panel').classes('text-2xl font-black text-gray-800 dark:text-gray-100 mb-2')
                
                ui.label('图片源').classes('text-xs font-bold text-gray-400 uppercase')
                
                # --- 修改点：绑定新的 async handle_upload ---
                ui.upload(on_upload=state.handle_upload, 
                          auto_upload=True, label="点击上传替换" if panel else "上传图片") \
                    .props('flat bordered icon=cloud_upload').classes('w-full')
                
                c = ui.input('创建人 (Creator)', value=panel['creator'] if panel else '').classes('w-full')
                k = ui.input('关键词 (Keywords)', value=panel['keywords'] if panel else '').classes('w-full')
                
                reset_chk = None
                if panel:
                    try:
                        days = (datetime.now(timezone.utc) - datetime.fromisoformat(panel['created_at'])).days
                    except: days = 0
                    
                    with ui.row().classes('items-center gap-2 mt-2 p-2 bg-red-50 rounded text-red-800'):
                        ui.icon('timelapse')
                        ui.label(f"当前焦虑值: {days} 天未更新").classes('text-sm font-bold')
                    
                    reset_chk = ui.checkbox('更新时间 (重置焦虑状态)').props('color=red')

            # 按钮
            with ui.column().classes('w-full gap-2'):
                ui.separator()
                ui.button('保存提交', icon='save', 
                          on_click=lambda: state.save_panel(c.value, k.value, reset_chk.value if reset_chk else True)) \
                    .classes('w-full py-2 text-lg font-bold shadow-lg').props('color=red-600')
                
                if panel:
                    ui.button('删除此图', icon='delete', color='grey', on_click=state.delete_panel).props('flat outline').classes('w-full')

    dialog.open()


@ui.refreshable
def sidebar_tags():
    ui.label('Mad Panels').classes('text-2xl font-black text-red-600 mb-6 px-2')
    ui.label('TAGS').classes('text-xs font-bold text-gray-400 mb-2 px-2')
    
    base_style = 'w-full justify-start text-sm transition-colors px-4 py-2 rounded-lg '
    act_style = 'bg-red-50 text-red-600 font-bold' if state.selected_tag is None else 'text-gray-600 hover:bg-gray-100'
    
    ui.button('全部', icon='apps', on_click=lambda: [setattr(state, 'selected_tag', None), gallery_area.refresh(), sidebar_tags.refresh()]) \
        .props('flat dense align=left').classes(base_style + act_style)

    for tag in state.get_all_tags():
        if not tag: continue
        is_sel = state.selected_tag == tag
        style = 'bg-red-50 text-red-600 font-bold' if is_sel else 'text-gray-600 hover:bg-gray-100'
        ui.button(f'# {tag}', on_click=lambda t=tag: [setattr(state, 'selected_tag', t), gallery_area.refresh(), sidebar_tags.refresh()]) \
            .props('flat dense align=left').classes(base_style + style)

@ui.refreshable
def gallery_area():
    panels = state.get_filtered_panels()
    
    if not panels:
        with ui.column().classes('w-full items-center mt-20 opacity-40'):
            ui.icon('auto_awesome_mosaic', size='4rem')
            ui.label('暂无图片，点击右下角 + 号新建').classes('mt-2')
        return

    # 瀑布流布局
    with ui.element('div').classes('w-full p-4 columns-2 md:columns-3 lg:columns-5 gap-4 space-y-4'):
        for p in panels:
            try:
                days = (datetime.now(timezone.utc) - datetime.fromisoformat(p['created_at'])).days
            except: days = 0
            
            # 焦虑红框
            border_w = min(days, 12) 
            border_style = f'border: {border_w}px solid rgba(220, 38, 38, {min(days*0.15, 0.9)});' if days > 0 else ''
            
            with ui.card().style(border_style).classes('break-inside-avoid p-0 rounded-lg overflow-hidden cursor-pointer group hover:brightness-110 transition-all border-none shadow-sm') \
                          .on('click', lambda _, panel=p: open_lightbox(panel)):
                
                ui.image(f"/images/{p['image']}").classes('w-full h-auto block')
                
                with ui.column().classes('p-2 gap-0 bg-white dark:bg-gray-800'):
                    txt_color = f'color: rgb({min(255, days*60)}, 0, 0)'
                    ui.label(p.get('keywords', 'Untitled')).style(txt_color).classes('font-bold text-sm leading-tight')
                    
                    with ui.row().classes('justify-between w-full mt-1'):
                        ui.label(p.get('creator')).classes('text-[10px] text-gray-400')
                        if days > 0:
                             ui.label(f'+{days}d').classes('text-[10px] font-bold text-red-400')

# ==========================================
# 4. 主页面
# ==========================================
@ui.page('/')
def main_page():
    ui.colors(primary='#EF4444')
    
    # 顶部栏
    with ui.header(elevated=False).classes('bg-white dark:bg-gray-900 border-b border-gray-100 dark:border-gray-800 px-4'):
        with ui.row().classes('items-center w-full gap-4'):
            ui.button(icon='menu', on_click=lambda: drawer.toggle()).props('flat color=grey')
            ui.label('GALLERY').classes('text-xl font-black tracking-widest text-red-600 hidden sm:block')
            ui.space()
            # 搜索框
            with ui.input(placeholder='Search...', on_change=lambda e: [setattr(state, 'search_term', e.value), gallery_area.refresh()]) \
                .props('rounded outlined dense').classes('w-48 sm:w-64 bg-gray-50 dark:bg-gray-800') as search_box:
                with search_box.add_slot('prepend'): ui.icon('search')

    # 侧边栏
    global drawer
    with ui.left_drawer(value=True).classes('bg-white dark:bg-gray-900 border-r border-gray-100 dark:border-gray-800 w-56') as drawer:
        sidebar_tags()

    # 主区域
    gallery_area()

    # 右下角悬浮：仅保留新建按钮
    ui.button(icon='add', on_click=lambda: open_lightbox(None)) \
        .props('round size=lg shadow-lg').classes('fixed bottom-8 right-8 z-50 bg-red-600 text-white hover:scale-110 hover:rotate-90 transition-all duration-300')

ui.run(title='Mad Panels Ultimate', port=8080)

# 如果您关心数据隐私和网络安全，可以修改 [main.py](file:///home/guozehua/taskalbum/main.py) 文件末尾的 `ui.run()` 调用，添加 `host` 参数：
# ui.run(title='Mad Panels Ultimate', host='127.0.0.1', port=8080)
# 这样，您的数据将只被限制在 127.0.0.1 上。