import argparse
import json
import os
from datetime import datetime
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "commodity_news.json")
DEMO_PATH = os.path.join(BASE_DIR, "data", "demo_news.json")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

os.makedirs(OUTPUT_DIR, exist_ok=True)

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--news_limit", type=int, default=20)
    parser.add_argument("--use_demo_news", type=str, default="true")
    parser.add_argument("--output_format", type=str, default="excel_markdown")
    return parser.parse_args()

def load_news(use_demo_news):
    path = DATA_PATH

    if (not os.path.exists(path)) and use_demo_news:
        path = DEMO_PATH

    if not os.path.exists(path):
        raise FileNotFoundError(f"未找到新闻数据文件：{path}")

    with open(path, "r", encoding="utf-8") as f:
        news = json.load(f)

    if not isinstance(news, list) or len(news) == 0:
        if use_demo_news and os.path.exists(DEMO_PATH):
            with open(DEMO_PATH, "r", encoding="utf-8") as f:
                news = json.load(f)
        else:
            raise ValueError("新闻 JSON 为空或格式不正确")

    return news

def save_excel(all_news, today):
    """Excel 输出所有相关新闻，不过滤数量"""
    rows = []

    for n in all_news:
        rows.append({
            "新闻ID": n.get("news_id", ""),
            "来源": n.get("source", ""),
            "发布时间": n.get("publish_time", ""),
            "标题": n.get("title", ""),
            "摘要": n.get("summary", ""),
            "地区": n.get("region", ""),
            "类别": n.get("category", ""),
            "相关资产": ",".join(n.get("related_assets", [])) if isinstance(n.get("related_assets", []), list) else n.get("related_assets", ""),
            "影响方向": n.get("impact_direction", ""),
            "影响强度": n.get("impact_strength", ""),
            "置信度": n.get("confidence", ""),
            "判断理由": n.get("reason", ""),
            "风险提示": n.get("risk_note", ""),
            "链接": n.get("url", "")
        })

    df = pd.DataFrame(rows)
    excel_path = os.path.join(OUTPUT_DIR, f"commodity_news_{today}.xlsx")
    df.to_excel(excel_path, index=False)
    return excel_path

def direction_label(direction):
    mapping = {
        "bullish": "可能偏多",
        "bearish": "可能偏空",
        "neutral": "中性",
        "mixed": "多空交织"
    }
    return mapping.get(direction, "中性")

def asset_name(asset):
    mapping = {
        "gold": "黄金",
        "silver": "白银",
        "crude_oil": "原油",
        "usd_index": "美元指数",
        "bond_yield": "美债收益率",
        "copper": "铜"
    }
    return mapping.get(asset, asset)

def build_asset_summary(news_list, asset):
    related = []

    for n in news_list:
        assets = n.get("related_assets", [])
        if isinstance(assets, list) and asset in assets:
            related.append(n)

    name = asset_name(asset)

    if not related:
        return f"当前新闻中未发现对{name}的明显直接影响，需继续观察美元、利率和避险情绪变化。"

    bullish = sum(1 for n in related if n.get("impact_direction") == "bullish")
    bearish = sum(1 for n in related if n.get("impact_direction") == "bearish")
    mixed = sum(1 for n in related if n.get("impact_direction") == "mixed")

    if bullish > bearish:
        tendency = "整体可能偏多"
    elif bearish > bullish:
        tendency = "整体可能偏空"
    elif mixed > 0:
        tendency = "多空交织"
    else:
        tendency = "整体中性"

    key_reasons = [n.get("reason", "") for n in related[:3] if n.get("reason")]
    reason_text = "；".join(key_reasons) if key_reasons else "相关新闻影响方向尚不明确。"

    return f"{name}相关快讯共 {len(related)} 条，{tendency}。主要依据：{reason_text}"

