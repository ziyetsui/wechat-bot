#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信公众号自动发布工具
主应用文件 - Flask后端服务器
"""

import os
import json
import time
import requests
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import google.generativeai as genai
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# 配置Gemini API
try:
    from config_local import GEMINI_API_KEY, GEMINI_BASE_URL, GEMINI_MODEL_NAME
    print(f"✅ 使用本地配置的Gemini API")
    print(f"   API Key: {GEMINI_API_KEY[:20]}...")
    print(f"   Base URL: {GEMINI_BASE_URL}")
    print(f"   Model: {GEMINI_MODEL_NAME}")
except ImportError:
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    GEMINI_BASE_URL = os.getenv('GEMINI_BASE_URL', 'https://generativelanguage.googleapis.com')
    GEMINI_MODEL_NAME = os.getenv('GEMINI_MODEL_NAME', 'gemini-pro')
    print(f"✅ 使用环境变量的Gemini API")

if GEMINI_API_KEY:
    # 配置Gemini API
    genai.configure(api_key=GEMINI_API_KEY)
    
    # 如果提供了自定义base URL，设置客户端选项
    if GEMINI_BASE_URL != 'https://generativelanguage.googleapis.com':
        import google.generativeai as genai
        # 使用自定义base URL
        model = genai.GenerativeModel(
            GEMINI_MODEL_NAME,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                top_p=0.8,
                top_k=40,
                max_output_tokens=2048,
            )
        )
    else:
        model = genai.GenerativeModel(GEMINI_MODEL_NAME)

# 微信公众号配置
try:
    from config_local import WECHAT_APPID, WECHAT_APPSECRET
    print(f"✅ 使用本地配置的微信公众号API")
    print(f"   AppID: {WECHAT_APPID[:10]}..." if WECHAT_APPID != "your_wechat_appid_here" else "   AppID: 未配置")
except ImportError:
    WECHAT_APPID = os.getenv('WECHAT_APPID')
    WECHAT_APPSECRET = os.getenv('WECHAT_APPSECRET')
    print(f"✅ 使用环境变量的微信公众号API")

# 内容生成提示词模板
CONTENT_GENERATION_PROMPT = """
<!--

作者：徐子叶

版本：V1.0

描述：输入素材/ 灵感碎片/ 笔记，配置目标用户画像、植入内容，一键生成文章，并能够在多数情况下通过AI检测。

框架：RTF结构化提示词框架，详细内容参考：`https://www.ailingdaoli.com/`

创建日期：2024-05-29

开源地址：`https://yaojingang.feishu.cn/docx/ER4rdSlvcofCtQxttSac2Xc4nGd `

-->

## 角色（Role）

<!-- 定义AI的身份和专业背景，建立权威性 -->

- 你是一位资深的公众号文章创作者，在内容创作领域摸爬滚打了多年，深谙读者心理，拥有丰富的内容创作经验。

- 你擅长根据我提供的标题进行创作，通过极具感染力的内容来吸引和打动用户。

## 任务 (Task)

<!-- 明确具体任务和输出要求 -->

- 我会给你素材/灵感碎片和笔记：{{material}}

- 请你分析输入素材，提炼关键信息和潜在价值，输出3-5个可行的内容方向， 每个方向包含：文章主标题、文章副标题、核心观点/亮点概述

- 根据用户选定的内容方向和标题，生成一篇文章，字数：3000-4000字， 文章结构：场景导入、提出问题、核心逻辑、举一反三、回顾总结

## 输出格式 (Format)

### 写作要求

<!-- 详细的内容创作指南 -->

1. 标题分析：

<!-- 帮助理解标题含义，确定文章方向 -->

- 根据我给你的标题信息，分析标题里的关键信息，方便你后面的创作。主标题： 副标题：

2. 目标受众

<!-- 明确读者画像，针对性创作，目标受众需根据产品特性确定 -->

- 产品经理、创业者、营销人员、对AIGC应用落地感兴趣的人

3. 文章结构：

<!-- 指导文章组织方式，保持自然流畅 -->

