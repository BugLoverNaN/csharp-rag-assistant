# Git & GitHub 上传教程（从零开始）

这是一份面向新手的完整教程，教你如何把本地项目上传到 GitHub。

---

## 〇、前置准备

### 安装 Git

**Windows：**
1. 下载 [Git for Windows](https://git-scm.com/download/win)，一路默认安装即可。
2. 安装完成后，右键桌面空白处，看到「Git Bash Here」就说明成功了。

**验证安装：** 打开终端（Windows 用 Git Bash 或 CMD），输入：
```bash
git --version
# 应该输出类似: git version 2.47.0
```

### 注册 GitHub 账号

去 [github.com](https://github.com) 注册一个账号（免费）。记住你的用户名，后面要用。

### 首次使用 Git：配置身份

告诉 Git 你是谁（只需要做一次，以后不用再配）：

```bash
git config --global user.name "你的GitHub用户名"
git config --global user.email "你的邮箱@example.com"1820191867@qq.com
```

> 这里的邮箱最好和 GitHub 注册邮箱一致。

---

## 一、在 GitHub 上创建仓库

1. 登录 GitHub，点击右上角 **「+」** → **「New repository」**。
2. 填写信息：
   - **Repository name：** `csharp-rag-assistant`（仓库名）
   - **Description：** `基于火山引擎的 C# 代码 RAG 问答系统`（可选）
   - **Public / Private：** 选 Public（公开）或 Private（私有），随你
   - ⚠️ **不要** 勾选 `Add a README file`（因为我们本地已经有了）
   - ⚠️ **不要** 选 `.gitignore` 模板（我们本地也有了）
3. 点击 **「Create repository」**。
4. 创建完成后，GitHub 会显示一个页面，上面有仓库地址，长这样：
   ```
   https://github.com/你的用户名/csharp-rag-assistant.git
   ```
   **先不要关这个页面**，后面要复制这个地址。

---

## 二、在本地初始化 Git 并上传

打开终端，`cd` 到你的项目文件夹：

```bash
# 进入项目目录（把路径换成你自己的）
cd E:\Code\2026.3.22 RAG_learning\csharp-rag-assistant
```

> Windows 用户如果用 CMD，路径中有空格要加引号。推荐用 Git Bash。

### 第 1 步：初始化 Git 仓库

```bash
git init
```

这条命令会在当前目录创建一个隐藏的 `.git` 文件夹，表示「这个目录现在是一个 Git 仓库了」。

### 第 2 步：添加所有文件到暂存区

```bash
git add .
```

这里的 `.` 表示「当前目录下所有文件」。Git 会自动根据 `.gitignore` 的规则，跳过不需要上传的文件（比如 `.env`、`__pycache__`）。

**想看看哪些文件被添加了？**

```bash
git status
```

你会看到类似这样的输出（绿色表示已添加）：

```
new file:   .env.example
new file:   .gitignore
new file:   LICENSE
new file:   README.md
new file:   data/.gitkeep
new file:   examples/GeometryUtils.cs
new file:   preprocess_code.py
new file:   rag_system.py
new file:   requirements.txt
```

> ✅ 注意看：这里 **没有** `.env` 文件，说明 `.gitignore` 生效了，你的 API Key 不会被上传。

### 第 3 步：提交（创建一个存档点）

```bash
git commit -m "初始提交：RAG 代码问答系统"
```

`-m` 后面引号里的是「提交说明」，写清楚这次改了什么。这是你项目的第一个版本快照。

### 第 4 步：关联远程仓库

把本地仓库和刚才在 GitHub 上创建的仓库关联起来：

```bash
git remote add origin https://github.com/你的用户名/csharp-rag-assistant.git
```

> 把地址替换成你自己的。

### 第 5 步：推送到 GitHub！

```bash
git branch -M main
git push -u origin main
```

第一行把默认分支重命名为 `main`（GitHub 的惯例），第二行把代码推上去。

**首次推送时**，Git 会弹窗让你登录 GitHub：
- 如果弹出浏览器登录页面，直接登录授权即可
- 如果弹出要求输入用户名/密码，**密码栏不能用 GitHub 登录密码**，需要用 Personal Access Token（见下面的说明）

### 第 6 步：验证

打开 `https://github.com/你的用户名/csharp-rag-assistant`，刷新页面，你应该能看到所有文件都在上面了。

🎉 **恭喜，你的第一个 GitHub 项目上传成功！**

---

## 三、日常使用：修改代码后如何更新

以后每次改了代码想同步到 GitHub，只需三条命令：

```bash
# 1. 添加所有改动
git add .

# 2. 提交，写清楚改了什么
git commit -m "修复: 解决xxx问题"

# 3. 推送到 GitHub
git push
```

> 第一次推送后，以后 `git push` 不需要再加 `-u origin main` 了。

### 提交说明的写法建议

好的提交说明能让你以后回顾时知道每次改了什么：

```bash
git commit -m "feat: 添加对 Java 文件的支持"
git commit -m "fix: 修复向量缓存加载失败的问题"
git commit -m "docs: 更新 README 添加使用示例"
git commit -m "refactor: 重构 Embedding 调用逻辑"
```

---

## 四、如果 GitHub 要求 Token 认证

GitHub 已经不支持用账号密码推送代码了，需要用 **Personal Access Token（PAT）**：

1. 登录 GitHub → 点击右上角头像 → **Settings**
2. 左侧最底部 → **Developer settings** → **Personal access tokens** → **Tokens (classic)**
3. 点击 **Generate new token (classic)**
4. 填写：
   - **Note：** 随便写，比如 `my-pc`
   - **Expiration：** 选个过期时间（比如 90 天）
   - **Scopes：** 勾选 `repo`（仓库完整权限）
5. 点 **Generate token**，**立即复制保存**（只显示一次！）

之后 `git push` 要求输入密码时，粘贴这个 Token 就行。

> 💡 **推荐更方便的方式：** 用 Git Credential Manager，它会自动保存你的登录状态。
> Git for Windows 安装时自带了，首次登录后就不用再输了。

---

## 五、常用 Git 命令速查

| 命令 | 作用 | 什么时候用 |
|---|---|---|
| `git init` | 初始化仓库 | 新项目第一次用 |
| `git add .` | 添加所有改动到暂存区 | 每次提交前 |
| `git add 文件名` | 只添加指定文件 | 只想提交部分文件时 |
| `git status` | 查看当前状态 | 随时，看看有什么改动 |
| `git commit -m "说明"` | 提交一个版本 | 完成一个功能/修复后 |
| `git push` | 推送到 GitHub | 想同步到远程时 |
| `git pull` | 从 GitHub 拉取最新代码 | 多设备协作时 |
| `git log --oneline` | 查看提交历史 | 看看项目经历了啥 |
| `git diff` | 查看具体改了什么 | 提交前确认改动 |

---

## 六、安全提醒

上传到 GitHub 前，请务必检查：

```bash
# 搜索是否有敏感信息
git diff --cached | grep -i "api_key\|password\|secret\|token"
```

确保 `.gitignore` 包含：
- `.env`（API Key 在这里）
- `data/` 下的 JSON 数据文件
- `__pycache__/`

如果不小心把 API Key 提交上去了：
1. **立即** 去火山方舟控制台禁用/删除那个 API Key
2. 创建一个新的 API Key
3. 仅从最新提交删除文件是不够的（Git 历史里还有），需要用 `git filter-branch` 清理历史，或者删掉仓库重建

**预防大于补救，养成好习惯：永远不要在代码里硬编码密钥。**
