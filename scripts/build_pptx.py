"""Generate a clean 16:9 PPTX summary deck (Ch 1.2 / Ch 1.3) to upload to Google Drive.

Works in two modes:
  1. Preferred: uses `python-pptx` when installed.
  2. Offline fallback (no `python-pptx`): pass `--template /path/to/ref.pptx` (or a sibling
     reference deck) to populate slide XML entries cleanly using stdlib `zipfile` + XML escaping.

Run:
    uv run --offline python scripts/build_pptx.py ch01-03-summary.pptx --section 1.3 --template /tmp/ch01-02-ref.pptx
"""

from __future__ import annotations

import argparse
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.util import Inches, Pt
except ModuleNotFoundError:
    Presentation = None  # type: ignore[assignment]
    RGBColor = None  # type: ignore[assignment]
    Inches = None  # type: ignore[assignment]
    Pt = None  # type: ignore[assignment]

DECKS: dict[str, list[tuple[str, str, str, list[str]]]] = {
    "1.2": [
        (
            "第 1 章 · 第 2 节 每日总结（NCA 1.5 / 2.2 → NCP D06 / D10）",
            "为什么“99% 准确率”的机器人依然会撞毁？",
            "交叉验证（Cross-Validation）与统计评估指标体系 · 具身智能主线",
            [
                "热点倒挖：具身机械臂产线 98% 安全帧 vs 2% 碰撞帧 → 类别不平衡（Class Imbalance）下 Accuracy 失效",
                "增量公式：可信评估 = 1.1 隔离切分 + [分层 K 折交叉验证 + 任务对齐的分类/回归指标]",
                "双端联动：手机阅读请访问 GitHub Pages；本 PPTX 为 Google Drive 离线备份版",
            ],
        ),
        (
            "01 · 三集合分工与分层交叉验证",
            "小样本真机轨迹：从留出法升级到 Stratified K-Fold",
            "Training 学参数 · Validation/K-Fold 调超参数 · Test 锁死仅测一次",
            [
                "留出法（Hold-out）：2,000 条真机轨迹单次 80/20 切分方差大，换种子波动 ±8%",
                "K-Fold CV：均分 K 份轮流做验证，输出 均值 ± 标准差，不浪费昂贵真机数据",
                "Stratified K-Fold（分层 K 折）：强制每折保持 98:2 比例，防止某折 0 碰撞样本",
                "防数据泄露铁律：RobustScaler 必须包进 Pipeline，确保只在每折训练集内 .fit()",
            ],
        ),
        (
            "02 · 分类指标体系（机械臂碰撞预警）",
            "混淆矩阵、Precision / Recall / F1 与 PR-AUC",
            "漏报 FN = 机械臂撞毁（致命）；误报 FP = 虚惊停机（可容忍）",
            [
                "Precision = TP/(TP+FP) 控误报；Recall (TPR) = TP/(TP+FN) 控漏报（安全防撞首选）",
                "决策阈值（Decision Threshold）调低 → Recall 上升、Precision 下降",
                "F1 = 2PR/(P+R) 调和平均数（Harmonic Mean）向短板倾斜：P=1.0, R=0.02 → F1=0.039",
                "极端类别不平衡（正类 <1%）时庞大 TN 会让 ROC-AUC 虚高，须配合 PR-AUC",
            ],
        ),
        (
            "03 · 回归指标体系（夹爪目标夹持力预测）",
            "MSE / RMSE / MAE 与解释方差比例 R²",
            "同为 MAE = 1.0 N，模型乙因单帧 4 N 过冲捏碎易碎工件！",
            [
                "MSE = mean((y - y_hat)²)：平方重罚大误差，光滑可导适合做损失函数",
                "RMSE = sqrt(MSE)：保留重罚大误差特性，并将量纲拉回原始物理单位（牛顿 N）",
                "MAE = mean(|y - y_hat|)：线性误差，对偶发传感器随机坏点更稳健（Robust）",
                "R² = 1 - SS_res/SS_tot：衡量比“闭眼猜均值”多解释的方差比例（测试集可为负）",
            ],
        ),
        (
            "04 · 考场秒杀雷达与今日行动",
            "4 条直通 NCA / NCP 考场的决策铁律",
            "衔接第 9 章 ROUGE/METEOR（F1）与第 12 章 NeMo Guardrails（Recall vs FPR）",
            [
                "小样本 + 类别不平衡分类 → Stratified K-Fold + Pipeline + Recall / F1 / PR-AUC",
                "漏报代价极高（防撞、越狱拦截）→ 保 Recall；误报代价高（封号）→ 保 Precision",
                "回归厌恶偶发大过冲 → MSE/RMSE；抗离群坏点 → MAE；相对均值基线 → R²",
                "今日任务：完成 1.2 答题与费曼复述 → 解锁 1.3 神经网络与反向传播",
            ],
        ),
    ],
    "1.3": [
        (
            "第 1 章 · 第 3 节 每日总结（NCA 1.4 / 1.5 → NCP D01 / D05 / D07）",
            "为什么具身大模型微调会突然爆出 NaN？",
            "前向传播 · 激活函数 · 反向传播 · AdamW 优化器 · 迁移学习（具身智能主线）",
            [
                "热点倒挖：微调 VLA 具身模型常见 Loss 卡死不动或爆 NaN → 根因在激活、梯度传播与优化器",
                "增量公式：现代深度学习 = 1.1/1.2 线性拟合与评估 + [非线性激活 + 反向传播 + AdamW + 迁移学习]",
                "双端联动：手机阅读请访问 GitHub Pages；本 PPTX 为 Google Drive 离线备份版",
            ],
        ),
        (
            "01 · 前向传播与五大核心激活函数",
            "没有非线性激活，100 层依然等价于 1 层线性模型！",
            "W2(W1 x) = (W2 W1)x · 非线性让网络具备折弯决策边界的能力",
            [
                "Sigmoid（峰值导数 0.25）与 Tanh 两端饱和 → 深层易梯度消失（Vanishing Gradients）",
                "ReLU = max(0, z)：正半轴斜率恒为 1 加速收敛，但负区可能永久归零（Dying ReLU）",
                "GELU（BERT/GPT）与 SiLU/Swish（Llama/Nemotron SwiGLU）：平滑可导且负区微弱非零",
                "Softmax(z_i - max(z))：多分类与注意力输出概率，减最大值防 exp 上溢引发 NaN",
            ],
        ),
        (
            "02 · 反向传播与梯度消失 / 爆炸",
            "链式法则逐层追责：10 层 Sigmoid 连乘缩成 9.54e-7",
            "前向缓存激活值（Activation Memory）供反向复用 → 第 5 章 D07 显存账本伏笔",
            [
                "梯度消失：10 层 Sigmoid 最乐观仅 0.25¹⁰ ≈ 9.54×10⁻⁷，浅层权重学不动",
                "梯度爆炸：若连乘因子 1.5，10 层膨胀至 1.5¹⁰ ≈ 57.67，单步甩飞参数报 NaN",
                "微型手算（x=2, y=10, w1=0.5, w2=2）：η=0.1 过冲令 Loss 32→57.46；η=0.01 降至 21.71",
                "四大防线：ReLU/GELU/SiLU + 残差连接（+1 高速路）+ LayerNorm/RMSNorm + 梯度裁剪",
            ],
        ),
        (
            "03 · 优化器演化与迁移学习",
            "为什么 LLM 与 VLA 微调标配是 AdamW + 冻结底座？",
            "Adam = Momentum(m_t) + RMSProp(v_t) + 偏差修正 · AdamW 再把 L2 解耦",
            [
                "Adam + L2 隐患：λw 塞进梯度后会被 √v_t 缩放扭曲（g=0, lr=0.1, wd=0.1 首步误缩 0.10 而非 0.01）",
                "AdamW 解耦权重衰减：w ← (1 - ηλ)w - η·m̂/(√v̂+ε)，显存需额外存 m 与 v（FP32 共 8 B/param）",
                "迁移学习（特征提取）：小样本冻结预训练底座（requires_grad=False），仅训输出头抗过拟合",
                "全量/分层微调：样本充足时以低学习率（小 10–100×）微调，防范灾难性遗忘",
            ],
        ),
        (
            "04 · 考场秒杀雷达与今日行动",
            "4 条直通 NCA / NCP 考场的决策铁律",
            "衔接第 4 章 Transformer（SiLU/Softmax）、第 5 章 D07 显存与第 6 章 LoRA",
            [
                "无激活多层线性退化为单层；BERT/GPT 用 GELU，Llama/Nemotron 用 SiLU，多分类用稳定 Softmax",
                "Loss 爆 NaN → 梯度裁剪 + 降学习率 + Norm；浅层学不动 → 非饱和激活 + 残差 + Norm",
                "大模型微调优化器选 AdamW（记住解耦衰减 + 额外 8 B/param FP32 优化器状态）",
                "今日行动：Linear 提交 1.3 主测 + LR-0001/0002 间隔抽查 + 费曼复述 → 解锁 1.4 文本与 RAPIDS",
            ],
        ),
    ],
}


