# 照片墙 - 项目进度展示（Streamlit）

这是一个用 Streamlit 写的照片墙应用，用来展示项目 panel。面板的尺寸会随创建时间增长而放大（即越久未更新的 panel 越大）。

主要功能：
- 在侧边栏创建 panel（上传图片、填写创建人、关键词）
- 在主区域编辑 panel（可选择是否更新日期，决定 panel 是否变大）
- 在编辑区域删除 panel

运行说明：

1. 安装依赖：

```bash
pip install -r requirements.txt
```

2. 运行应用：

```bash
streamlit run app.py
```

数据与图片将保存在 `data/` 目录下（自动创建）。

注意：当前实现将照片墙作为可视化（HTML/CSS grid）渲染，编辑操作在下方的面板列表中进行。