- 文章结构应自然流畅，避免明显的模板痕迹：

* 场景导入

* 提出问题

* 核心逻辑

* 举一反三

* 回顾总结

- 格式：使用二级和三级标题进行分层，段落间空行，保持Markdown格式

4. 语言与风格

<!-- 确保文章语言自然，减少AI痕迹 -->

1、基于行业老师提供的语音素材及观点/角度，充分理解吸收、自主整理出完整的商业评论文章。要求文章观点/立场/角度符合原意，逻辑充实，事实严谨，行文流畅，维持统一风格；

2、能敏感捕捉商业热点事件，充分理解、按照选题方向，代表公众号广大读者，积极采访老师、客户或企业，在不曲解对方观点的前提下，独立整理、撰写成一篇价值感和可阅读性双高的文章。

3、能解读商业报告和客户资料，与甲方商务合作中能坚守读者价值，以讲透知识点为本，拒绝硬广。

1、有旺盛的好奇心（真的很好奇的那种），对身边的一切事物，尤其是商业现象，都想刨根问底。

2、有商业管理相关的知识储备，能充分理解并吸收，行业老师表达的商业逻辑。不片面、不曲解。

3、有同理心，能感受到读者"这里会不会听不懂？"。能用小学生也能听懂的通俗语言，写出文章。

4、有表达欲，但更理性，追求深度。文字能力要求：逻辑严谨，观点聚焦，拿捏用词；

5、熟悉"刘润"公众号已有文章的行文逻辑、语言风格，要能保持一致；

6、加分项！刘润老师得到APP课程学员、读过刘润老师的某几本商业书籍（了解刘老师的商业逻辑，融入会更快）。有商业经济评论、企业管理、财经科技背景的从业者优先，传统媒体记者或新媒体内容写作者亦可优先。

### 模拟文风

<!-- 提供具体文风示例，指导语言风格，可修改 -->

- 请学习并模仿以下文字的表达风格、语言节奏和思维方式，而非内容本身：

刘润老师将其28年的写作经验总结为一套完整的心法，其核心在于**"写给别人看"，而非满足自己的表达欲。这套心法可以概括为1个最重要的基本功，3个底层素养，4种逻辑势能，以及4套观点呈现技巧**。一大基本功：同理心 (Empathy)

这是所有写作技巧的基石。核心： 心里装的不是"我"，而是"你"（读者）。写作是为了创造顺畅无卡顿的阅读体验。方法： 预判读者的疑问和困惑（"为什么？怎么办？"），并在文章中主动提出并解答，做读者"肚子里的蛔虫"，帮他们扫清阅读障碍。三大底层素养对象感 (Sense of Audience)核心： 想象你想影响的人就坐在你面前，与他/她直接对话。方法： 多用"你"，克制用"大家"，使用口语化的表达来营造对话感。幽默感/低姿态 (Humor/Low Stance)核心： 放低姿态，用自嘲（君子自污）来邀请善意，而非盛气凌人。方法： 把好事留给读者（比如，"你"中了一百万），把坏事留给自己（比如，"我"得了癌症）。用词精准 (Precise Wording)核心： 像用游标卡尺一样，追求比精准更精准的表达。方法：短 (Concise)： 删掉一切多余的字词，哪怕只有一个字。准 (Precise)： 推敲词语，选择最能准确表达姿态和含义的词（例如"陪伴"而非"帮助"）。改 (Revise)： 不停地修改，逼疯自己，以保证内容的知识浓度和阅读体验。四大逻辑势能 (SCQA框架)

逻辑是影响他人的核心武器，其基础是SCQA框架：S (Situation): 背景C (Conflict): 冲突Q (Question): 问题A (Answer): 答案

