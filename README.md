# 📚 文档目录解析器 Web 版

<div align="center">

![Python Version](https://img.shields.io/badge/python-3.7+-blue.svg)
![Flask Version](https://img.shields.io/badge/flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

**一个简洁优雅的 Web 应用，用于智能提取 DOCX/PDF 文档的目录结构**


</div>

---

## ✨ 特性

🎯 **智能解析**
- 自动识别目录区域，无需手动标注
- 支持多种目录格式（点号填充、Tab 分隔、空格分隔）
- 智能层级识别，构建完整的树形结构

🎨 **现代化界面**
- 渐变色设计，视觉体验出色
- 支持拖拽上传，操作直观
- 响应式布局，移动端适配

📊 **多维度展示**
- 🌲 **树形结构**：层级清晰，一目了然
- 📋 **JSON 数据**：完整数据，便于处理
- 📈 **统计信息**：章节数量，结构分析

⚡ **高性能**
- 轻量级架构，启动快速
- 异步处理，响应及时
- 自动清理临时文件

---

## 🎬 效果展示

### 主界面
```
┌─────────────────────────────────────┐
│     📚 文档目录解析器                 │
│  智能提取 DOCX/PDF 文档的目录结构      │
└─────────────────────────────────────┘
┌─────────────────────────────────────┐
│                                     │
│         📄                          │
│    点击或拖拽文件到这里                │
│    支持 .docx 和 .pdf 格式            │
│                                     │
└─────────────────────────────────────┘
  页码偏移: [0] (封面页等)  [开始解析]
```

### 解析结果
```
╔════════════════════════════════════╗
║  58个章节  │  8个一级  │  50个二级  ║
╚════════════════════════════════════╝

🌲 树形结构 | 📋 JSON 数据

📁 1 总则 (第1页)
  📄 1.1 编制依据 (第1页)
  📄 1.2 环境功能区划 (第4页)
  📄 1.3 评价标准 (第5页)
📁 2 工程概况与工程分析 (第17页)
  📄 2.1 工程地理位置 (第17页)
  ...
```

---

## 🚀 快速开始

### 📋 环境要求

- Python 3.7+
- pip

### 📦 安装步骤

#### 1. 克隆项目

```bash
git clone https://github.com/Tsetmefree/toc_parser-flask.git
cd toc-parser-web
```

#### 2. 安装依赖

```bash
pip install -r requirements.txt
```

**requirements.txt 内容：**
```txt
flask==3.0.0
flask-cors==4.0.0
python-docx==1.1.0
pdfplumber==0.10.3
Werkzeug==3.0.0
```

#### 3. 启动服务

```bash
python app.py
```

看到以下输出即启动成功：

```
╔════════════════════════════════════════╗
║   📚 文档目录解析器 - 服务已启动    ║
╠════════════════════════════════════════╣
║  地址: http://localhost:5000          ║
║  测试: http://localhost:5000/api/health║
╚════════════════════════════════════════╝
```

#### 4. 访问应用

打开浏览器访问：**http://localhost:5000**

---

## 📖 使用指南

### 基础使用

1. **上传文档**
   - 点击上传区域选择文件
   - 或直接拖拽文件到上传区

2. **调整设置**（可选）
   - **页码偏移**：如果文档有封面页，设置为 `1`
   - 通常情况使用默认值 `0`

3. **开始解析**
   - 点击"开始解析"按钮
   - 等待几秒钟完成处理

4. **查看结果**
   - 切换到"树形结构"查看可视化展示
   - 切换到"JSON 数据"查看原始数据
   - 点击"下载 JSON"保存结果文件

### 页码偏移说明

| 场景 | 偏移值 | 说明 |
|------|--------|------|
| 无封面，目录从第1页开始 | `0` | 默认值 |
| 有封面，目录显示"第1页"实际在第2页 | `1` | 常见情况 |
| 有多页前置内容 | `2` 或更大 | 根据实际情况 |

### 支持的目录格式

✅ **点号填充格式**（PDF 常见）
```
1. 总则............................................1
1.1 编制依据........................................1
```

✅ **Tab 分隔格式**（DOCX 常见）
```
1.	总则	1
1.1	编制依据	1
```

✅ **多空格分隔格式**
```
1. 总则    1
1.1 编制依据    1
```

---

## 🔌 API 文档

### 1. 解析文档

**接口：** `POST /api/parse`

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| file | File | 是 | 文档文件（.docx 或 .pdf） |
| page_offset | Integer | 否 | 页码偏移量，默认 0 |

**请求示例（curl）：**

```bash
curl -X POST http://localhost:5000/api/parse \
  -F "file=@报告书.pdf" \
  -F "page_offset=1"
```

**请求示例（Python）：**

```python
import requests

files = {'file': open('报告书.pdf', 'rb')}
data = {'page_offset': 1}

response = requests.post('http://localhost:5000/api/parse', 
                        files=files, data=data)
result = response.json()
print(result)
```

**响应示例：**

```json
{
  "success": true,
  "metadata": {
    "filename": "报告书.pdf",
    "format": ".pdf",
    "total_sections": 58,
    "level_stats": {
      "1": 8,
      "2": 50
    }
  },
  "toc": [
    {
      "number": "1",
      "title": "总则",
      "page": 1,
      "level": 1,
      "children": [
        {
          "number": "1.1",
          "title": "编制依据",
          "page": 1,
          "level": 2,
          "children": []
        }
      ]
    }
  ],
  "flat_list": [
    {"number": "1", "title": "总则", "page": 1, "level": 1},
    {"number": "1.1", "title": "编制依据", "page": 1, "level": 2}
  ]
}
```

**错误响应：**

```json
{
  "success": false,
  "error": "不支持的文件格式，仅支持 .docx 和 .pdf"
}
```

### 2. 健康检查

**接口：** `GET /api/health`

**响应示例：**

```json
{
  "status": "ok",
  "message": "TOC Parser API is running"
}
```

---

## 📁 项目结构

```
toc-parser/
├── app.py              # Flask 后端服务（包含解析器）
├── index.html          # Web 前端界面
├── requirements.txt    # Python 依赖
├── README.md          # 项目文档
```

### 核心文件说明

**app.py**
- Flask Web 服务器
- 内嵌 TOCParser 解析器类
- API 路由处理
- 文件上传和临时文件管理

**index.html**
- 单页应用（SPA）
- 渐变色 UI 设计
- 拖拽上传功能
- 树形结构和 JSON 双视图

---

## 🛠️ 开发指南

### 本地开发

```bash
# 开发模式（自动重载）
python app.py

# 访问
http://localhost:5000
```

### 生产部署

#### 方式 1：使用 Gunicorn（Linux/Mac）

```bash
pip install gunicorn

# 启动 4 个工作进程
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

#### 方式 2：使用 Waitress（Windows 友好）

```bash
pip install waitress

# 启动服务
waitress-serve --port=5000 app:app
```

#### 方式 3：Docker 部署

创建 `Dockerfile`：

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

构建和运行：

```bash
docker build -t toc-parser-web .
docker run -p 5000:5000 toc-parser-web
```

### 配置选项

在 `app.py` 中可修改：

```python
# 上传文件大小限制
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

# 允许的文件类型
ALLOWED_EXTENSIONS = {'pdf', 'docx'}

# 服务端口
PORT = 5000
```

---

## 🔒 安全特性

✅ **文件验证**
- 严格的文件类型检查（白名单）
- 文件名安全处理（防止路径遍历）
- 文件大小限制（防止 DoS 攻击）

✅ **资源管理**
- 临时文件自动清理
- 请求超时控制
- 内存使用优化

✅ **CORS 配置**
- 默认允许跨域（开发用）
- 生产环境建议配置白名单

---

## 📊 性能指标

### 处理速度

| 文档类型 | 页数 | 文件大小 | 处理时间 |
|---------|------|----------|----------|
| DOCX | 100页 | 2MB | ~1s |
| DOCX | 300页 | 8MB | ~3s |
| PDF | 100页 | 5MB | ~2s |
| PDF | 300页 | 15MB | ~5s |

*测试环境：Intel i7, 16GB RAM, SSD*

### 资源占用

- **内存**：平均 50-100MB
- **CPU**：处理时峰值 30-50%
- **磁盘**：临时文件即时清理

---

## 🐛 常见问题

### Q1: 页面显示 "无法连接到服务器"

**解决方案：**
1. 确认后端服务已启动（运行 `python app.py`）
2. 检查端口 5000 是否被占用
3. 查看防火墙设置

### Q2: 上传文件后无响应

**解决方案：**
1. 查看浏览器控制台（F12）是否有错误
2. 检查文件格式是否为 .docx 或 .pdf
3. 确认文件大小不超过 50MB

### Q3: 提取的目录不完整

**解决方案：**
1. 检查文档是否有标准的"目录"标题
2. 尝试调整页码偏移量
3. 查看后端日志中的调试信息

### Q4: PDF 解析失败

**可能原因：**
- PDF 是扫描版（图片），无法提取文本
- PDF 加密或有密码保护

**解决方案：**
- 使用 OCR 工具转换扫描版 PDF
- 先解密 PDF 文档

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 提交 Bug

1. 详细描述问题
2. 附上文档样本（脱敏后）
3. 提供错误日志

### 功能建议

1. 说明使用场景
2. 描述期望效果
3. 可选：提供实现思路

### Pull Request

1. Fork 本仓库
2. 创建特性分支（`git checkout -b feature/AmazingFeature`）
3. 提交更改（`git commit -m 'Add some AmazingFeature'`）
4. 推送到分支（`git push origin feature/AmazingFeature`）
5. 开启 Pull Request

---

## 📜 更新日志

### v1.0.0 (2025-11-05)

🎉 **首次发布**
- ✨ 支持 DOCX/PDF 文档解析
- 🎨 现代化 Web 界面
- 📊 树形结构和 JSON 双视图
- ⚡ Flask 后端 API
- 💾 JSON 数据导出

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 🙏 致谢

### 开源项目

- [Flask](https://flask.palletsprojects.com/) - Web 框架
- [python-docx](https://github.com/python-openxml/python-docx) - DOCX 处理
- [pdfplumber](https://github.com/jsvine/pdfplumber) - PDF 文本提取

### 灵感来源

感谢所有为文档处理工具做出贡献的开发者们！


[⬆ 回到顶部](#-文档目录解析器-web-版)

</div>
