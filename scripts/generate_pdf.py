"""Generate the professional Chinese opening-report supplement PDF."""
from __future__ import annotations

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "submission" / "CityPulse_AI_开题补充材料.pdf"
SCREEN = ROOT / "docs" / "screenshots"
W, H = landscape(A4)

INK = HexColor("#13241f")
GREEN = HexColor("#0f6653")
DARK = HexColor("#102f28")
GOLD = HexColor("#c58a37")
PALE = HexColor("#f3f6f3")
LINE = HexColor("#dce4df")
MUTED = HexColor("#67756f")
WHITE = HexColor("#ffffff")
RED = HexColor("#a74b46")


def register_fonts() -> None:
    light = "/System/Library/Fonts/STHeiti Light.ttc"
    medium = "/System/Library/Fonts/STHeiti Medium.ttc"
    pdfmetrics.registerFont(TTFont("CN", light))
    pdfmetrics.registerFont(TTFont("CN-Bold", medium))


def wrap_lines(text: str, width: float, font: str, size: float) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        current = ""
        for char in paragraph:
            candidate = current + char
            if pdfmetrics.stringWidth(candidate, font, size) <= width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = char
        lines.append(current)
    return lines


def text_block(c: canvas.Canvas, text: str, x: float, y: float, width: float,
               size: float = 10, leading: float = 15, color=MUTED,
               font: str = "CN", max_lines: int | None = None) -> float:
    c.setFont(font, size)
    c.setFillColor(color)
    lines = wrap_lines(text, width, font, size)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        c.drawString(x, y, line)
        y -= leading
    return y


def page_header(c: canvas.Canvas, page: int, kicker: str, title: str) -> None:
    c.setFillColor(WHITE)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(GOLD)
    c.setFont("CN-Bold", 8)
    c.drawString(44, H - 34, kicker)
    c.setFillColor(INK)
    c.setFont("CN-Bold", 23)
    c.drawString(44, H - 67, title)
    c.setStrokeColor(LINE)
    c.line(44, H - 83, W - 44, H - 83)
    c.setFillColor(MUTED)
    c.setFont("CN", 7.5)
    c.drawRightString(W - 44, 24, f"热城先知 CityPulse AI · AI for Future Talent 2026     {page:02d}/09")


def card(c: canvas.Canvas, x: float, y: float, w: float, h: float, title: str,
         body: str, number: str | None = None, accent=GREEN) -> None:
    c.setFillColor(WHITE)
    c.setStrokeColor(LINE)
    c.roundRect(x, y, w, h, 3, fill=1, stroke=1)
    if number:
        c.setFillColor(accent)
        c.setFont("CN-Bold", 9)
        c.drawString(x + 16, y + h - 20, number)
    c.setFillColor(INK)
    c.setFont("CN-Bold", 12)
    c.drawString(x + 16, y + h - 40, title)
    text_block(c, body, x + 16, y + h - 61, w - 32, 8.6, 13, MUTED, max_lines=6)


def metric(c: canvas.Canvas, x: float, y: float, w: float, label: str,
           value: str, note: str) -> None:
    c.setFillColor(PALE)
    c.setStrokeColor(LINE)
    c.rect(x, y, w, 74, fill=1, stroke=1)
    c.setFillColor(MUTED)
    c.setFont("CN", 8)
    c.drawString(x + 14, y + 54, label)
    c.setFillColor(GREEN)
    c.setFont("CN-Bold", 23)
    c.drawString(x + 14, y + 25, value)
    c.setFillColor(MUTED)
    c.setFont("CN", 7)
    c.drawRightString(x + w - 12, y + 16, note)


def contained_image(c: canvas.Canvas, path: Path, x: float, y: float,
                    w: float, h: float) -> None:
    img = ImageReader(str(path))
    iw, ih = img.getSize()
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    c.drawImage(img, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh, mask="auto")


