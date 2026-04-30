"""
闲鱼 / 电商增长 Agent MVP
---------------------------------
功能：
1. 抓取趋势关键词（模拟，可替换真实API）
2. 竞品分析（标题拆解 + 高频词统计）
3. 自动生成高点击标题
4. 自动生成商品详情页文案
5. 自动生成海报提示词（适配Midjourney / 即梦 / Flux）
6. 输出完整上架方案

运行：
python xianyu_growth_agent_mvp.py

可选环境变量（接OpenAI）：
set OPENAI_API_KEY=your_key
"""

import os
import re
import json
import random
from dataclasses import dataclass, asdict
from collections import Counter
from typing import List, Dict

# =========================
# 数据层
# =========================
TRENDING_PRODUCTS = [
    "治愈系解压视频素材包",
    "短视频爆款文案模板",
    "AI绘画关键词合集",
    "影视剪辑转场素材",
    "小红书起号资料",
    "PPT模板合集",
    "自媒体运营教程",
]

COMPETITOR_TITLES = {
    "治愈系解压视频素材包": [
        "【高清4K】治愈系风景解压视频素材 混剪必备",
        "抖音爆款治愈素材包 解压/风景/情绪",
        "治愈系视频剪辑素材合集 新手直接用",
    ],
    "AI绘画关键词合集": [
        "Stable Diffusion万能提示词大全",
        "AI绘画关键词合集 MJ/SD通用",
        "小白也能用的AI绘画咒语包",
    ],
}

# =========================
# LLM层（可替换）
# =========================
class SimpleLLM:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")

    def generate(self, prompt: str) -> str:
        # MVP默认本地模板模式，避免无法运行
        return f"[LLM MOCK OUTPUT]\n{prompt[:500]}"

# =========================
# Agent定义
# =========================
class TrendScoutAgent:
    """趋势侦察Agent"""
    def fetch_trends(self, niche: str = "虚拟产品") -> List[str]:
        random.shuffle(TRENDING_PRODUCTS)
        return TRENDING_PRODUCTS[:5]


class CompetitorAnalysisAgent:
    """竞品分析Agent"""
    def analyze(self, product_name: str) -> Dict:
        titles = COMPETITOR_TITLES.get(product_name, [])
        words = []
        for title in titles:
            cleaned = re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]", " ", title)
            words.extend([w for w in cleaned.split() if len(w) > 1])

        freq = Counter(words).most_common(10)
        return {
            "product": product_name,
            "competitor_titles": titles,
            "high_frequency_keywords": freq,
        }


class TitleOptimizerAgent:
    """标题优化Agent"""
    POWER_WORDS = ["爆款", "高清", "永久更新", "新手可用", "全套", "即拍即用"]

    def generate_titles(self, product_name: str, keywords: List[str]) -> List[str]:
        titles = []
        for _ in range(5):
            selected = random.sample(self.POWER_WORDS, 2)
            kw = random.choice(keywords) if keywords else product_name
            titles.append(f"【{selected[0]}】{product_name} {kw} {selected[1]}")
        return titles


class CopywritingAgent:
    """详情页文案Agent"""
    def generate_description(self, product_name: str) -> str:
        return f"""
【你将获得什么】
- {product_name}完整资源包
- 持续更新版本
- 新手使用教程
- 多平台适用（闲鱼/抖音/小红书）

【适合人群】
- 想快速起号
- 缺素材
- 不会制作

【核心优势】
✅ 人工筛选
✅ 节省时间
✅ 可直接变现

【交付方式】
拍下即发，网盘秒发。
""".strip()


class PosterPromptAgent:
    """海报提示词Agent"""
    def generate_prompt(self, product_name: str) -> str:
        return (
            f"电商宣传海报，主题:{product_name}，顶部展示高价值标题，中部手机/平板/电脑多端界面拼图，"
            "底部3个核心卖点图标（人工筛选/持续更新/使用教程），现代极简商业设计，高转化率，强视觉冲击"
        )


# =========================
# Orchestrator
# =========================
@dataclass
class ProductLaunchPlan:
    selected_product: str
    trend_rankings: List[str]
    competitor_analysis: Dict
    optimized_titles: List[str]
    product_description: str
    poster_prompt: str


class GrowthOrchestrator:
    def __init__(self):
        self.trend_agent = TrendScoutAgent()
        self.competitor_agent = CompetitorAnalysisAgent()
        self.title_agent = TitleOptimizerAgent()
        self.copy_agent = CopywritingAgent()
        self.poster_agent = PosterPromptAgent()

    def run(self) -> ProductLaunchPlan:
        trends = self.trend_agent.fetch_trends()
        selected = trends[0]

        comp = self.competitor_agent.analyze(selected)
        keywords = [k for k, _ in comp.get("high_frequency_keywords", [])]

        titles = self.title_agent.generate_titles(selected, keywords)
        desc = self.copy_agent.generate_description(selected)
        poster = self.poster_agent.generate_prompt(selected)

        return ProductLaunchPlan(
            selected_product=selected,
            trend_rankings=trends,
            competitor_analysis=comp,
            optimized_titles=titles,
            product_description=desc,
            poster_prompt=poster,
        )


# =========================
# 输出层
# =========================
def print_report(plan: ProductLaunchPlan):
    print("\n" + "=" * 60)
    print("闲鱼增长Agent MVP - 商品上架方案")
    print("=" * 60)

    print("\n【趋势商品TOP5】")
    for i, item in enumerate(plan.trend_rankings, 1):
        print(f"{i}. {item}")

    print(f"\n【本次推荐商品】\n{plan.selected_product}")

    print("\n【竞品关键词】")
    if plan.competitor_analysis.get("high_frequency_keywords"):
        for word, count in plan.competitor_analysis["high_frequency_keywords"]:
            print(f"- {word}: {count}")
    else:
        print("- 暂无竞品数据，建议手动补充")

    print("\n【优化标题】")
    for t in plan.optimized_titles:
        print(f"- {t}")

    print("\n【详情页文案】")
    print(plan.product_description)

    print("\n【海报生成提示词】")
    print(plan.poster_prompt)

    print("\n【JSON输出（可接前端）】")
    print(json.dumps(asdict(plan), ensure_ascii=False, indent=2))


# =========================
# Main
# =========================
def main():
    orchestrator = GrowthOrchestrator()
    plan = orchestrator.run()
    print_report(plan)


if __name__ == "__main__":
    main()