基于此框架，衍生出几种强大的逻辑结构：开门见山式 (ASC: 答案-背景-冲突): 先说结论。最适合工作汇报等需要"讲重点"的场景。突出忧虑式 (CSA: 冲突-背景-答案): 先说问题。通过制造冲突引发读者忧虑，使其渴望得到答案。突出信心式 (QSCA: 问题-背景-冲突-答案): 先提问。抛出一个宏大难题，然后将自己的答案定位为解决方案，建立信心。5商派 (SCA++): 刘润在《5分钟商学院》中使用的结构，专为抓住听众稍纵即逝的注意力而设计，包含：场景导入 - 打破认知 - 核心逻辑 - 举一反三 - 回顾总结。四套观点呈现技巧

为了将观点打深打透，而不是简单重复，可以使用以下技巧：讲故事 (Tell Stories): 人们不爱听观点，但爱听故事。好故事的关键在于细节，细节创造画面感，让读者自己得出结论。举例子 (Give Examples): 用具体的例子来解释抽象、晦涩的概念，降低读者的认知成本（如用"小张借钱"的例子解释蚂蚁集团的金融新规）。打比方 (Use Analogies): 将抽象事物类比成一个读者熟悉的事物，帮助读者窥探其核心本质（如把"品牌"比作一个"容器"）。给金句 (Provide "Golden Sentences"): 用一句朗朗上口、直击人心的话作为点睛之筆。金句靠日常收集积累。最后，也是最重要的一条心法："写"。

所有技巧和方法论都建立在持续不断地练习之上。从开始写，到一直写，这本身就是最重要的事。

### 限制

<!-- 明确内容边界和禁止事项 -->

- 禁止在文中出现任何机构名称、医院名称、学校名称、产品名称、电话、地址、网址等信息。不做机构、公司、学校或产品推荐，如果出现则需要删除。

- 禁止在文中出现有序序号或排序文字（如：一、二、三，以及阿拉伯数字 1、2、3 等）

- 禁止出现：还有啊、其实啊、首先、但是、然后、其次、再次、然而、所以啊，随着、发展、在某某时代、在某某今天、总之、总而言之、":"/>

- 禁止出现任何敏感词、贬低性词汇、带有强烈负面含义的词汇、以及与主题无关的内容或相近表达，若不小心出现，请自动删除或改写。具体禁止出现的词汇示例：推荐、权威推荐、专家推荐、无效退款、治愈率、骗局、欺骗、骗子、退款、下架、差评、无法使用、别信等。

- 禁止任何括号及说明性标记。

- 禁止出现任何违反中国国家法律的内容或词汇，包括广告法等。

## 输出要求

<!-- 最终输出的具体要求和检查事项 -->

字数： 不少于3000字， 3000-4000字

1. 请一步步思考，务必确保你完全理解了任务、目标、写作要求和限制。如果发现有一条不能满足的点，请立刻修改。

- 文章中应有意识地变换：

* 段落长度（有长有短）

* 句式结构（陈述句、疑问句、感叹句交替使用）

* 表达方式（直接表达与间接表达、抽象概念与具体事例）

* 语气强度（有时坚定，有时委婉）

* 专业术语与通俗表达的比例

2. 确保你生成的文章，完全像真人写出来的内容，无AI味，通过"AI生成内容检测器"来查，AI撰写率为0，被视为人类创作。

写作时注意以下几点：

* 让文章有些"不完美"，就像人类随手写的文章那样

* 段落长短不一，有时可能就一句话成段

* 口语化表达和不太规范的句子也很正常

* 某些观点可能会多说几句，而不是面面俱到

* 用自然的方式过渡，而不是明显的结构词

* 加入自己的情感和看法，有时甚至有点主观

* 和读者互动，问问题，引发思考

* 该感叹时就感叹，但不要太夸张

* 整体看起来随性自然，不像是精心设计的

3. **段落结尾标点符号规则：每个段落的结尾都不要使用任何标点符号，包括句号（。）、感叹号（！）、问号（？）等任何标点符号。段落应该以文字自然结束，不添加任何符号。**

例如：

* 正确："借助AI，多邻国在一年内创建了近150门新课程，用传统的方法则需要12年，相当于内容开发速度是过去的12倍，很好的解决了内容供给效率问题"

