import os
import re
import sys
from openai import OpenAI

# 配置路径
PRD_PATH = r"D:\Project\ATEdev\SE_main\dataset\FSD-bench\dataset\website"
OUTPUT_BASE = r"D:\Project\ATEdev\SE_main\project_baseline"

# 从命令行获取模型名称
# model_name = "gpt-5-mini"  # 默认模型

# 初始化 OpenAI 兼容客户端
client = OpenAI(
    base_url="https://api.chatanywhere.tech",
    api_key="sk-QR6xSQNpbEeubnvgMVpN34vwId51Mj7FoL97PE0pQSNUJS1b"
)

# 获取前 10 个 markdown 文件
md_files = [f for f in os.listdir(PRD_PATH) if f.endswith('.md')][:10]

# 正则表达式匹配文件内容：```path/to/file ... ```
file_pattern = re.compile(r'```(\S+)\n(.*?)\n```', re.DOTALL)

for model_name in ["gpt-5-mini","gemini-2.5-flash-nothinking"]:
    for md_file in md_files:
        md_path = os.path.join(PRD_PATH, md_file)

        # 读取 PRD 内容
        with open(md_path, 'r', encoding='utf-8') as f:
            prd_content = f.read()

        # 构建 prompt
        prompt = f"""你是一个代码生成助手。请根据以下 PRD 文档生成完整的python website项目代码。

    要求：
    1. 生成多个文件，每个文件用代码块包裹
    2. 代码块第一行是相对路径，例如：```src/main.py
    3. 只输出代码文件，不要其他解释
    4. 你需要预先生成几个测试用户数据，保存在对应数据中，方便后续测试。
    5. 不要对密码进行加密等操作，不需要

    PRD 文档内容：
    {prd_content}
    """

        # 调用模型生成代码
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": prompt}]
        )

        generated_code = response.choices[0].message.content

        # 创建模型输出目录
        output_dir = os.path.join(OUTPUT_BASE, model_name, md_file.replace('.md', ''))
        os.makedirs(output_dir, exist_ok=True)

        # 正则提取文件并保存
        matches = file_pattern.findall(generated_code)
        for file_path, file_content in matches:
            full_path = os.path.join(output_dir, file_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(file_content)

        print(f"Processed {md_file} -> {output_dir}")

print("All done!")