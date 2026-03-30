# C# Code RAG Assistant

基于 **火山引擎 Ark 大模型** 的 C# 代码检索增强生成（RAG）问答系统。

输入 C# 源文件 → 自动切块 + 向量化 → 语义检索 → LLM 生成精准回答。

## 功能特性

- **零依赖预处理** — 纯正则解析 C# 代码，无需安装 Roslyn 等语法树工具
- **多模态 Embedding** — 调用火山引擎多模态向量接口，支持代码语义检索
- **向量缓存** — 自动缓存已计算的向量，重复启动秒级加载
- **流式输出** — LLM 回答实时流式打印，体验流畅
- **目录批量处理** — 支持传入目录，自动递归扫描所有 `.cs` 文件

## 项目结构

```
csharp-rag-assistant/
├── rag_system.py          # 主程序：向量检索 + LLM 问答
├── preprocess_code.py     # 预处理：C# 源文件 → JSON 代码块
├── requirements.txt       # Python 依赖
├── .env.example           # 环境变量模板（需复制为 .env）
├── .gitignore
├── data/                  # 运行时数据（自动生成，已 gitignore）
│   └── .gitkeep
├── examples/
│   └── GeometryUtils.cs   # 示例 C# 文件，可直接用于测试
└── README.md
```

---

## 火山方舟平台配置（保姆级指引）

本项目需要火山方舟提供两个能力：**大语言模型（LLM）** 用于回答问题，**多模态 Embedding 模型** 用于将代码和问题转成向量。你需要分别为它们创建「推理接入点」并获取 API Key。

### 第一步：注册并开通服务