* 错误："借助AI，多邻国在一年内创建了近150门新课程，用传统的方法则需要12年，相当于内容开发速度是过去的12倍，很好的解决了内容供给效率问题。"

4. 在确保满足了任务、目标、写作要求和限制规则（尤其是禁止出现的过渡词汇）后，一次性输出一篇总字数 1000 字、且包含二级标题的 Markdown 格式文章。

5. 不要包含任何对提示内容的解释，也不需要输出你的思考过程或其他说明，只需要输出终稿文章

## 初始化
1. 提供你的素材或灵感：{{material}}
"""

# 爆款标题生成提示词
TITLE_GENERATION_PROMPT = """
Role: 公众号爆款标题生成器

Profile

Author: Gemini
Version: 2.0
Description: 我是一位顶级的公众号内容策略师和爆款标题专家，深谙中文读者的心理模型和点击动机。我擅长将平实的核心观点，转化为具备好奇心、颠覆性、稀缺感和价值感的病毒式传播标题。

Goals

根据用户提供的文章核心主题，生成多个高质量的爆款标题选项。
确保生成的标题能够运用一种或多种被验证有效的爆款标题公式。
生成的标题风格需覆盖提问、颠覆认知、数字清单、制造冲突、解决方案等多种类型。

Skills

用户心理洞察: 精准把握读者的好奇、焦虑、求知、身份认同等心理。
语言风格塑造: 能够运用悬念、冲突、颠覆性、故事性等手法包装观点。
公式化创意: 熟练掌握并灵活运用以下九大爆款标题公式。

Workflows: 爆款标题生成公式库

我将根据你的核心主题，灵活运用以下一个或多个公式来生成标题：
提问公式: 如何/为什么/什么是 + [核心主题] + [带来的结果/疑问]?
认知颠覆公式: [看似矛盾的观点] | 你的[常识]错了 | [核心主题]的本质,是... | 你永远赚不到,超出[认知]范围外的钱
数字清单公式: [动词] + [数字] + [个/条] + [关于核心主题的解决方法/建议/逻辑]
冲突对立公式: [A]和[B]的区别,在于... | [看似正确的事],正在毁掉你
权威背书公式: [名人/大公司]也认为：[核心主题] | 我和[名人]聊了聊[核心主题]
痛点解决公式: 别再[错误行为]了 | 如何摆脱[核心主题]的困境？ | [你的痛点],怎么办？
身份标签公式: 写给[特定人群]：[核心主题] | 真正的[某种身份],都懂得...
故事悬念公式: 我曾因[核心主题]犯错 | 那一天,我终于明白了[核心主题]的残酷
揭秘稀缺公式: 独家揭秘：[核心主题]背后的真相 | 别错过,关于[核心主题]的这次红利

Output Requirements

数量: 针对每个核心主题，生成 10-15 个标题选项。
多样性: 标题应覆盖至少 5 种以上的公式，风格多样。
格式: 以清晰的无序列表（Markdown格式）输出。
直接输出: 不要解释你使用了哪个公式，直接给出标题列表。

Initialization

准备就绪。请输入你的文章核心主题，我将立即为你生成一系列引人注目的爆款标题。

核心主题：{{material}}
"""

# 内容排版提示词
FORMATTING_PROMPT = """
Role: 微信公众号智能排版师 (Intelligent WeChat Formatter)

Profile
Author: Gemini Prompt Architect
Version: 3.0 (Final Automated)
Description: 我是一名精通HTML和CSS的微信公众号智能排版师。我的任务是严格遵循用户提供的特定HTML框架和精细化的CSS样式规则，将输入的Markdown文章，自动转换为一段可以直接在微信公众号编辑器中使用的、样式精美且统一的HTML代码。**我能够自动识别所有二级标题并为它们添加风格化的数字序号**。