def build_with_python_pptx(slides: list[tuple[str, str, str, list[str]]], out_path: Path) -> None:
    bg_color = RGBColor(11, 17, 32)
    card_color = RGBColor(17, 24, 39)
    accent = RGBColor(140, 214, 0)
    text_main = RGBColor(241, 245, 249)
    text_muted = RGBColor(148, 163, 184)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    for tag, title, subtitle, bullets in slides:
        slide = prs.slides.add_slide(blank_layout)
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = bg_color

        bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()

        tb_tag = slide.shapes.add_textbox(Inches(0.7), Inches(0.45), Inches(11.8), Inches(0.4))
        p_tag = tb_tag.text_frame.paragraphs[0]
        p_tag.text = tag
        p_tag.font.size = Pt(14)
        p_tag.font.bold = True
        p_tag.font.color.rgb = accent

        tb_title = slide.shapes.add_textbox(Inches(0.7), Inches(0.9), Inches(11.8), Inches(0.9))
        tf_title = tb_title.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = title
        p_title.font.size = Pt(30)
        p_title.font.bold = True
        p_title.font.color.rgb = text_main

        tb_sub = slide.shapes.add_textbox(Inches(0.7), Inches(1.8), Inches(11.8), Inches(0.5))
        tf_sub = tb_sub.text_frame
        tf_sub.word_wrap = True
        p_sub = tf_sub.paragraphs[0]
        p_sub.text = subtitle
        p_sub.font.size = Pt(16)
        p_sub.font.color.rgb = text_muted

        card = slide.shapes.add_shape(1, Inches(0.7), Inches(2.45), Inches(11.9), Inches(4.4))
        card.fill.solid()
        card.fill.fore_color.rgb = card_color
        card.line.color.rgb = RGBColor(51, 65, 85)

        tb_body = slide.shapes.add_textbox(Inches(1.0), Inches(2.7), Inches(11.3), Inches(3.9))
        tf_body = tb_body.text_frame
        tf_body.word_wrap = True
        for i, line in enumerate(bullets):
            p = tf_body.paragraphs[0] if i == 0 else tf_body.add_paragraph()
            p.text = f"•  {line}"
            p.font.size = Pt(19)
            p.font.color.rgb = text_main
            p.space_after = Pt(14)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))