def draw_cover(c: canvas.Canvas) -> None:
    c.setFillColor(DARK)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setStrokeColor(HexColor("#38564e"))
    for offset in [0, 85, 170]:
        c.rect(W - 350 + offset, 110 + offset / 2, 260, 260, fill=0, stroke=1)
    c.setFillColor(GOLD)
    c.rect(54, H - 92, 78, 20, fill=1, stroke=0)
    c.setFillColor(DARK)
    c.setFont("CN-Bold", 8)
    c.drawCentredString(93, H - 86, "开题补充材料")
    c.setFillColor(WHITE)
    c.setFont("CN-Bold", 36)
    c.drawString(54, H - 170, "热城先知")
    c.setFont("CN-Bold", 21)
    c.setFillColor(HexColor("#bad0c9"))
    c.drawString(54, H - 202, "CityPulse AI")
    c.setFont("CN", 15)
    c.setFillColor(WHITE)
    c.drawString(54, H - 260, "抢在热搜之前，预测下一座爆火小城")
    text_block(
        c,
        "多源弱信号 · 时序预测 · 变点检测 · 可解释指数 · 严格回测 · 业务行动闭环",
        54, H - 294, 570, 10, 15, HexColor("#a9c0b9"),
    )
    c.setStrokeColor(HexColor("#47635b"))
    c.line(54, 122, W - 54, 122)
    c.setFillColor(HexColor("#a9c0b9"))
    c.setFont("CN", 9)
    c.drawString(54, 95, "2026 AI先锋未来人才大赛 · 去哪儿企业命题 · 北部赛区（北京）")
    c.drawRightString(W - 54, 95, "DEMO_MODE=true · is_synthetic=true")
    c.setFont("CN", 7.5)
    c.drawString(54, 58, "声明：当前结果用于产品和模型能力演示，不构成真实商业预测。")
    c.showPage()


def draw_problem(c: canvas.Canvas) -> None:
    page_header(c, 2, "01 · 命题理解与行业痛点", "热搜是结果，不是起点")
    metric(c, 44, 420, 175, "2024 国内出游", "56.15 亿人次", "文旅部")
    metric(c, 229, 420, 175, "国内游客总花费", "5.75 万亿元", "文旅部")
    metric(c, 414, 420, 175, "预测目标窗口", "7 / 14 / 30 天", "项目设计")
    metric(c, 599, 420, 198, "决策闭环", "5 个环节", "发现至风险")
    y, gap, cw = 198, 14, (W - 88 - 42) / 4
    card(c, 44, y, cw, 190, "弱信号被基数淹没", "绝对热度偏爱传统热门城市，真正的新兴小城先表现为增速、加速度和非头部创作者扩散。", "PAIN 01")
    card(c, 44 + cw + gap, y, cw, 190, "内容不等于出行", "泛娱乐话题可能没有票、酒店和攻略意图。必须判断线上注意力能否转成真实旅游需求。", "PAIN 02")
    card(c, 44 + (cw + gap) * 2, y, cw, 190, "预测成功也可能运营失败", "住宿涨价、交通不足、拥堵和投诉会反噬口碑。承载能力必须进入模型与运营护栏。", "PAIN 03")
    card(c, 44 + (cw + gap) * 3, y, cw, 190, "事后回测制造虚假提前量", "若使用爆火后的搜索和媒体值，模型看似准确却无法上线。必须先冻结预测截止日。", "PAIN 04")
    c.setFillColor(PALE)
    c.rect(44, 108, W - 88, 58, fill=1, stroke=0)
    c.setFillColor(GREEN)
    c.setFont("CN-Bold", 12)
    c.drawString(60, 142, "命题重构")
    text_block(c, "不是生成一张城市名单，而是提前识别“可转化、可承接、可解释”的城市，并把发现转成去哪儿可执行动作。", 132, 142, 640, 9.5, 14, INK)
    c.showPage()


