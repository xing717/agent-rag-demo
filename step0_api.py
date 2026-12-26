import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # 从 .env 读取密钥和地址，避免写死在代码里

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
    timeout=30,  # 超时兜底，避免请求卡死
)


def chat(prompt: str):
    t0 = time.time()
    try:
        resp = client.chat.completions.create(
            model=os.getenv("MODEL_NAME"),
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,  # 低温度，输出更稳定
        )
        print("回答:", resp.choices[0].message.content)
        print("耗时:", round(time.time() - t0, 2), "s")
        print("tokens:", resp.usage)  # 后面算成本会用到
    except Exception as e:
        print("调用失败:", e)


if __name__ == "__main__":
    chat("用三句话解释什么是RAG")