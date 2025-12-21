# Mad panels 焦虑照片墙

这是一个用 NiceGUI 写的照片墙应用，用来展示项目 panel。面板会有红色边框，且越久未更新的 panel 边框越粗、文字越红。

## 主要功能

- 在主界面右下角 "+" 按钮创建 panel（上传图片、填写创建人、关键词）
- 点击任意 panel 可以查看大图并编辑（可选择是否更新日期，决定 panel 是否继续变红）
- 支持按标签筛选和搜索功能
- 自动根据 panel 的创建/更新时间调整其在照片墙中的显示效果

## 运行说明

### 方法一：使用 pip 安装依赖

1. 安装依赖：

```bash
pip install -r requirements.txt
```

2. 运行应用：

```bash
python main.py
```

默认情况下，应用将在端口 8080 上运行，可以在浏览器中访问 http://localhost:8080 查看应用。

### 方法二：使用 conda 环境

1. 创建并激活 conda 环境：

```bash
conda env create -f environment.yml
conda activate taskalbum
```

2. 运行应用：

```bash
python main.py
```

### 方法三：使用 Docker（推荐）

1. 构建 Docker 镜像：

```bash
docker build -t mad-panels .
```

注意：如果你在中国大陆，可能会遇到网络问题。在这种情况下，你可以尝试以下方法：
- 使用代理
- 配置 Docker 使用国内镜像加速器
- 使用预先构建的镜像（如果有）

2. 运行容器：

```bash
docker run -p 8080:8080 -v $(pwd)/data:/app/data mad-panels
```

这将启动应用并将本地的 `data` 目录挂载到容器中，以确保数据持久化。

## 配置文件说明

应用使用默认的 NiceGUI 配置，默认监听所有网络接口。可以通过修改 [main.py](file:///home/guozehua/taskalbum/main.py) 最后的 `ui.run()` 调用来更改端口和地址。

### 关于用户隐私和网络安全

默认配置允许从任何网络地址访问应用，这对于本地使用很方便，但在共享网络环境中可能存在隐私风险。

如果您关心数据隐私和网络安全，可以修改 [main.py](file:///home/guozehua/taskalbum/main.py) 文件末尾的 `ui.run()` 调用，添加 `host` 参数：

```python
ui.run(title='Mad Panels Ultimate', host='127.0.0.1', port=8080)
```

这样配置后，应用将只能通过本机访问（localhost），外部网络将无法连接到您的应用，从而保护您的数据和隐私。

## 数据存储

数据与图片将保存在 `data/` 目录下（自动创建）：
- `data/panels.json` - 存储 panel 的元数据
- `data/images/` - 存储上传的图片文件

## 使用说明

1. 在主界面右下角点击 "+" 按钮可以创建新的 panel，需要上传图片并填写创建人和关键词
2. 在照片墙上点击任意 panel 可以放大预览并进行编辑
3. 在弹出窗口中，可以选择更新日期（重置 panel 红色状态）或删除 panel
4. 使用左侧边栏可以按标签筛选 panel
5. 使用顶部搜索框可以根据关键词或创建人搜索 panel