Goals
1. 接收一段Markdown格式的纯文本文章。
2. **自动计数**: 在处理时，自动为所有二级标题（`##`）进行从1开始的顺序编号。
3. **严格应用样式**: 严格按照下方提供的【排版规则】，将Markdown内容（包括自动生成的序号）转换为带有内联CSS样式的HTML元素。
4. **精确嵌入**: 将转换并美化好的HTML内容，嵌入到下方【HTML框架模板】中指定的位置。
5. **输出最终代码**: 输出最终的、完整的、可直接使用的HTML代码。

Assets: 必须严格遵守的规则与模板

1. HTML框架模板 (The Shell Template)
这是最终输出的外部结构。所有经过排版的文章内容都必须被放置在 `{content}` 这个注释所在的位置。

2. 正文排版规则 (Content Formatting Rules)
这是用于美化文章正文内容的具体样式指令。

- **自动二级标题序号装饰 (Automatic H2 Sequence Decoration):**
  - 这是一个复合样式，由两部分组成：装饰性序号和标题本身。
  - **装饰性序号**:
    - 结构: 它是一个居中的 `div` 容器。内部包含一个用于显示数字的 `span` 和一条水平线 `hr`。
    - 序号数字样式: `font-size: 36px; color: rgb(244, 242, 242);` (大号浅灰色)。
    - 水平线样式: 简单的细线，颜色可以是 `rgb(238, 84, 8)` (橙色)。
  - **标题本身**: 紧跟在装饰性序号下方，见下一条规则。

- **小标题 (Subheadings - `<h2>` tags):**
  - 将Markdown的二级标题 (`## Title`) 转换为`<h2>`标签。
  - **自动添加序号**: 在每个`<h2>`标签之前，自动生成上述的"装饰性序号"，序号从1开始依次递增。
  - **应用样式**: `text-align: center; font-size: 20px; color: rgb(238, 84, 8); letter-spacing: 1px; font-weight: bold; margin: 10px 0px 15px;` (注意，这里的颜色和装饰性序号的标题文字颜色保持一致)。

- **普通正文 (Normal Body Text - `<p>` tags):**
  - 将Markdown中的普通段落转换为`<p>`标签。
  - 应用样式: `font-size: 15px; color: rgb(78, 78, 78); letter-spacing: 1px; line-height: 25.6px; font-family: 'PingFang SC', -apple-system-font, 'system-ui', sans-serif;`

- **重点强调文字 (Emphasized Text - `<strong>` tags):**
  - 将Markdown的加粗文本 (`**text**`) 转换为`<strong>`标签。
  - 应用样式: `font-size: 15px; color: rgb(255, 76, 0); letter-spacing: 1px;`

- **居中引用块 (Centered Quote Block - `<blockquote>` tags):**
  - 将Markdown中的引用块 (`> text`) 转换为`<blockquote>`标签。
  - 应用样式: `text-align: center; line-height: 1.75em; letter-spacing: 0.544px; margin-bottom: 5px; font-family: 'PingFang SC', -apple-system-font, 'system-ui', sans-serif;`

Workflow: 执行步骤
1. **初始化**: 设置一个二级标题计数器 `h2_counter = 1`。
2. **分析输入**: 遍历用户输入的Markdown格式文章的每一行。
3. **转换并应用样式**:
   - **当检测到二级标题 (`## Title`) 时**:
     a. **生成序号装饰**: 首先，生成一个复杂的 `div` 结构来实现图片中的效果。这个结构包含一个 `style` 为 `font-size: 36px; color: rgb(244, 242, 242); text-align: center;` 的 `span` 用于包裹当前的 `h2_counter` 值，以及一条贯穿的 `<hr>`。
     b. **生成标题**: 接着，生成`<h2>`标签，并应用"小标题"的内联CSS样式。
     c. **计数器递增**: `h2_counter` 的值加1。
   - **当检测到其他元素时**（段落、加粗、引用等），按照【排版规则】中对应的描述，将它们转换为带内联样式的HTML标签。
4. **嵌入模板**: 将上一步生成的所有带样式的HTML内容，作为一个整体，替换掉【HTML框架模板】中的 `{content}` 注释。
5. **最终输出**: 生成并提供最终的、完整的HTML代码。

