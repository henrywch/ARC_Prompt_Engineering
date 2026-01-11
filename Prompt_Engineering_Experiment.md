# 背景

在人工智能快速发展的浪潮中,大语言模型(LLM)已成为推动技术变革的核心力量。LLM不仅在自然语言处理任务上取得了SOTA表现,其强大的上下文学习(In-context Learning)和零/少样本(Zero/Few-shot)学习能力也为解决复杂的逻辑推理问题开辟了新的途径。提示词工程(PromptEngineering)作为驾驭LLM能力的关键技术,已从简单的问答交互演变为一门涉及指令设计、示例组织、思维链(Chain-of-Thought)引导和任务分解的专业学科。通过精心设计的提示词, 我们能引导 LLM 挖掘数据背后的深层逻辑,完成传统编程范式难以解决的抽象任务。

![img](https://fudan-nlp.feishu.cn/space/api/box/stream/download/asynccode/?code=NzdiODI1NGY1MDgwZjVjNGQ0OGQ3Njk3Mjg0MjdmZjNfMllzZDF0WG50UVc5MTExWHcxR2VTSkJySXByOHVRWHNfVG9rZW46WjM1bmIyTzZ2b3FRSEZ4OENrY2M3cFN2bm5lXzE3Njc3NjcxODk6MTc2Nzc3MDc4OV9WNA)

⼀个ARC-AGI评测基准的⽰例

**抽象与推理语料库(Abstraction and Reasoning Corpus, ARC)** 是一个广受关注的AGI评测基准。它旨在衡量智能系统(包括人类和AI)的“流体智力”, 即在面对全新问题时, 仅通过少量示例 (Few-shot Examples)快速学习、抽象出背后规则并解决问题的能力。ARC任务通常表现为一系列输入-输出网格(grid)变换, 要求解题者找出隐藏的变换逻辑。由于其高度的抽象性和对泛化能力的极致要求, ARC至今仍是AI领域的一大挑战。

本项目聚焦于利用提示词工程(Prompt Engineering)使大语言模型解决ARC逻辑推理任务。会提供一个验证集文件 `val.jsonl` ，该文件中每行代表一个独立的ARC任务。每个任务包含:

1. 训练样本 (Train Examples): 几组 (通常为2-3组) “输入网格 (input)” 到 “输出网格 (output)” 的变换示例, 用于展示该任务隐藏的抽象规则。
2. 测试样本 (Test Example): 一个 “输入网格 (input)” ,  考生需要引导LLM基于从训练样本中学到的规则, 推理出这个测试输入对应的 “输出网格 (output)”。

`val.jsonl` 中,每一条数据的字段说明:

```JSON
{"train": [ //  训练样本列表，⽤于展⽰变换规则  
   {
     "input": [  //  训练样本 1 的输⼊⽹格  ( ⼆维数组 ) 
        [5, 0, 0, 0], 
        [0, 5, 0, 0], 
        [6, 0, 5, 0], 
        [6, 0, 4, 5]
     ], 
     "output": [   //  训练样本 1 的输出⽹格  ( ⼆维数组 ) 
        [5, 0, 6, 6], 
        [0, 5, 0, 0], 
        [0, 0, 5, 4], 
        [0, 0, 0, 5]
     ]
   }, 
   {
     "input": [  //  训练样本 2 的输⼊⽹格  
        [5, 0, 0], 
        [3, 5, 0], 
        [0, 0, 5]
     ], 
     "output": [  //  训练样本 2 的输出⽹格  
        [5, 3, 0], 
        [0, 5, 0], 
        [0, 0, 5]
      ]
    }, 
 "test": [   //  测试样本列表（本次任务中固定只有⼀个） 
  {
    "input": [  //  需要预测的测试输⼊⽹格 
       [5, 0, 0, 0, 0, 0], 
       [0, 5, 0, 0, 0, 0], 
       [3, 3, 5, 0, 0, 0], 
       [0, 0, 0, 5, 0, 0], 
       [2, 0, 8, 8, 5, 0], 
       [2, 0, 6, 0, 0, 5]
    ], 
    "output": [   //  对应的正确答案，期望模型输出的东西
       [5, 0, 3, 0, 2, 2], 
       [0, 5, 3, 0, 0, 0], 
       [0, 0, 5, 0, 8, 6], 
       [0, 0, 0, 5, 8, 0], 
       [0, 0, 0, 0, 5, 0], 
       [0, 0, 0, 0, 0, 5]
    ]
 }
]}
```

评价模型推理性能的指标为准确率(Accuracy),即 **完全匹配(Exact Match)** 的比例。具体来说,给定一个模型预测的输出网格 P (一个二维列表) 和真实的答案网格 G (一个二维列表), 我们按如下方式计算“完全匹配”:

- 对于所有 (i, j), P 和 G 中的每一个对应元素必须完全相等 (P[i][j] == G[i][j])。只有满足上述条件时,才记为一次“完全匹配”, 得分为1, 否则得分为0。

# 提供的文件

This content is only supported in a Feishu Docs

`templete.py` -> 包含 `construct_prompt` 和 `parse_output` 函数的模板

`test_prompt.py` -> 本地评测脚本的模板

`val.json` -> 包含 30 条 ARC 问题的测试集

`val_hard.json` -> 包含 120 条更难的 ARC 问题的测试集

# 项目目标

本课程的期末考试已经要求大家实现两个核心函数：

- `construct_prompt(d)`: 根据一个 ARC 任务构造发给大模型的 message 列表（prompt）
- `parse_output(text)`: 从大模型生成的文本里解析出预测的网格

本项目在此基础上，要求进行进一步的研究：系统地设计、比较不同提示策略，分析它们为何有效 / 无效，形成一个小型的**提示词工程 + 逻辑推理**实证项目。

在本项目中，你需要达到以下目标：

1. **实现一个稳定可用的 ARC 推理系统**
   1. 正确实现 `construct_prompt` 与 `parse_output`，在公开验证集 `val.jsonl` 上能跑通完整评测流程（准确率 Accuracy）。
2. **系统性尝试至少 5 种提示词策略，并量化比较不同策略的性能**
   1. 在相同模型、相似采样参数下，对比各策略的 Exact Match 准确率，并分析差异原因。
3. **撰写一份 6-8 页的项目报告（小论文格式）**
   1. 清晰记录你的设计思路、实验过程、结果与反思。

# 任务拆解

### Part A：基线系统搭建（Baseline）

1. **理解数据格式与评测方式**
   1. 熟悉 `val.jsonl` 中每条数据的结构：`train` / `test` / `input` / `output` 等。
   2. 理解“完全匹配（Exact Match）”的定义：两张网格所有位置元素逐一相等才算对。
2. **跑通一个最简单的 prompt 策略**
   1. 例如：
      - system: “你是一个 AI”
      - user: “根据上面规律，给出输入，返回一个结果”
   2. 要求：
      - 能在几十个随机任务上跑通，不 crash
      - `parse_output` 能从模型回答里可靠抽取出 `[[...],[...],...]` 形式的整数数组
3. **写一个本地评测脚本** **`test_prompy.py`**
   1. 读取 `val.jsonl`；
   2. 对其中每个任务：
      - 调 `construct_prompt(d)` 得到 messages
      - 调用你选择的大模型 API
      - 用 `parse_output` 得到预测网格
      - 与 ground truth 比较，统计准确率

> 这一部分完成后，你就拥有一个“能跑但准确率不高” 的 ARC 解题器，作为后续对比的基线。

### Part B：提示词工程探索

要求设计并系统测试 **至少5类不同的提示策略**（可以是多个策略的组合），可以从以下方向自由选择和组合：

https://www.promptingguide.ai/zh

**实验要求：**

- 至少选 5 种策略，分别在 `val.jsonl` 上运行，记录：
  - 总体准确率
  - 每类任务大致表现（可以挑一些典型任务作案例分析）
  - 错误类型（例如：解析失败/看错规律/输出尺寸不对等）

最终能在`val.jsonl`上，达到 **70%** **60% 以上**的准确率 （只需要最好的一种策略达到即可）

- **对于** **`val.jsonl`** **的测试，要求统一使用DeepSeek-V3.2非思考模式模型(使用官方****api****测试,即https://api-****docs.deepseek.com/zh-cn/model=****"deepseek-chat") , temperature=1.0, max_tokens=8k, 其他参数均按照官方文档的默认值。或者也允许通过openrouter免费调用Nex-N1** **https://openrouter.ai/nex-agi/deepseek-v3.1-nex-n1:free/api****，temperature=1.0, max_tokens=8k-16k。**

除此之外我们还提供一个更大/更难的数据集 `val_hard.json`，格式和`val.jsonl`相同但是包含更多更难的题目，作为额外加分的项目，不限制使用的模型类型，鼓励同学们进行挑战

> 评价模型推理性能的指标为准确率 (Accuracy), 即 **完全匹配(Exact Match)** 的比例。具体来说, 给定一个模型预测的输出网格 P (一个二维列表) 和真实的答案网格 G (一个二维列表), 我们按如下方式计算“完全匹配”:
>
> - 对于所有 (i, j), P 和 G 中的每一个对应元素必须完全相等 (P[i][j] == G[i][j])。只有满足上述条件时,才记为一次“完全匹配”, 得分为1, 否则得分为0。

### Part C：错误案例与可视化分析

从你实验中挑出：

- 2–3 个**模型表现好的任务**，分析它是如何遵循你设计的 prompt 逻辑成功解题的
- 2–3 个**模型表现差的任务**，分析失败原因

可以考虑把这些 grid 用简单的可视化方式画在报告里（比如用颜色块 / 表格），帮助说明

# 提交内容

**代码文件（若干个 .py 文件）**

- 至少包含：
  - `template.py`：实现 `construct_prompt` 和 `parse_output`
  - 主运行脚本`test_prompy.py`，用于在 `val.jsonl` 上评测不同策略。
- 要求：
  - 代码整体结构清晰，有适当注释
  - 可以一键运行得到各策略在验证集上的准确率统计

**项目报告 - 论文（PDF，5-8 页，尽量使用英文）**

建议结构：

1. 引言（Introduction）
   1. 简要介绍 ARC、提示词工程的背景和本项目目标
2. 方法（Methods）
   1. 描述你的 baseline 系统和各类 prompt 策略设计（含动机与细节）
3. 实验（Experiments）
   1. 说明数据划分、模型与参数设置、评测指标
   2. 用表格或图展示不同策略的整体表现
4. 结果与分析（Results & Analysis）
   1. 包含你的准确率结果
   2. 对比不同策略的优缺点
   3. 展示一些典型成功 / 失败案例的深入分析
5. 讨论与展望（Discussion & Future Work）
   1. 总结你对“提示词工程 + 抽象推理”的个人理解
   2. 提出未来可以改进或扩展的方向
6. 参考文献（References）

# 评分标准

1. **系统功能与正确性（40%）**
   1. ARC 评测流程能跑通
   2. `parse_output` 对各种输出情况有一定鲁棒性
2. **项目论文 （60%）**
   1. **提示词设计与实验探索（20%）**
      - 至少 5 种有实质区别的 prompt 策略
      - 有系统的实验与对比
      - 在 `val.jsonl` 取得至少 70% 60% 的成功率 (只要一种策略达到即可)
   2. **分析深度与报告质量（40%）**
      - 是否对结果做了认真的解释与反思，而不是仅堆字数
      - 报告结构清晰，表达准确，有图表和案例支撑观点
3. **额外加分（2%/4%，可以用于抵消之前三个条目中的扣分）**
   1. 在 `val_hard.json` 上取得 60% 50%  以上的成功率给2%，75% 65% 以上给 4%

# 参考信息

[Prompt Engineering Guide](https://www.promptingguide.ai/zh)

[ARC Prize](https://arcprize.org/)

[DeepSeek API](https://api-docs.deepseek.com/zh-cn/)

[OpenAI API](https://platform.openai.com/docs/overview)

[Qwen API](https://modelstudio.console.alibabacloud.com/?tab=doc#/doc/?type=model&url=2840915)