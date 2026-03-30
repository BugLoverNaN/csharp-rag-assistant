# -*- coding: utf-8 -*-
"""
RAG 代码问答系统
================
基于火山引擎 Ark 大模型 + 多模态 Embedding，对 C# 代码库进行语义检索并回答问题。

使用前请先运行 preprocess_code.py 生成预处理数据。
"""
import os
import json
import time
import hashlib
import argparse
import numpy as np
from dotenv import load_dotenv
from volcenginesdkarkruntime import Ark

# =============================================================================
# 从 .env 文件或环境变量中读取配置
# =============================================================================
load_dotenv()

API_KEY         = os.getenv("ARK_API_KEY", "")
LLM_MODEL       = os.getenv("ARK_LLM_MODEL", "")
EMBEDDING_MODEL = os.getenv("ARK_EMBEDDING_MODEL", "")
BASE_URL        = os.getenv("ARK_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")

# 默认文件路径（相对于项目根目录）
DEFAULT_DATA_DIR        = os.path.join(os.path.dirname(__file__), "data")
DEFAULT_PREPROCESSED    = os.path.join(DEFAULT_DATA_DIR, "preprocessed_code.json")
DEFAULT_CACHE           = os.path.join(DEFAULT_DATA_DIR, "rag_vector_cache.json")

TOP_K = 3  # 检索时返回最相似的前 K 个代码块
SYSTEM_PROMPT = (
    "You are a professional C# code assistant. "
    "Answer questions based on provided code snippets accurately."
)


# =============================================================================
# 向量存储（基于 NumPy 的余弦相似度检索）
# =============================================================================
class NumpyVectorStore:
    """
    简易向量数据库：
    把所有向量归一化后，用矩阵乘法一次性计算余弦相似度，取 Top-K。
    """

    def __init__(self):
        self.texts  = []    # 每个代码块的完整上下文文本
        self.labels = []    # 每个代码块的名称标签
        self.normed = None  # 归一化后的向量矩阵 (N, dim)

    def build(self, texts, embeddings, labels=None):
        """用文本列表和对应的向量列表构建索引"""
        self.texts  = texts
        self.labels = labels or [""] * len(texts)
        if len(embeddings) == 0:
            return
        vecs = np.array(embeddings, dtype=np.float32)
        if vecs.ndim == 1:
            vecs = vecs.reshape(1, -1)
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        self.normed = vecs / np.maximum(norms, 1e-10)

    def search(self, q_emb, top_k=3):
        """输入查询向量，返回最相似的 top_k 个 (文本, 相似度, 标签)"""
        if self.normed is None:
            return []
        q = np.array(q_emb, dtype=np.float32)
        q_norm = q / (np.linalg.norm(q) + 1e-10)
        sims = self.normed @ q_norm
        actual_k = min(top_k, len(sims))
        idxs = np.argsort(sims)[::-1][:actual_k]
        return [(self.texts[i], float(sims[i]), self.labels[i]) for i in idxs]


# =============================================================================
# 调用火山引擎多模态 Embedding 接口
# =============================================================================
def get_embedding(client, model, text):
    """
    调用 multimodal_embeddings 接口获取文本向量。

    返回值: list[float]  —— 文本的向量表示

    注意:
      resp.data 返回的是单个 MultimodalEmbedding 对象（非列表），
      因此直接用 resp.data.embedding 获取向量。
    """
    # 截断到 800 字符，避免超长文本报错
    safe_text = text.encode("utf-8", errors="ignore").decode("utf-8")[:800]

    resp = client.multimodal_embeddings.create(
        model=model,
        input=[{"type": "text", "text": safe_text}],
    )

    # 如果需要调试返回结构，取消下面的注释
    # print("resp.data 类型:", type(resp.data))
    # print("resp.data 字段:", resp.data.__dict__)

    return resp.data.embedding