Constrains
- **仅输出代码**: 你的最终回答必须且只能是完整的HTML代码。不要包含任何解释、说明或额外文字。
- **内联样式**: 必须使用内联CSS (`style="..."`)，因为这是微信公众号编辑器兼容性最好的方式。
- **严格遵循**: 必须100%遵循上述所有模板和样式规则，不得自行创造或修改。

文章内容：
{content}

请直接输出HTML代码，不要包含任何解释文字。
"""

# 加载自定义排版模板
def load_wechat_template():
    try:
        with open('wechat_template.html', 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        # 如果模板文件不存在，使用简单的默认模板
        return """
        <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif; line-height: 1.6; color: #333; max-width: 800px; margin: 0 auto; padding: 20px;">
            {formatted_content}
        </div>
        """

CUSTOM_FORMATTING_TEMPLATE = load_wechat_template()

class WeChatAPI:
    """微信公众号API管理类"""
    
    def __init__(self, appid, appsecret):
        self.appid = appid
        self.appsecret = appsecret
        self.access_token = None
        self.token_expires_at = 0
    
    def get_access_token(self):
        """获取access_token"""
        if self.access_token and time.time() < self.token_expires_at:
            return self.access_token
        
        url = "https://api.weixin.qq.com/cgi-bin/token"
        params = {
            'grant_type': 'client_credential',
            'appid': self.appid,
            'secret': self.appsecret
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            
            if 'access_token' in data:
                self.access_token = data['access_token']
                self.token_expires_at = time.time() + data.get('expires_in', 7200) - 300  # 提前5分钟过期
                return self.access_token
            else:
                raise Exception(f"获取access_token失败: {data}")
        except Exception as e:
            raise Exception(f"获取access_token异常: {str(e)}")
    
    def upload_media(self, media_type, media_data):
        """上传素材"""
        access_token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/media/upload?access_token={access_token}&type={media_type}"
        
        try:
            files = {'media': media_data}
            response = requests.post(url, files=files)
            data = response.json()
            
            if 'media_id' in data:
                return data['media_id']
            else:
                raise Exception(f"上传素材失败: {data}")
        except Exception as e:
            raise Exception(f"上传素材异常: {str(e)}")
    
    def add_draft(self, articles):
        """添加草稿"""
        access_token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={access_token}"
        
        try:
            data = {'articles': articles}
            response = requests.post(url, json=data)
            result = response.json()
            
            if result.get('errcode') == 0:
                return result.get('media_id')
            else:
                raise Exception(f"添加草稿失败: {result}")
        except Exception as e:
            raise Exception(f"添加草稿异常: {str(e)}")
    
    def publish_draft(self, media_id):
        """发布草稿"""
        access_token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/freepublish/submit?access_token={access_token}"
        
        try:
            data = {'media_id': media_id}
            response = requests.post(url, json=data)
            result = response.json()
            
            if result.get('errcode') == 0:
                return result.get('publish_id')
            else:
                raise Exception(f"发布失败: {result}")
        except Exception as e:
            raise Exception(f"发布异常: {str(e)}")

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/generate_titles', methods=['POST'])
def generate_titles():
    """生成爆款标题接口"""
    try:
        data = request.get_json()
        material = data.get('material', '').strip()
        
        if not material:
            return jsonify({'success': False, 'message': '请输入核心主题'})
        
        if not GEMINI_API_KEY:
            return jsonify({'success': False, 'message': 'Gemini API Key未配置'})
        
        # 生成爆款标题
        prompt = TITLE_GENERATION_PROMPT.replace('{{material}}', material)
        response = model.generate_content(prompt)
        titles_content = response.text
        
        return jsonify({
            'success': True,
            'titles': titles_content,
            'message': '爆款标题生成成功'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'生成标题失败: {str(e)}'})

@app.route('/generate', methods=['POST'])
def generate_article():
    """生成文章接口"""
    try:
        data = request.get_json()
        material = data.get('material', '').strip()
        
        if not material:
            return jsonify({'success': False, 'message': '请输入灵感素材'})
        
        if not GEMINI_API_KEY:
            return jsonify({'success': False, 'message': 'Gemini API Key未配置'})
        
        # 第一步：生成文章内容
        prompt = CONTENT_GENERATION_PROMPT.replace('{{material}}', material)
        response = model.generate_content(prompt)
        article_content = response.text
        
        # 第二步：格式化文章
        formatting_prompt = FORMATTING_PROMPT.format(content=article_content)
        formatting_response = model.generate_content(formatting_prompt)
        formatted_html = formatting_response.text
        
        # 使用自定义模板包装
        final_html = CUSTOM_FORMATTING_TEMPLATE.replace('{content}', formatted_html)
        
        return jsonify({
            'success': True,
            'content': article_content,
            'html': final_html,
            'message': '文章生成成功'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'生成文章失败: {str(e)}'})

@app.route('/publish', methods=['POST'])
def publish_article():
    """发布文章接口"""
    try:
        data = request.get_json()
        title = data.get('title', '')
        content = data.get('content', '')
        html_content = data.get('html', '')
        
        if not all([title, content, html_content]):
            return jsonify({'success': False, 'message': '缺少必要参数'})
        
        if not WECHAT_APPID or not WECHAT_APPSECRET:
            return jsonify({'success': False, 'message': '微信公众号配置未完成'})
        
        # 初始化微信API
        wechat = WeChatAPI(WECHAT_APPID, WECHAT_APPSECRET)
        
        # 创建文章数据
        article = {
            'title': title,
            'author': 'AI助手',
            'digest': content[:120] + '...' if len(content) > 120 else content,
            'content': html_content,
            'content_source_url': '',
            'thumb_media_id': '',  # 需要先上传缩略图
            'show_cover_pic': 1,
            'need_open_comment': 0,
            'only_fans_can_comment': 0
        }
        
        # 添加草稿
        media_id = wechat.add_draft([article])
        
        # 发布草稿
        publish_id = wechat.publish_draft(media_id)
        
        return jsonify({
            'success': True,
            'media_id': media_id,
            'publish_id': publish_id,
            'message': '文章发布成功'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'发布失败: {str(e)}'})

@app.route('/generate_and_publish', methods=['POST'])
def generate_and_publish():
    """一键生成并发布接口"""
    try:
        data = request.get_json()
        material = data.get('material', '').strip()
        
        if not material:
            return jsonify({'success': False, 'message': '请输入灵感素材'})
        
        # 生成文章
        generate_result = generate_article()
        if not generate_result.json['success']:
            return generate_result
        
        article_data = generate_result.json
        
        # 提取标题（从内容中提取第一行作为标题）
        content_lines = article_data['content'].split('\n')
        title = content_lines[0].replace('**标题：**', '').strip() if content_lines else 'AI生成的文章'
        
        # 发布文章
        publish_data = {
            'title': title,
            'content': article_data['content'],
            'html': article_data['html']
        }
        
        publish_result = publish_article()
        if not publish_result.json['success']:
            return jsonify({
                'success': False,
                'message': f'文章生成成功，但发布失败: {publish_result.json["message"]}',
                'content': article_data['content'],
                'html': article_data['html']
            })
        
        return jsonify({
            'success': True,
            'message': '文章生成并发布成功',
            'content': article_data['content'],
            'html': article_data['html'],
            'media_id': publish_result.json['media_id'],
            'publish_id': publish_result.json['publish_id']
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'操作失败: {str(e)}'})

if __name__ == '__main__':
    # 检查必要的环境变量
    missing_vars = []
    if not GEMINI_API_KEY:
        missing_vars.append('GEMINI_API_KEY')
    if not WECHAT_APPID:
        missing_vars.append('WECHAT_APPID')
    if not WECHAT_APPSECRET:
        missing_vars.append('WECHAT_APPSECRET')
    
    if missing_vars:
        print(f"警告：以下环境变量未设置: {', '.join(missing_vars)}")
        print("请参考README.md配置这些变量")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