def draw_cases(c: canvas.Canvas) -> None:
    page_header(c, 3, "02 · 历史爆火城市机制", "同样是爆火，驱动链路并不相同")
    cases = [
        ("淄博", "地方味觉", "社交扩散", "低门槛周末出行", "内容可模仿、可组团，搜索与交通意图把烧烤话题转成线下客流。"),
        ("哈尔滨", "季节资产", "成熟产品", "服务口碑", "冰雪供给稳定，“宠客”公共服务又成为二次传播内容。"),
        ("天水", "单品触发", "邻近客源", "快速承接", "麻辣烫引爆后，景区、住宿和交通迅速承接，同时暴露容量压力。"),
    ]
    xs = [44, 308, 572]
    for idx, (city, a, b, d, desc) in enumerate(cases):
        x = xs[idx]
        c.setFillColor(WHITE)
        c.setStrokeColor(LINE)
        c.roundRect(x, 235, 226, 265, 4, fill=1, stroke=1)
        c.setFillColor(DARK)
        c.rect(x, 432, 226, 68, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("CN-Bold", 24)
        c.drawString(x + 18, 454, city)
        for j, label in enumerate([a, b, d]):
            c.setFillColor(PALE)
            c.rect(x + 18, 388 - j * 45, 190, 31, fill=1, stroke=0)
            c.setFillColor(GREEN)
            c.setFont("CN-Bold", 9)
            c.drawString(x + 30, 398 - j * 45, f"0{j + 1}")
            c.setFillColor(INK)
            c.drawString(x + 62, 398 - j * 45, label)
        text_block(c, desc, x + 18, 267, 190, 8.5, 13, MUTED, max_lines=5)
    c.setFillColor(PALE)
    c.rect(44, 128, W - 88, 74, fill=1, stroke=0)
    c.setFillColor(GOLD)
    c.setFont("CN-Bold", 10)
    c.drawString(60, 174, "共同机制")
    text_block(c, "事件或内容触发 → 跨平台扩散 → 旅游意图确认 → 交通住宿承接 → 服务口碑再传播", 132, 174, 620, 12, 17, INK)
    c.setFillColor(MUTED)
    c.setFont("CN", 7.5)
    c.drawString(60, 143, "数据说明：案例机制来自政府及文旅部门公开材料的归纳，不代表已获得完整真实日级数据。")
    c.showPage()


def draw_data(c: canvas.Canvas) -> None:
    page_header(c, 4, "03 · 多源数据体系", "从“看见热度”到“判断能否转化与承接”")
    groups = [
        ("A", "内容传播", "新增量、增速、加速度\n创作者多样性、跨平台扩散"),
        ("B", "搜索需求", "城市、攻略、景点搜索\n票、酒店与出行意图"),
        ("C", "供给承载", "可售住宿、价格压力\n班次余票、景区容量"),
        ("D", "事件触发", "节庆、赛事、演唱会\n影视、美食、季节景观"),
        ("E", "口碑风险", "正负面情绪、投诉\n涨价、拥堵、公共响应"),
        ("F", "基础与环境", "可达性、内容资产\n天气、节假日、历史基线"),
    ]
    for i, (letter, title, body) in enumerate(groups):
        col, row = i % 3, i // 3
        x, y = 44 + col * 254, 335 - row * 170
        c.setFillColor(WHITE)
        c.setStrokeColor(LINE)
        c.roundRect(x, y, 238, 145, 4, fill=1, stroke=1)
        c.setFillColor(GREEN)
        c.circle(x + 28, y + 111, 15, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("CN-Bold", 10)
        c.drawCentredString(x + 28, y + 107, letter)
        c.setFillColor(INK)
        c.setFont("CN-Bold", 13)
        c.drawString(x + 55, y + 107, title)
        text_block(c, body, x + 20, y + 73, 198, 9, 16, MUTED)
    c.setFillColor(DARK)
    c.roundRect(44, 92, W - 88, 70, 4, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont("CN-Bold", 10)
    c.drawString(62, 136, "数据治理底线")
    text_block(c, "仅接入政府开放、公开许可或业务授权的城市级聚合信号；不绕过访问控制，不采集个人隐私，不伪造去哪儿内部订单。", 152, 136, 620, 9, 14, HexColor("#c3d3ce"))
    c.showPage()


def draw_arch(c: canvas.Canvas) -> None:
    page_header(c, 5, "04 · AI 模型与技术架构", "六层架构：数值模型负责预测，规则负责守住边界")
    layers = [
        ("01", "候选城市池", "基础属性 / 可达性 / 内容资产"),
        ("02", "多源信号层", "传播 / 搜索 / 意图 / 供给 / 事件 / 口碑"),
        ("03", "特征与检测", "滚动窗口 / 增长加速度 / 变点 / 异常"),
        ("04", "概率与指数", "7/14/30 日概率 / CityPulse / 置信度"),
        ("05", "解释与行动", "贡献证据链 / 三级动作 / 风险护栏"),
        ("06", "产品服务层", "FastAPI / React / ECharts / DEMO_MODE"),
    ]
    for i, (num, title, sub) in enumerate(layers):
        x = 44 + i * 125
        c.setFillColor(DARK if i in [2, 3] else PALE)
        c.setStrokeColor(LINE)
        c.roundRect(x, 278, 112, 142, 4, fill=1, stroke=1)
        c.setFillColor(GOLD if i in [2, 3] else GREEN)
        c.setFont("CN-Bold", 9)
        c.drawString(x + 13, 393, num)
        c.setFillColor(WHITE if i in [2, 3] else INK)
        c.setFont("CN-Bold", 11)
        c.drawString(x + 13, 363, title)
        text_block(c, sub, x + 13, 332, 87, 7.4, 12, HexColor("#b8cbc5") if i in [2, 3] else MUTED, max_lines=5)
        if i < len(layers) - 1:
            c.setStrokeColor(GOLD)
            c.line(x + 112, 349, x + 125, 349)
    card(c, 44, 125, 236, 118, "稳定模型优先", "HistGradientBoosting 负责概率，Isolation Forest 与鲁棒 z-score 捕捉异常；不堆砌难以复现的复杂网络。", "MODEL")
    card(c, 294, 125, 236, 118, "严格时间切分", "特征、填补、训练和校准均只看到预测截止日；事件按首次公开时间进入系统。", "TIME")
    card(c, 544, 125, 254, 118, "大模型边界", "仅用于公开事件抽取、标签归类和原因摘要，不能替代数值模型、回测与人工复核。", "LLM")
    c.showPage()


def draw_index(c: canvas.Canvas) -> None:
    page_header(c, 6, "05 · CityPulse 指数与可解释预测", "一个分数，同时表达机会、确定性与风险")
    dims = [
        ("旅游转化意图", 18), ("早期关注", 16), ("交通住宿承载", 16),
        ("传播加速度", 15), ("独特内容资产", 10), ("事件触发", 10),
        ("用户口碑", 10), ("新颖度校正", 5),
    ]
    c.setFillColor(PALE)
    c.rect(44, 162, 472, 328, fill=1, stroke=0)
    c.setFillColor(INK)
    c.setFont("CN-Bold", 12)
    c.drawString(64, 462, "图 1｜八维权重（单位：%）")
    maxv = max(value for _, value in dims)
    for i, (label, value) in enumerate(dims):
        y = 420 - i * 32
        c.setFillColor(MUTED)
        c.setFont("CN", 8.5)
        c.drawRightString(165, y + 4, label)
        c.setFillColor(HexColor("#dfe8e4"))
        c.rect(180, y, 250, 13, fill=1, stroke=0)
        c.setFillColor(GREEN)
        c.rect(180, y, 250 * value / maxv, 13, fill=1, stroke=0)
        c.setFillColor(INK)
        c.setFont("CN-Bold", 8)
        c.drawString(440, y + 3, str(value))
    c.setFillColor(MUTED)
    c.setFont("CN", 7)
    c.drawString(64, 177, "数据说明：项目预设权重，需在真实数据试点中通过时间回测与业务成本联合校准。")
    c.setFillColor(DARK)
    c.roundRect(536, 352, 262, 138, 4, fill=1, stroke=0)
    c.setFillColor(HexColor("#9db5ae"))
    c.setFont("CN", 8)
    c.drawString(558, 460, "CITYPULSE FORMULA")
    c.setFillColor(WHITE)
    c.setFont("CN-Bold", 15)
    c.drawString(558, 419, "Σ(维度分 × 权重)")
    c.setFont("CN-Bold", 13)
    c.setFillColor(GOLD)
    c.drawString(558, 390, "- 风险扣分（最多 20）")
    c.setFillColor(HexColor("#9db5ae"))
    c.setFont("CN", 8)
    c.drawString(558, 367, "最终截断到 0-100 分")
    card(c, 536, 242, 262, 94, "为什么是这座城市", "展示 Top 特征贡献、趋势证据、数据截止日与置信度，让业务人员能复核而不是接受黑盒结论。", "EXPLAIN")
    card(c, 536, 132, 262, 94, "如何避免只推热门城市", "历史基准热度进入新颖度校正；高基数但无增速的城市不会凭惯性长期占据榜首。", "NOVELTY")
    c.showPage()


def draw_product(c: canvas.Canvas) -> None:
    page_header(c, 7, "06 · 产品页面与核心功能", "一个屏幕完成发现、解释和行动")
    c.setFillColor(PALE)
    c.setStrokeColor(LINE)
    c.roundRect(44, 164, 474, 330, 4, fill=1, stroke=1)
    contained_image(c, SCREEN / "dashboard-overview.png", 54, 174, 454, 310)
    c.setFillColor(PALE)
    c.setStrokeColor(LINE)
    c.roundRect(536, 164, 262, 330, 4, fill=1, stroke=1)
    contained_image(c, SCREEN / "city-detail.png", 546, 174, 242, 310)
    features = ["全国候选排名", "7/14/30 天概率", "趋势与八维拆解", "原因与贡献解释", "城市同屏对比", "历史回测", "风险预警", "去哪儿行动建议"]
    c.setFillColor(WHITE)
    c.setStrokeColor(LINE)
    c.roundRect(44, 92, W - 88, 54, 4, fill=1, stroke=1)
    for i, item in enumerate(features):
        x = 60 + (i % 4) * 184
        y = 123 if i < 4 else 102
        c.setFillColor(GREEN)
        c.circle(x, y + 1, 3, fill=1, stroke=0)
        c.setFillColor(INK)
        c.setFont("CN", 8)
        c.drawString(x + 9, y - 2, item)
    c.setFillColor(MUTED)
    c.setFont("CN", 7)
    c.drawString(44, 155, "图 2｜Web Dashboard 截图。页面所有结果均醒目标注“演示数据”。")
    c.showPage()


def draw_backtest(c: canvas.Canvas) -> None:
    page_header(c, 8, "07 · 回测与去哪儿落地价值", "先证明“提前发现”，再验证“业务可行动”")
    metric(c, 44, 420, 175, "Hit Rate@3", "100%", "模拟回测")
    metric(c, 229, 420, 175, "NDCG@3", "100%", "模拟回测")
    metric(c, 414, 420, 175, "平均提前量", "16 天", "三案例")
    metric(c, 599, 420, 198, "误报率@3", "22.2%", "模拟回测")
    c.setFillColor(PALE)
    c.rect(44, 232, 360, 160, fill=1, stroke=0)
    c.setFillColor(INK)
    c.setFont("CN-Bold", 11)
    c.drawString(62, 365, "图 3｜模拟案例提前量（单位：天）")
    for i, (city, days) in enumerate([("淄博", 18), ("哈尔滨", 18), ("天水", 12)]):
        y = 326 - i * 39
        c.setFillColor(MUTED)
        c.setFont("CN", 8.5)
        c.drawString(64, y + 4, city)
        c.setFillColor(HexColor("#dfe8e4"))
        c.rect(122, y, 220, 14, fill=1, stroke=0)
        c.setFillColor(GREEN)
        c.rect(122, y, 220 * days / 20, 14, fill=1, stroke=0)
        c.setFillColor(INK)
        c.setFont("CN-Bold", 8)
        c.drawString(350, y + 3, str(days))
    c.setFillColor(MUTED)
    c.setFont("CN", 7)
    c.drawString(62, 246, "数据说明：可复现模拟回测，仅验证流程，不代表真实业务效果。")
    card(c, 424, 282, 178, 110, "L1 观察", "建立词包、核验公开事件、补齐数据，避免对单一峰值过度反应。", "ACTION")
    card(c, 620, 282, 178, 110, "L2 验证", "小流量承接页、供给访谈、价格监控，验证旅游转化是否持续。", "ACTION")
    card(c, 424, 154, 178, 110, "L3 准备", "协调交通住宿、商户与客服预案，按窗口分阶段释放资源。", "ACTION")
    card(c, 620, 154, 178, 110, "风险护栏", "承载不足或负面抬升时，禁止集中引流、制造稀缺和未经核验承诺。", "GUARD", RED)
    c.setFillColor(DARK)
    c.rect(44, 92, W - 88, 44, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont("CN-Bold", 9.5)
    c.drawString(62, 108, "8-12 周试点目标：平均提前 ≥14 天 · Hit Rate@10 ≥60% · 人工研判耗时降低 50% · 高风险动作拦截 ≥80%")
    c.showPage()


def draw_compliance(c: canvas.Canvas) -> None:
    page_header(c, 9, "08 · 数据合规、风险控制与实施计划", "可信比“看起来准确”更重要")
    items = [
        ("授权与最小化", "只用政府开放、公开许可或业务授权的城市级聚合数据。"),
        ("演示隔离", "所有生成记录 is_synthetic=true，页面与材料持续提示非商业预测。"),
        ("防操纵", "跨源一致性、创作者多样性和异常模式联合判断，降低刷量影响。"),
        ("人工复核", "系统不自动投放预算、调价或处罚商户；高分只触发验证流程。"),
    ]
    for i, (title, body) in enumerate(items):
        y = 405 - i * 88
        c.setFillColor(PALE)
        c.roundRect(44, y, 350, 72, 3, fill=1, stroke=0)
        c.setFillColor(GREEN)
        c.setFont("CN-Bold", 10)
        c.drawString(60, y + 46, title)
        text_block(c, body, 60, y + 26, 315, 8, 12, MUTED, max_lines=2)
    c.setFillColor(INK)
    c.setFont("CN-Bold", 12)
    c.drawString(430, 470, "实施路线（12 周）")
    phases = [
        ("01", "口径与红线", "第 1-2 周"),
        ("02", "授权信号接入", "第 3-4 周"),
        ("03", "滚动回测校准", "第 5-7 周"),
        ("04", "影子测试与复盘", "第 8-12 周"),
    ]
    for i, (num, title, period) in enumerate(phases):
        y = 404 - i * 76
        c.setFillColor(DARK if i == 0 else WHITE)
        c.setStrokeColor(LINE)
        c.roundRect(430, y, 368, 58, 3, fill=1, stroke=1)
        c.setFillColor(GOLD if i == 0 else GREEN)
        c.setFont("CN-Bold", 9)
        c.drawString(448, y + 32, num)
        c.setFillColor(WHITE if i == 0 else INK)
        c.setFont("CN-Bold", 10)
        c.drawString(492, y + 31, title)
        c.setFillColor(HexColor("#b8cbc5") if i == 0 else MUTED)
        c.setFont("CN", 8)
        c.drawRightString(780, y + 31, period)
    c.setFillColor(INK)
    c.setFont("CN-Bold", 9.5)
    c.drawString(430, 116, "核心公开资料")
    refs = "文旅部《2024年文化和旅游发展统计公报》；中国旅游研究院《2024古镇旅游发展指数报告》；黑龙江省政府哈尔滨案例；天水市文旅局麻辣烫案例；Tourism Management 与 Data Science and Management 旅游需求预测论文。"
    text_block(c, refs, 430, 96, 368, 7.2, 11, MUTED, max_lines=3)
    c.setFillColor(DARK)
    c.rect(44, 68, W - 88, 30, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont("CN-Bold", 8.5)
    c.drawCentredString(W / 2, 79, "从热搜之后追流量，前移到热搜之前准备供给、承接需求、守住风险。")
    c.showPage()


def main() -> None:
    register_fonts()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUT), pagesize=(W, H), pageCompression=1)
    c.setTitle("CityPulse AI 开题补充材料")
    c.setAuthor("CityPulse AI 项目组")
    draw_cover(c)
    draw_problem(c)
    draw_cases(c)
    draw_data(c)
    draw_arch(c)
    draw_index(c)
    draw_product(c)
    draw_backtest(c)
    draw_compliance(c)
    c.save()
    print(OUT)


if __name__ == "__main__":
    main()

