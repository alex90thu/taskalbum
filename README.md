# 照片墙 - 项目进度展示（Streamlit）

这是一个用 Streamlit 写的照片墙应用，用来展示项目 panel。面板的尺寸会随创建时间增长而放大（即越久未更新的 panel 越大）。

## 主要功能

- 在侧边栏创建 panel（上传图片、填写创建人、关键词）
- 在主区域点击 panel 可以放大预览并编辑（可选择是否更新日期，决定 panel 是否继续变大）
- 在侧边栏编辑模式下可以删除 panel
- 自动根据 panel 的创建/更新时间调整其在照片墙中的显示尺寸

## 运行说明

### 方法一：使用 pip 安装依赖

1. 安装依赖：

```bash
pip install -r requirements.txt
```

2. 运行应用：

```bash
streamlit run app.py
```

默认情况下，应用将在端口 7840 上运行，可以在浏览器中访问 http://localhost:7840 查看应用。

### 方法二：使用 conda 环境

1. 创建并激活 conda 环境：

```bash
conda env create -f environment.yml
conda activate taskalbum
```

2. 运行应用：

```bash
streamlit run app.py
```

## 配置文件说明

应用使用 `.streamlit/config.toml` 文件进行配置：

```toml
[server]
port = 7840
# 如果你想锁死只能本机访问，就把下面这行前面你的别注释下面这行
# address = "127.0.0.1"  
```

### 关于用户隐私和网络安全

默认配置允许从任何网络地址访问应用，这对于本地使用很方便，但在共享网络环境中可能存在隐私风险。

如果您关心数据隐私和网络安全，强烈建议取消注释 `address = "127.0.0.1"` 这一行：

```toml
[server]
port = 7840
address = "127.0.0.1"
```

这样配置后，应用将只能通过本机访问（localhost），外部网络将无法连接到您的应用，从而保护您的数据和隐私。

## 数据存储

数据与图片将保存在 `data/` 目录下（自动创建）：
- `data/panels.json` - 存储 panel 的元数据
- `data/images/` - 存储上传的图片文件

## 使用说明

1. 在左侧边栏可以创建新的 panel，需要上传图片并填写创建人和关键词
2. 在主区域的照片墙上点击任意 panel 可以放大预览并在侧边栏进行编辑
3. 在侧边栏的编辑模式下，可以选择更新日期（重置 panel 大小）或删除 panel
4. 编辑完成后可以点击"取消选择"返回照片墙主界面