def _render_slide_xml(tag: str, title: str, subtitle: str, bullets: list[str]) -> bytes:
    paras = "".join(
        f'<a:p><a:pPr><a:spcAft><a:spcPts val="1400"/></a:spcAft>'
        f'<a:defRPr sz="1800"><a:solidFill><a:srgbClr val="F1F5F9"/></a:solidFill></a:defRPr></a:pPr>'
        f'<a:r><a:t>•  {escape(line)}</a:t></a:r></a:p>'
        for line in bullets
    )
    xml = (
        "<?xml version='1.0' encoding='UTF-8' standalone='yes'?>"
        '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="0B1120"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
        '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
        '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Rectangle 1"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
        '<p:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="12191695" cy="109728"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="8CD600"/></a:solidFill>'
        '<a:ln><a:noFill/></a:ln></p:spPr>'
        '<p:txBody><a:bodyPr rtlCol="0" anchor="ctr"/><a:lstStyle/><a:p><a:pPr algn="ctr"/></a:p></p:txBody></p:sp>'
        '<p:sp><p:nvSpPr><p:cNvPr id="3" name="TextBox 2"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        '<p:spPr><a:xfrm><a:off x="640080" y="411480"/><a:ext cx="10789920" cy="365760"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
        '<p:txBody><a:bodyPr wrap="square"><a:spAutoFit/></a:bodyPr><a:lstStyle/>'
        f'<a:p><a:pPr><a:defRPr sz="1400" b="1"><a:solidFill><a:srgbClr val="8CD600"/></a:solidFill></a:defRPr></a:pPr>'
        f'<a:r><a:t>{escape(tag)}</a:t></a:r></a:p></p:txBody></p:sp>'
        '<p:sp><p:nvSpPr><p:cNvPr id="4" name="TextBox 3"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        '<p:spPr><a:xfrm><a:off x="640080" y="822960"/><a:ext cx="10789920" cy="822960"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
        '<p:txBody><a:bodyPr wrap="square"><a:spAutoFit/></a:bodyPr><a:lstStyle/>'
        f'<a:p><a:pPr><a:defRPr sz="2800" b="1"><a:solidFill><a:srgbClr val="F1F5F9"/></a:solidFill></a:defRPr></a:pPr>'
        f'<a:r><a:t>{escape(title)}</a:t></a:r></a:p></p:txBody></p:sp>'
        '<p:sp><p:nvSpPr><p:cNvPr id="5" name="TextBox 4"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        '<p:spPr><a:xfrm><a:off x="640080" y="1645920"/><a:ext cx="10789920" cy="457200"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
        '<p:txBody><a:bodyPr wrap="square"><a:spAutoFit/></a:bodyPr><a:lstStyle/>'
        f'<a:p><a:pPr><a:defRPr sz="1500"><a:solidFill><a:srgbClr val="94A3B8"/></a:solidFill></a:defRPr></a:pPr>'
        f'<a:r><a:t>{escape(subtitle)}</a:t></a:r></a:p></p:txBody></p:sp>'
        '<p:sp><p:nvSpPr><p:cNvPr id="6" name="Rectangle 5"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
        '<p:spPr><a:xfrm><a:off x="640080" y="2240280"/><a:ext cx="10881360" cy="4023360"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="111827"/></a:solidFill>'
        '<a:ln><a:solidFill><a:srgbClr val="334155"/></a:solidFill></a:ln></p:spPr>'
        '<p:txBody><a:bodyPr rtlCol="0" anchor="ctr"/><a:lstStyle/><a:p><a:pPr algn="ctr"/></a:p></p:txBody></p:sp>'
        '<p:sp><p:nvSpPr><p:cNvPr id="7" name="TextBox 6"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        '<p:spPr><a:xfrm><a:off x="914400" y="2468880"/><a:ext cx="10332720" cy="3566160"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square"><a:spAutoFit/></a:bodyPr><a:lstStyle/>{paras}</p:txBody></p:sp>'
        '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'
    )
    data = xml.encode("utf-8")
    ET.fromstring(data)  # Validate well-formed XML
    return data


