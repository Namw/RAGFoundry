# API Key 配置说明

本项目已将所有硬编码的 API key 迁移到统一的配置管理系统中。

## 快速开始

### 1. 配置 API Keys

复制 `.env.example` 为 `.env`，并填入你的真实 API key：

```bash
cp .env.example .env
```

然后编辑 `.env` 文件：

```bash
# 阿里云通义千问 DashScope API Key
DASHSCOPE_API_KEY=your_actual_dashscope_key_here

# OpenAI API Key
OPENAI_API_KEY=your_actual_openai_key_here
```

### 2. 安装依赖（可选但推荐）

安装 `python-dotenv` 以自动加载 `.env` 文件：

```bash
# 如果使用虚拟环境
pip install python-dotenv

# 或安装所有项目依赖
pip install -r requirements.txt
```

**注意**：即使不安装 `python-dotenv`，配置系统也能工作，但你需要手动设置环境变量。

### 3. 使用配置

在你的代码中使用统一的配置模块：

```python
from config import config

# 使用 API key
api_key = config.dashscope_api_key
openai_key = config.openai_api_key
base_url = config.dashscope_base_url
```

或者使用函数方式：

```python
from config import get_api_key

dashscope_key = get_api_key("DASHSCOPE_API_KEY")
openai_key = get_api_key("OPENAI_API_KEY")
```

## 配置优先级

配置系统按以下优先级加载配置：

1. **系统环境变量**（最高优先级）
2. **`.env` 文件**
3. **默认值**（如果在代码中提供）

## 验证配置

运行以下命令验证配置是否正确：

```bash
python3 config.py
```

如果配置正确，你会看到：

```
✓ 已加载配置文件: /path/to/.env

=== 配置测试 ===
DASHSCOPE_API_KEY: sk-4ff43f9226704eec...
OPENAI_API_KEY: sk-proj-29mMOzYcfELd...
DASHSCOPE_BASE_URL: https://dashscope.aliyuncs.com/compatible-mode/v1

✓ 配置加载成功!
```

## 无需 python-dotenv 的方式

如果无法安装 `python-dotenv`，可以手动设置环境变量：

### macOS/Linux:

```bash
export DASHSCOPE_API_KEY="your_key_here"
export OPENAI_API_KEY="your_key_here"
```

或在 `~/.bashrc` 或 `~/.zshrc` 中添加上述行使其永久生效。

### Windows (PowerShell):

```powershell
$env:DASHSCOPE_API_KEY="your_key_here"
$env:OPENAI_API_KEY="your_key_here"
```

### Windows (CMD):

```cmd
set DASHSCOPE_API_KEY=your_key_here
set OPENAI_API_KEY=your_key_here
```

## 安全注意事项

1. **永远不要提交 `.env` 文件到 Git**
   - 已添加到 `.gitignore` 中

2. **定期更换 API Keys**
   - 特别是如果怀疑密钥泄露

3. **使用环境变量**
   - 在生产环境中，建议使用系统环境变量而非 `.env` 文件

4. **最小权限原则**
   - 为不同环境使用不同的 API key
   - 限制 API key 的权限

## 已修改的文件清单

以下 19 个文件已被修改，移除了硬编码的 API key：

### BaseTool/
- `ChatDashScope.py`
- `DashScopeEmbeddings.py`

### App/
- `ReActDemo2.py`
- `RetrievalQADemo.py`
- `CRCDemo.py`

### App/RagLab/FixedChunk/
- `FixedlengthChunking.py`
- `chunkQueryLlmRP.py`
- `chunkMetadataLlmRerankQuery.py`

### App/RagLab/SemanticChunk/
- `SemanticLlmChunk.py`

### App/RagLab/StructureChunk/
- `StructureChunkExcel.py`
- `StructureChunkQuery.py`
- `StructureChunkExcelEbdApi.py`
- `StructureChunkQueryEbdApi.py`

### study_code/
- `embedbDemo1.py`
- `practiceDemo1.py`
- `autogenDemo1.py`

### study_code_apr/
- `Crawl4AIAliyunDemo.py`
- `Crawl4AIDemo1.py`
- `Crawl4AIGptDemo.py`

## 故障排查

### 问题：找不到环境变量

**错误信息**：
```
ValueError: 未找到环境变量 'DASHSCOPE_API_KEY'
```

**解决方案**：
1. 确认 `.env` 文件存在并包含正确的配置
2. 检查 `.env` 文件格式（每行一个配置，使用 `KEY=value` 格式）
3. 如果使用环境变量，确认已正确设置

### 问题：python-dotenv 未安装警告

**警告信息**：
```
警告: python-dotenv 未安装
```

**解决方案**：
- 安装 python-dotenv：`pip install python-dotenv`
- 或者手动设置系统环境变量（见上文）

## 获取 API Keys

- **DashScope（通义千问）**: https://dashscope.console.aliyun.com/apiKey
- **OpenAI**: https://platform.openai.com/api-keys

## 更多帮助

如有问题，请检查：
1. `.env` 文件是否存在
2. API key 是否正确复制（无多余空格）
3. 环境变量是否正确设置
