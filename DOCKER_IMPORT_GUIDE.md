# Docker 镜像包使用指南

这个 tar.gz 文件包含了构建 Mad Panels Docker 镜像所需的所有文件。

## 包含的文件

- `Dockerfile`: 构建镜像的指令文件
- `main.py`: 应用程序主文件
- `requirements.txt`: Python 依赖列表
- `environment.yml`: Conda 环境配置文件
- `README.md`: 项目说明文档
- `.dockerignore`: Docker 构建忽略文件

## 如何使用这个包

### 1. 解压文件

```bash
tar -xzf mad-panels-docker-package.tar.gz
```

### 2. 构建 Docker 镜像

```bash
docker build -t mad-panels .
```

### 3. 运行容器

```bash
docker run -p 8080:8080 -v $(pwd)/data:/app/data mad-panels
```

这将在端口 8080 上启动应用，并将本地的 `data` 目录挂载到容器中以实现数据持久化。

## 导出和导入镜像（可选）

如果您已经构建了镜像并希望将其导出为文件：

### 导出镜像为 tar 文件

```bash
docker save -o mad-panels-image.tar mad-panels
```

或者压缩版本：

```bash
docker save mad-panels | gzip > mad-panels-image.tar.gz
```

### 在另一台机器上导入镜像

```bash
docker load -i mad-panels-image.tar
```

或者如果是压缩版本：

```bash
gunzip -c mad-panels-image.tar.gz | docker load
```

## 故障排除

如果您在中国大陆并且遇到网络问题，请考虑以下解决方案：

1. 配置 Docker 使用国内镜像加速器
2. 使用代理网络
3. 在可以访问 Docker Hub 的环境中构建镜像，然后导出为文件传输回来