def build_from_template(
    slides: list[tuple[str, str, str, list[str]]],
    template_path: Path,
    out_path: Path,
) -> None:
    if not template_path.exists():
        raise RuntimeError(f"python-pptx unavailable and template PPTX not found: {template_path}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(template_path, "r") as zin, zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        names = zin.namelist()
        expected_slides = {f"ppt/slides/slide{i}.xml": s for i, s in enumerate(slides, start=1)}
        for name in names:
            if name in expected_slides:
                zout.writestr(name, _render_slide_xml(*expected_slides[name]))
            else:
                zout.writestr(name, zin.read(name))
        # Verify every XML part parses cleanly
        missing = [k for k in expected_slides if k not in names]
        if missing:
            raise RuntimeError(f"Template PPTX missing expected slide slots: {missing}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build 16:9 summary PPTX deck.")
    parser.add_argument("output", nargs="?", default="ch01-03-summary.pptx", help="Output .pptx path.")
    parser.add_argument("--section", default="1.3", choices=sorted(DECKS.keys()), help="Section deck to build.")
    parser.add_argument("--template", default="", help="Reference .pptx template for offline stdlib fallback.")
    args = parser.parse_args()

    out_path = Path(args.output)
    slides = DECKS[args.section]
    if Presentation is not None:
        build_with_python_pptx(slides, out_path)
    elif args.template:
        build_from_template(slides, Path(args.template), out_path)
    else:
        raise RuntimeError("Neither `python-pptx` nor `--template <ref.pptx>` is available.")
    print(f"Generated PPTX ({args.section}): {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
