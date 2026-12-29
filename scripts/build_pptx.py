"""Generate a clean 16:9 PPTX summary deck for Chapter 1.2 to upload to Google Drive.

Run:
    uv run --with python-pptx python scripts/build_pptx.py /path/to/output.pptx
"""

from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

BG_COLOR = RGBColor(11, 17, 32)       # #0b1120
CARD_COLOR = RGBColor(17, 24, 39)     # #111827
ACCENT = RGBColor(140, 214, 0)        # NVIDIA green
TEXT_MAIN = RGBColor(241, 245, 249)
TEXT_MUTED = RGBColor(148, 163, 184)

SLIDES = [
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
            "今日任务：在 Web Gemini 完成 1.2 答题与费曼复述 → 明日 06:30 自动预生成 1.3",
        ],
    ),
]


def build_pptx(out_path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    for tag, title, subtitle, bullets in SLIDES:
        slide = prs.slides.add_slide(blank_layout)
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = BG_COLOR

        # Top accent bar
        bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
        bar.fill.solid()
        bar.fill.fore_color.rgb = ACCENT
        bar.line.fill.background()

        # Tag
        tb_tag = slide.shapes.add_textbox(Inches(0.7), Inches(0.45), Inches(11.8), Inches(0.4))
        p_tag = tb_tag.text_frame.paragraphs[0]
        p_tag.text = tag
        p_tag.font.size = Pt(14)
        p_tag.font.bold = True
        p_tag.font.color.rgb = ACCENT

        # Title
        tb_title = slide.shapes.add_textbox(Inches(0.7), Inches(0.9), Inches(11.8), Inches(0.9))
        tf_title = tb_title.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = title
        p_title.font.size = Pt(30)
        p_title.font.bold = True
        p_title.font.color.rgb = TEXT_MAIN

        # Subtitle
        tb_sub = slide.shapes.add_textbox(Inches(0.7), Inches(1.8), Inches(11.8), Inches(0.5))
        tf_sub = tb_sub.text_frame
        tf_sub.word_wrap = True
        p_sub = tf_sub.paragraphs[0]
        p_sub.text = subtitle
        p_sub.font.size = Pt(16)
        p_sub.font.color.rgb = TEXT_MUTED

        # Card container
        card = slide.shapes.add_shape(1, Inches(0.7), Inches(2.45), Inches(11.9), Inches(4.4))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_COLOR
        card.line.color.rgb = RGBColor(51, 65, 85)

        tb_body = slide.shapes.add_textbox(Inches(1.0), Inches(2.7), Inches(11.3), Inches(3.9))
        tf_body = tb_body.text_frame
        tf_body.word_wrap = True
        for i, line in enumerate(bullets):
            p = tf_body.paragraphs[0] if i == 0 else tf_body.add_paragraph()
            p.text = f"•  {line}"
            p.font.size = Pt(19)
            p.font.color.rgb = TEXT_MAIN
            p.space_after = Pt(14)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"Generated PPTX: {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    dest = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("ch01-02-summary.pptx")
    build_pptx(dest)