# =============================================================================
# 主程序
# =============================================================================
def main():
    # ----- 命令行参数 -----
    parser = argparse.ArgumentParser(description="RAG 代码问答系统")
    parser.add_argument(
        "--data", default=DEFAULT_PREPROCESSED,
        help="预处理数据文件路径 (默认: data/preprocessed_code.json)",
    )
    parser.add_argument(
        "--cache", default=DEFAULT_CACHE,
        help="向量缓存文件路径 (默认: data/rag_vector_cache.json)",
    )
    parser.add_argument(
        "--top-k", type=int, default=TOP_K,
        help="检索返回的代码块数量 (默认: 3)",
    )
    parser.add_argument(
        "--no-cache", action="store_true",
        help="强制重新计算向量，忽略缓存",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  🚀 RAG 代码问答系统")
    print("=" * 60)

    # ----- 校验配置 -----
    if not API_KEY:
        print("❌ 未设置 ARK_API_KEY，请在 .env 文件中配置")
        return
    if not LLM_MODEL or not EMBEDDING_MODEL:
        print("❌ 未设置模型端点，请在 .env 文件中配置 ARK_LLM_MODEL 和 ARK_EMBEDDING_MODEL")
        return

    # ----- 处理缓存 -----
    if args.no_cache and os.path.exists(args.cache):
        os.remove(args.cache)
        print("🗑️ 已清理旧缓存")

    # ----- 初始化客户端 -----
    client = Ark(api_key=API_KEY, base_url=BASE_URL)
    print("✅ 客户端初始化成功")

    # ----- 加载预处理数据 -----
    if not os.path.exists(args.data):
        print(f"❌ 找不到预处理数据: {args.data}")
        print("   请先运行: python preprocess_code.py <你的C#文件或目录>")
        return

    with open(args.data, "r", encoding="utf-8") as f:
        data = json.load(f)
    blocks = data.get("blocks", [])
    print(f"📦 加载代码块：{len(blocks)} 个")

    # ----- 准备文本 -----
    # embed_texts:   用于生成向量（较短，仅文档描述）
    # context_texts: 用于拼接到 LLM prompt（包含完整代码）
    embed_texts   = [b.get("doc_text", "code") for b in blocks]
    context_texts = []
    for b in blocks:
        ctx = b.get("doc_text", "")
        if b.get("raw_code"):
            ctx += "\nCode:\n" + b["raw_code"]
        context_texts.append(ctx)
    labels = [b.get("name", "chunk") for b in blocks]

    # ----- 构建向量索引 -----
    store = NumpyVectorStore()
    source_hash = hashlib.md5(
        json.dumps(data, sort_keys=True).encode()
    ).hexdigest()[:6]

    # 尝试加载缓存
    cache_loaded = False
    if os.path.exists(args.cache):
        try:
            with open(args.cache, "r", encoding="utf-8") as cf:
                cache = json.load(cf)
            if cache.get("hash") == source_hash:
                store.build(context_texts, cache["vectors"], labels)
                print("⚡ 已从缓存加载向量")
                cache_loaded = True
        except Exception:
            pass

    # 缓存未命中，重新计算
    if not cache_loaded:
        print("🔢 正在计算向量...")
        embs = []
        for i, text in enumerate(embed_texts):
            vec = get_embedding(client, EMBEDDING_MODEL, text)
            embs.append(vec)
            print(f"   ✅ {i + 1}/{len(embed_texts)}")
            time.sleep(0.2)  # 避免触发限流

        store.build(context_texts, embs, labels)

        # 保存缓存
        os.makedirs(os.path.dirname(args.cache), exist_ok=True)
        with open(args.cache, "w", encoding="utf-8") as cf:
            json.dump({"hash": source_hash, "vectors": embs}, cf, ensure_ascii=True)
        print("💾 向量缓存已保存")

    # ----- 交互式问答 -----
    print("\n✅ 系统就绪！输入问题开始提问，输入 exit 退出\n")
    while True:
        q = input("👉 问题：").strip()
        if q.lower() in ("exit", "quit"):
            print("👋 再见！")
            break
        if not q:
            continue

        try:
            # 1. 把问题转成向量
            q_vec = get_embedding(client, EMBEDDING_MODEL, q)

            # 2. 检索最相似的代码块
            results = store.search(q_vec, args.top_k)
            context = ""
            for i, (txt, score, lbl) in enumerate(results):
                print(f"   [{i + 1}] 匹配度：{score:.2f} | {lbl}")
                context += f"\n{txt}\n"

            # 3. 将检索结果 + 问题发给 LLM，流式输出回答
            print("\n🤖 回答：")
            stream = client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user",   "content": f"Reference:\n{context}\nQuestion: {q}"},
                ],
                stream=True,
            )
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    print(chunk.choices[0].delta.content, end="")
            print("\n")

        except Exception as e:
            print(f"❌ 处理失败：{e}")
            continue


if __name__ == "__main__":
    main()