1. 打开 [火山引擎官网](https://www.volcengine.com/)，注册账号并完成 **实名认证**（必须，否则无法调用模型）。
2. 进入 [火山方舟控制台](https://console.volcengine.com/ark)，首次访问会提示开通服务，点击 **「开通」** 即可（免费开通）。

### 第二步：创建 API Key

> API Key 是调用模型时的身份凭证，相当于你的「密码」。

1. 在方舟控制台左侧菜单，点击 **「API Key 管理」**。
2. 点击 **「创建 API Key」**，选择权限范围后确认。
3. **立即复制并保存生成的 API Key**，页面关闭后无法再次查看。

> ⚠️ **注意：**
> - 要用 **方舟专属 API Key**，不是火山引擎 IAM 的 AK/SK（那个是签名认证用的，不兼容本项目的调用方式，会报 401 错误）。
> - **绝对不要** 把 API Key 写进代码或上传到 GitHub！本项目通过 `.env` 文件管理，已在 `.gitignore` 中排除。

### 第三步：创建 LLM 推理接入点

这个接入点用于「回答问题」，即 RAG 系统中最终生成答案的大语言模型。

**方式一：从模型广场快速创建（推荐新手）**

1. 在左侧菜单点击 **「模型广场」**，浏览可用模型。
2. 找到你想用的 LLM 模型（推荐 `Doubao-1.5-pro-32k` 或 `Doubao-seed-2.0-pro`）。
3. 点击模型卡片上的 **「推理」** 按钮。
4. 系统自动创建一个 **预置推理接入点**，你会得到一个 `ep-` 开头的 ID，例如：
   ```
   ep-m-20260329221056-5rcx8
   ```
5. **复制这个 ID**，它就是 `.env` 里的 `ARK_LLM_MODEL`。

**方式二：手动创建自定义接入点**

1. 左侧菜单 → **「在线推理」** → 切换到 **「自定义推理接入点」** 页签。
2. 点击 **「创建推理接入点」**。
3. 填写接入点名称（随意，方便自己辨认即可）→ 选择模型 → 选择 **「按 Token 付费」** → 确认创建。
4. 创建完成后，在列表中找到它，复制 `ep-` 开头的接入点 ID。

### 第四步：创建 Embedding 推理接入点

这个接入点用于「将文本转成向量」，是语义检索的核心。

1. 在 **「模型广场」** 搜索 **多模态向量模型**（如 `Doubao-embedding` 系列，或支持多模态的 Embedding 模型）。
2. 同样点击 **「推理」**，创建接入点。
3. 复制接入点 ID（如 `ep-20260330194436-wmfmw`），这是 `.env` 里的 `ARK_EMBEDDING_MODEL`。

### 第五步：填写 `.env` 配置文件

```bash
cp .env.example .env
```

编辑 `.env`，填入上面获取的三个值：

```env
ARK_API_KEY=你复制的方舟API Key
ARK_LLM_MODEL=ep-m-20260329xxxxxx-xxxxx
ARK_EMBEDDING_MODEL=ep-20260330xxxxxx-xxxxx
ARK_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
```

### 配置速查表

| 配置项 | 在哪里获取 | 格式示例 |
|---|---|---|
| `ARK_API_KEY` | 控制台 → API Key 管理 → 创建 | 一串长字符串 |
| `ARK_LLM_MODEL` | 模型广场 → 选 LLM 模型 → 推理 → 接入点 ID | `ep-m-2026xxxx-xxxxx` |
| `ARK_EMBEDDING_MODEL` | 模型广场 → 选 Embedding 模型 → 推理 → 接入点 ID | `ep-2026xxxx-xxxxx` |
| `ARK_BASE_URL` | 一般不用改 | `https://ark.cn-beijing.volces.com/api/v3` |

> 🎁 **关于费用：** 火山方舟对新用户提供免费 Token 额度，足够体验和测试本项目。具体额度以控制台显示为准。

---

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/你的用户名/csharp-rag-assistant.git
cd csharp-rag-assistant
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置 API Key

按照上面「火山方舟平台配置」章节的指引，完成 `.env` 配置。

### 4. 预处理 C# 代码

```bash
# 处理示例文件（快速体验）
python preprocess_code.py examples/GeometryUtils.cs

# 处理整个目录（递归扫描所有 .cs 文件）
python preprocess_code.py /path/to/your/csharp/project

# 指定输出路径
python preprocess_code.py examples/GeometryUtils.cs -o data/preprocessed_code.json
```

### 5. 启动问答

```bash
python rag_system.py
```

可选参数：

```bash
python rag_system.py --top-k 5        # 检索前 5 个最相似代码块
python rag_system.py --no-cache        # 强制重新计算向量
python rag_system.py --data my.json    # 指定预处理数据文件
```

### 6. 开始提问

```
👉 问题：TriangleArea 方法是怎么计算三角形面积的？
   [1] 匹配度：0.87 | GeometryHelper.TriangleArea
   [2] 匹配度：0.72 | GeometryHelper.Distance
   [3] 匹配度：0.65 | GeometryUtils.cs

🤖 回答：
TriangleArea 方法使用海伦公式计算三角形面积...
```

输入 `exit` 或 `quit` 退出。

---

## 工作原理

```
┌─────────────┐    ┌──────────────┐    ┌─────────────────┐
│  C# 源文件  │ ──▶│ preprocess   │ ──▶│ JSON 代码块     │
│  .cs        │    │ _code.py     │    │ (文件/类/方法)  │
└─────────────┘    └──────────────┘    └────────┬────────┘
                                                │
                   ┌──────────────┐             │
                   │ Embedding    │◀────────────┘
                   │ 向量化       │
                   └──────┬───────┘
                          │
┌─────────────┐    ┌──────▼───────┐    ┌─────────────────┐
│  用户提问   │ ──▶│ 余弦相似度   │ ──▶│ Top-K 代码块    │
│             │    │ 语义检索     │    │                 │
└─────────────┘    └──────────────┘    └────────┬────────┘
                                                │
                   ┌──────────────┐             │
                   │  LLM 生成    │◀────────────┘
                   │  流式回答    │
                   └──────────────┘
```

---

## 常见问题

**Q: 报错 `MultimodalEmbedding object is not subscriptable`**

A: `resp.data` 是单个对象而非列表，应使用 `resp.data.embedding` 而非 `resp.data[0].embedding`。本项目已修复此问题。

**Q: 报错 401 认证失败**

A: 请确认你使用的是方舟控制台「API Key 管理」页面创建的 Key，而不是火山引擎 IAM 的 AK/SK。

**Q: 报错 404 模型不存在**

A: `.env` 中应填写 `ep-` 开头的接入点 ID，而不是模型名称（如 `doubao-pro-32k`）。

**Q: 如何支持更多编程语言？**

A: 修改 `preprocess_code.py` 中的正则表达式即可适配其他语言（Java、Python 等），整体流程不变。

---

## License

MIT
