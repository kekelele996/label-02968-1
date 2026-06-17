FROM python:3.9-slim

WORKDIR /app

# 设置国内镜像源加速
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 暴露端口
EXPOSE 8000

# 启动并自动进行 DB 初始化（已在 lifespan 事件内实现）
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