def build_report(all_news, today, use_demo_news):
    """报告只取前10条最重要的新闻"""
    top_news = all_news[:10]
    total = len(all_news)
    domestic = sum(1 for n in top_news if n.get("region") == "domestic")
    international = sum(1 for n in top_news if n.get("region") == "international")

    assets = set()
    for n in top_news:
        related_assets = n.get("related_assets", [])
        if isinstance(related_assets, list):
            assets.update(related_assets)

    directions = [n.get("impact_direction", "neutral") for n in top_news]
    bullish = directions.count("bullish")
    bearish = directions.count("bearish")
    mixed = directions.count("mixed")

    if bullish > bearish:
        overall = "整体可能偏多"
    elif bearish > bullish:
        overall = "整体可能偏空"
    elif mixed > 0:
        overall = "多空交织"
    else:
        overall = "整体中性"

    lines = []
    lines.append("# 金银贵金属与大宗商品开盘前简报")
    lines.append("")
    lines.append("## 一、系统说明")
    lines.append("")
    lines.append("本报告由 CommodityReport Skill 自动生成。系统基于第一财经快讯 API、LLM 和 Python 能力，整理前一日15:00至当日08:00的金银贵金属、大宗商品和原油相关新闻，并分析其可能影响。本报告仅用于课程实验展示，不构成投资建议。数据源为第一财经快讯。")

    if use_demo_news:
        lines.append("")
        lines.append("数据说明：本次使用演示新闻数据完成流程，结果主要用于展示系统运行逻辑。")

    lines.append("")
    lines.append("## 二、新闻概览")
    lines.append("")
    lines.append(f"- 候选快讯总数：{total} 条（全部相关快讯见 Excel 附件）")
    lines.append(f"- 重点新闻：10 条")
    lines.append(f"- 国内新闻：{domestic} 条")
    lines.append(f"- 国际新闻：{international} 条")
    lines.append(f"- 涉及资产：{'、'.join(asset_name(a) for a in sorted(assets)) if assets else '暂无'}")
    lines.append(f"- 整体影响倾向：{overall}")
    lines.append("")
    lines.append(f"## 三、重点新闻摘要（共{total}条相关快讯，以下为10条最重要的）")
    lines.append("")

    for n in top_news:
        assets_text = "、".join(asset_name(a) for a in n.get("related_assets", [])) if isinstance(n.get("related_assets", []), list) else ""
        lines.append(
            f"- 【{n.get('source', '未知来源')}｜{direction_label(n.get('impact_direction'))}｜{assets_text}】"
            f"{n.get('title', '未命名新闻')}：{n.get('summary', '')}"
        )

    lines.append("")
    lines.append("## 四、黄金影响分析")
    lines.append("")
    lines.append(build_asset_summary(all_news, "gold"))
    lines.append("")
    lines.append("## 五、白银影响分析")
    lines.append("")
    lines.append(build_asset_summary(all_news, "silver"))
    lines.append("")
    lines.append("## 六、原油与大宗商品影响分析")
    lines.append("")
    lines.append(build_asset_summary(all_news, "crude_oil"))
    lines.append("")
    lines.append("## 七、今日关注因素")
    lines.append("")
    lines.append("- 美元指数和美债收益率变化。")
    lines.append("- 美联储官员讲话和降息预期变化。")
    lines.append("- 地缘政治风险和避险情绪变化。")
    lines.append("- 原油价格对通胀预期的影响。")
    lines.append("- 国内沪金、沪银开盘成交量和价格反馈。")
    lines.append("")
    lines.append("## 八、风险提示")
    lines.append("")
    lines.append("本报告仅基于公开新闻和 LLM 文本分析生成，未接入真实交易账户，也不执行任何自动化交易。新闻影响倾向不等同于价格预测，相关结果仅用于课程实验展示和市场观察，不构成投资建议。")

    report_path = os.path.join(OUTPUT_DIR, f"morning_brief_{today}.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return report_path

def main():
    args = parse_args()
    today = datetime.now().strftime("%Y%m%d")
    use_demo = args.use_demo_news.lower() == "true"

    all_news = load_news(use_demo_news=use_demo)

    # Excel: 输出所有相关新闻
    excel_path = save_excel(all_news, today)

    # 报告: 只取前10条最重要的
    report_path = build_report(all_news, today, use_demo_news=use_demo)

    log_path = os.path.join(OUTPUT_DIR, "run_log.txt")
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(f"运行时间：{datetime.now()}\n")
        f.write(f"候选快讯总数：{len(all_news)}\n")
        f.write(f"Excel 输出（全部）：{excel_path}\n")
        f.write(f"简报输出（10条最重要）：{report_path}\n")

    print("金银商品早报生成完成")
    print(f"Excel 文件（全部{len(all_news)}条）：{excel_path}")
    print(f"简报文件（10条最重要）：{report_path}")
    print(f"运行日志：{log_path}")

if __name__ == "__main__":
    main()
