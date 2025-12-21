# QNAP Container Station 部署指南

本指南将帮助您在 QNAP Container Station 中部署 Mad Panels 应用。

## 方案一：通过 Docker Compose 部署（推荐）

### 1. 准备文件

将以下文件打包成 zip 或 tar.gz 格式：
- `qnap.Dockerfile`
- `main.py`
- `requirements.txt`
- `docker-compose.yml` (见下方)

### 2. 创建 docker-compose.yml

```yaml
version: '3.8'

services:
  mad-panels:
    build:
      context: .
      dockerfile: qnap.Dockerfile
    image: mad-panels:latest
    container_name: mad-panels
    ports:
      - "8080:8080"
    volumes:
      - mad-panels-data:/app/data
    restart: unless-stopped

volumes:
  mad-panels-data:
```

### 3. 部署步骤

1. 在 QNAP 管理界面中打开 Container Station
2. 选择 "Compose" 选项卡
3. 点击 "Create" 按钮
4. 上传包含上述文件的压缩包
5. 点击 "Validate" 验证配置
6. 点击 "Apply" 启动应用

## 方案二：手动创建镜像和容器

### 1. 创建镜像

1. 在 QNAP 管理界面中打开 Container Station
2. 选择 "Images" 选项卡
3. 点击 "Create" 按钮
4. 选择 "Import from Dockerfile"
5. 上传包含以下文件的压缩包：
   - `qnap.Dockerfile`
   - `main.py`
   - `requirements.txt`
6. 设置镜像名称为 `mad-panels`
7. 设置标签为 `latest`
8. 点击 "Create"

### 2. 创建容器

1. 在 "Images" 选项卡中找到刚刚创建的 `mad-panels:latest` 镜像
2. 点击 "Create Container"
3. 设置容器名称为 `mad-panels`
4. 在 "Ports" 设置中：
   - 添加端口转发：主机端口 8080 -> 容器端口 8080
5. 在 "Volumes" 设置中：
   - 添加卷挂载：选择一个共享文件夹作为主机路径（如 `/share/CACHEDEV1_DATA/mad-panels-data`）-> 容器路径 `/app/data`
6. 点击 "Create" 启动容器

## 方案三：创建可导入的镜像文件

如果您需要一个可以直接导入的镜像文件，请按照以下步骤操作：

### 1. 在可以访问 Docker 的环境中执行以下命令：

```bash
# 构建镜像
docker build -t mad-panels -f qnap.Dockerfile .

# 保存镜像为 tar 文件
docker save mad-panels:latest > mad-panels-qnap.tar
```

### 2. 在 QNAP Container Station 中导入镜像：

1. 在 QNAP 管理界面中打开 Container Station
2. 选择 "Images" 选项卡
3. 点击 "Import" 按钮
4. 选择生成的 `mad-panels-qnap.tar` 文件
5. 点击 "Import" 完成导入

### 3. 使用导入的镜像创建容器：

1. 在 "Images" 选项卡中找到导入的 `mad-panels` 镜像
2. 点击 "Create Container"
3. 按照方案二中的步骤 3-6 完成容器创建

## 访问应用

部署完成后，您可以通过以下地址访问应用：
```
http://your-nas-ip:8080
```

## 数据持久化

应用的数据存储在容器的 `/app/data` 目录中，通过卷挂载确保数据持久化。即使容器被删除或重新创建，您的数据也会保留。

## 故障排除

1. 如果遇到网络问题：
   - 检查 QNAP 的网络设置
   - 确保可以访问 Docker Hub

2. 如果容器无法启动：
   - 检查日志输出以获取错误信息
   - 确保端口没有被占用

3. 如果无法访问应用：
   - 检查防火墙设置
   - 确认端口映射是否正确