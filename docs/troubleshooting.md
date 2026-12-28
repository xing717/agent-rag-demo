# 问题与解决记录

## 2026-12-26 第3天：文本切分时报 IndexError

### 现象
运行 `rag/splitter.py` 时出现：

    IndexError: list index out of range

报错位置：

    print("第一段:", chunks[0][:200])

### 原因
`data/refund_policy.md` 当时未保存/内容为空，读取到的文本长度为 0，`split_text()` 返回空列表 `[]`，再访问 `chunks[0]` 就越界了。

### 排查过程
1. 查看报错行：`chunks[0]` 说明 `chunks` 为空。
2. 检查 `data/refund_policy.md` 是否已输入内容并按 `Ctrl+S` 保存。
3. 检查文件扩展名是否为 `.md`，避免出现 `.md.txt`。
4. 在脚本里增加 `读取到的文本长度` 打印，确认输入文本是否为空。

### 解决
1. 保存 `data/refund_policy.md`，确认内容写入。
2. 在 `split_text()` 中增加空文本保护：

    if not text or not text.strip():
        return []

3. 在 `__main__` 中先打印读取长度，并对空结果给出警告，避免直接索引越界。

### 结果
重新运行后输出：

    读取到的文本长度: 113
    chunks: 1
    第一段: # 退款政策 ...

### 复盘
- 先确认输入数据是否有效，再排查函数逻辑。
- 对空输入做防御式处理，避免边界条件导致程序崩溃。
- 这类“输入为空/未保存导致索引越界”的问题可以写进面试项目排错案例。



## 2026-12-27 第4天：Anaconda 环境污染导致 ChromaDB 写入阶段静默崩溃

### 现象
运行 `rag.embed` 时，打印到 `[5/6] 开始写入 ChromaDB...` 后进程直接退出，没有 Python 异常，退出码 `-1073741819`（0xC0000005 内存访问冲突）。
后续甚至 `import chromadb` 也会直接无输出退出。

### 排查过程
1. 修改集合名为 `kb_docs`，排除 ChromaDB 集合名长度限制问题。
2. 用 `python -X faulthandler` 捕获到崩溃发生在导入 `onnxruntime` 阶段。
3. 调用栈中出现 `D:\anaconda\Lib\importlib\__init__.py`。
4. 检查 `.venv/pyvenv.cfg`，发现：
   - `home = D:\anaconda`
   - `executable = D:\anaconda\python.exe`
   说明虚拟环境实际基于 Anaconda Python 创建，DLL 搜索路径混入 Anaconda。
5. 通过 `py -0p` 找到独立安装的官方 Python：`D:\python\python.exe`。

### 解决
1. 从当前终端 PATH 移除 Anaconda 相关路径。
2. 删除旧 `.venv` 和旧 `chroma_db`。
3. 用 `D:\python\python.exe -m venv .venv` 重建独立虚拟环境。
4. 重新安装依赖，并固定版本。
5. 在 `rag/embed.py` 中显式传入 `SentenceTransformerEmbeddingFunction`，设置 `KMP_DUPLICATE_LIB_OK=TRUE`。
6. 重新执行 `rag.embed --chunk-size 500 --overlap 80 --reset`。

### 结果
成功入库并输出：

    已入库 faq.md: 1 chunks
    已入库 refund_policy.md: 1 chunks
    已入库 shipping.md: 1 chunks
    [4/5] 入库完成，共 3 chunks

查询验证：`count= 3`。

### 复盘
- Windows 下虚拟环境必须检查 `pyvenv.cfg`，避免基于 Anaconda 创建造成原生 DLL 冲突。
- 静默崩溃可用 `python -X faulthandler` 快速抓调用栈。
- 显式指定 EmbeddingFunction 比依赖库默认路径更可控。

## 2026-12-27 第13—14天：本机未安装 Docker Desktop

### 现象
执行 `docker --version`、`docker compose version` 提示命令不存在。

### 处理
- 先完成 `Dockerfile`、`.dockerignore`、`docker-compose.yml` 配置并提交，保留容器化方案；
- 本地已通过 `uvicorn` 启动并验证 `/health`、`/query` 接口正常；
- Docker 实际构建待安装 Docker Desktop（需 WSL2）后进行，不作为当前项目主链路阻塞项。

### 复盘
工程配置可以与本地运行解耦：先保证服务在本地可运行，再补齐容器化文件；环境安装耗时较长时优先推进核心功能。