from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


PROJECT_ROOT = Path(r"D:\srt2026\teacher_student")
SRC = PROJECT_ROOT / "src"
OUTPUT_ROOT = PROJECT_ROOT / "outputs" / "project_report_20260614"
FINAL = OUTPUT_ROOT / "final"
WORK = OUTPUT_ROOT / "work"
ASSETS = WORK / "assets"
PPT_WORKSPACE = OUTPUT_ROOT / "ppt_workspace"
PPT_SLIDES = PPT_WORKSPACE / "slides"
PPT_PREVIEW = PPT_WORKSPACE / "preview"
PPT_LAYOUT = PPT_WORKSPACE / "layout"

TRAIN_RUN = SRC / "result" / "train" / "brats2018_20cases_gpu_20260614_100050"
TEST_RUN = SRC / "result" / "test" / "brats2018_20cases_gpu_20260614_100050_20260614_124218"


def ensure_dirs():
    for path in (FINAL, WORK, ASSETS, PPT_WORKSPACE, PPT_SLIDES, PPT_PREVIEW, PPT_LAYOUT):
        path.mkdir(parents=True, exist_ok=True)


def read_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def read_csv(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append(row)
    return rows


def fnum(value, digits=4):
    try:
        value = float(value)
    except Exception:
        return str(value)
    if not math.isfinite(value):
        return "inf"
    return f"{value:.{digits}f}"


def load_project_facts():
    train_info = read_json(TRAIN_RUN / "run_info.json")
    test_info = read_json(TEST_RUN / "test_info.json")
    test_rows = read_csv(TEST_RUN / "results.csv")
    return train_info, test_info, test_rows


def make_pipeline_diagram(path: Path):
    img = Image.new("RGB", (1800, 520), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    font_title = font(28, bold=True)
    font_box = font(20, bold=True)
    font_small = font(15)
    draw.text((900, 45), "End-to-end technical pipeline", anchor="mm", font=font_title, fill="#0B2545")
    boxes = [
        ("BraTS files", "Flair/T2/T1/T1c + seg"),
        ("Case discovery", "recursive scan + modality map"),
        ("Preprocess", "resize/crop, normalize, one-hot"),
        ("tf.data", "batch, shuffle, augment, prefetch"),
        ("HTS-Net", "MGM + CMFM + decoder"),
        ("Outputs", "model, CSV, JSON, PNG charts"),
    ]
    x_positions = np.linspace(170, 1630, len(boxes))
    y = 270
    for i, ((title, subtitle), x) in enumerate(zip(boxes, x_positions)):
        x = int(x)
        draw.rounded_rectangle((x - 115, y - 78, x + 115, y + 78), radius=12, fill="#E8EEF5", outline="#2E74B5", width=3)
        draw.text((x, y - 20), title, anchor="mm", font=font_box, fill="#0B2545")
        draw.text((x, y + 28), subtitle, anchor="mm", font=font_small, fill="#27364A")
        if i < len(boxes) - 1:
            x2 = int(x_positions[i + 1])
            draw.line((x + 125, y, x2 - 130, y), fill="#2E74B5", width=4)
            draw.polygon([(x2 - 130, y), (x2 - 148, y - 10), (x2 - 148, y + 10)], fill="#2E74B5")
    img.save(path)


def make_architecture_diagram(path: Path):
    img = Image.new("RGB", (1800, 680), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    font_title = font(28, bold=True)
    font_box = font(19, bold=True)
    font_small = font(16)
    draw.text((900, 52), "HTS-Net implementation overview", anchor="mm", font=font_title, fill="#111827")
    modalities = ["Flair", "T2", "T1", "T1c"]
    colors = ["#DDEBFF", "#E5F4E3", "#FFF1D6", "#FDE2E2"]
    y_positions = [170, 280, 390, 500]
    for mod, color, y in zip(modalities, colors, y_positions):
        draw.rounded_rectangle((70, y - 40, 250, y + 40), radius=10, fill=color, outline="#6B7280", width=2)
        draw.text((160, y), mod, anchor="mm", font=font_box, fill="#111827")
        draw.rounded_rectangle((350, y - 42, 610, y + 42), radius=10, fill="#F3F4F6", outline="#4B5563", width=2)
        draw.text((480, y - 10), "encoder + residual", anchor="mm", font=font_small, fill="#111827")
        draw.text((480, y + 15), "dilated block", anchor="mm", font=font_small, fill="#111827")
        arrow(draw, 250, y, 350, y, "#4B5563")
    draw.rounded_rectangle((780, 155, 1050, 330), radius=14, fill="#E0F2FE", outline="#0369A1", width=3)
    multiline_center(draw, (915, 242), ["MGM", "teacher-student", "modality guidance"], [font_box, font_small, font_small], "#075985")
    draw.rounded_rectangle((780, 385, 1050, 540), radius=14, fill="#ECFDF5", outline="#047857", width=3)
    multiline_center(draw, (915, 462), ["CMFM", "adaptive cross-modal", "fusion weights"], [font_box, font_small, font_small], "#065F46")
    draw.rounded_rectangle((1220, 300, 1455, 425), radius=14, fill="#F5F3FF", outline="#6D28D9", width=3)
    multiline_center(draw, (1338, 362), ["decoder", "upsampling + refine"], [font_box, font_small], "#4C1D95")
    draw.rounded_rectangle((1580, 300, 1690, 425), radius=14, fill="#FEF2F2", outline="#B91C1C", width=3)
    multiline_center(draw, (1635, 362), ["softmax", "seg"], [font_small, font_small], "#7F1D1D")
    for y in y_positions:
        arrow(draw, 610, y, 780, 242, "#6B7280")
        arrow(draw, 610, y, 780, 462, "#6B7280")
    arrow(draw, 1050, 462, 1220, 362, "#047857")
    arrow(draw, 1455, 362, 1580, 362, "#6D28D9")
    img.save(path)


def make_results_chart(path: Path, metrics: dict):
    img = Image.new("RGB", (1500, 560), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    font_title = font(25, bold=True)
    font_label = font(18, bold=True)
    font_small = font(15)
    regions = ["WT", "TC", "ET"]
    dsc = [metrics[f"{r}_DSC"] for r in regions]
    hd95 = [metrics[f"{r}_HD95"] for r in regions]
    colors = ["#2563EB", "#16A34A", "#DC2626"]
    draw.text((375, 45), "Mean DSC (higher is better)", anchor="mm", font=font_title, fill="#111827")
    draw.text((1125, 45), "Mean HD95 (lower is better)", anchor="mm", font=font_title, fill="#111827")
    draw_bars(draw, 120, 110, 630, 400, regions, dsc, 1.0, colors, font_label, font_small)
    draw_bars(draw, 870, 110, 630, 400, regions, hd95, max(hd95) * 1.15, colors, font_label, font_small)
    img.save(path)


def font(size: int, bold=False):
    candidates = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except Exception:
            continue
    return ImageFont.load_default()


def arrow(draw, x1, y1, x2, y2, color):
    draw.line((x1, y1, x2, y2), fill=color, width=4)
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 14
    p1 = (x2, y2)
    p2 = (x2 - size * math.cos(angle - 0.5), y2 - size * math.sin(angle - 0.5))
    p3 = (x2 - size * math.cos(angle + 0.5), y2 - size * math.sin(angle + 0.5))
    draw.polygon([p1, p2, p3], fill=color)


def multiline_center(draw, center, lines, fonts, fill):
    x, y = center
    heights = [draw.textbbox((0, 0), line, font=f)[3] for line, f in zip(lines, fonts)]
    total = sum(heights) + (len(lines) - 1) * 8
    current = y - total / 2
    for line, f, h in zip(lines, fonts, heights):
        draw.text((x, current + h / 2), line, anchor="mm", font=f, fill=fill)
        current += h + 8


def draw_bars(draw, x, y, w, h, labels, values, max_value, colors, font_label, font_small):
    axis_y = y + h
    draw.line((x, axis_y, x + w, axis_y), fill="#64748B", width=2)
    for i in range(5):
        yy = y + h - i * h / 4
        draw.line((x, yy, x + w, yy), fill="#E2E8F0", width=1)
    bar_w = 90
    gap = (w - len(values) * bar_w) / (len(values) + 1)
    for i, (label, value, color) in enumerate(zip(labels, values, colors)):
        bx = x + gap + i * (bar_w + gap)
        bh = h * (float(value) / max_value)
        draw.rounded_rectangle((bx, axis_y - bh, bx + bar_w, axis_y), radius=6, fill=color)
        draw.text((bx + bar_w / 2, axis_y - bh - 20), f"{float(value):.3f}", anchor="mm", font=font_small, fill="#111827")
        draw.text((bx + bar_w / 2, axis_y + 28), label, anchor="mm", font=font_label, fill="#111827")


def make_assets(train_info, test_info):
    pipeline = ASSETS / "pipeline.png"
    architecture = ASSETS / "architecture.png"
    results = ASSETS / "results_chart.png"
    make_pipeline_diagram(pipeline)
    make_architecture_diagram(architecture)
    make_results_chart(results, test_info["metrics"])
    return {
        "pipeline": pipeline,
        "architecture": architecture,
        "results": results,
        "training_loss": TRAIN_RUN / "images" / "training_loss.png",
        "validation_preview": TRAIN_RUN / "images" / "validation_preview.png",
        "metrics_summary": TEST_RUN / "images" / "metrics_summary.png",
        "metrics_per_case": TEST_RUN / "images" / "metrics_per_case.png",
        "metrics_distribution": TEST_RUN / "images" / "metrics_distribution.png",
        "prediction_preview": TEST_RUN / "images" / "batch0_item0.png",
    }


def set_run_font(run, name="Microsoft YaHei", size=None, bold=None, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        set_run_font(run, size={1: 16, 2: 13, 3: 12}.get(level, 11), bold=True, color="2E74B5" if level < 3 else "1F4D78")
    return p


def add_para(doc, text="", bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix and text.startswith(bold_prefix):
        r1 = p.add_run(bold_prefix)
        set_run_font(r1, bold=True)
        r2 = p.add_run(text[len(bold_prefix):])
        set_run_font(r2)
    else:
        r = p.add_run(text)
        set_run_font(r)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    for run in p.runs:
        set_run_font(run)
    run = p.add_run(text)
    set_run_font(run)
    return p


def add_number(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_run_font(run)
    return p


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = False
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        set_cell_shading(cell, "F2F4F7")
        p = cell.paragraphs[0]
        r = p.add_run(str(h))
        set_run_font(r, bold=True)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        if widths:
            cell.width = Inches(widths[i])
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(value))
            set_run_font(r, size=9.5)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if widths:
                cells[i].width = Inches(widths[i])
    doc.add_paragraph()
    return table


def add_image(doc, path, caption, width=6.3):
    if path.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(path), width=Inches(width))
        c = doc.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = c.add_run(caption)
        set_run_font(r, size=9, color="555555")


def build_docx(train_info, test_info, test_rows, assets):
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    styles = doc.styles
    styles["Normal"].font.name = "Microsoft YaHei"
    styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    styles["Normal"].font.size = Pt(11)

    header = section.header.paragraphs[0]
    header.text = "HTS-Net BraTS 项目完整技术与工程报告"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        set_run_font(run, size=9, color="666666")

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("HTS-Net BraTS 脑肿瘤分割项目完整报告")
    set_run_font(r, size=22, bold=True, color="0B2545")
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = subtitle.add_run("技术实现分析 + 代码工程实现说明")
    set_run_font(r, size=13, color="555555")
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = meta.add_run("项目路径：D:\\srt2026\\teacher_student | 生成日期：2026-06-14")
    set_run_font(r, size=10, color="555555")
    doc.add_paragraph()
    add_image(doc, assets["pipeline"], "图 1：项目端到端技术流程", width=6.4)

    add_heading(doc, "报告摘要", 1)
    add_para(doc, "本项目围绕 BraTS 脑肿瘤分割任务，使用 TensorFlow/Keras 复现并工程化实现了一个 HTS-Net 风格的 3D 多模态分割网络。系统支持 BraTS 结构化 NIfTI 病例、HDF5 切片数据、本地 CPU 快速验证、AutoDL GPU 正式训练、模型测试评估、单病例推理和 Streamlit 可视化入口。")
    add_para(doc, "从运行证据看，最近一次 GPU 实验发现 285 个带标签病例，选择 250 个病例，按 80/20 切分为 200 个训练样本和 50 个验证样本，训练 20 轮，最佳验证损失为 0.3993。本地 20 个带标签病例测试中，平均 WT_DSC=0.8098、TC_DSC=0.6620、ET_DSC=0.5331。")
    add_para(doc, "需要注意：本地测试的 20 个病例来自项目子集，可能与云端训练数据存在重叠，因此该指标更适合作为工程流程与模型拟合效果验证，不能完全等价于独立测试集泛化指标。")

    add_heading(doc, "一、技术方面：从数据读取到验证完成", 1)
    add_heading(doc, "1. 任务目标与输入输出定义", 2)
    add_para(doc, "任务是对 BraTS 多模态脑 MRI 进行三维肿瘤区域分割。输入为四个模态：Flair、T2、T1、T1c；输出为四类体素级概率图：背景、肿瘤类别 1、类别 2、类别 3。代码中会将 BraTS 原始标签值 4 映射到内部类别 3，以保持类别索引连续。")
    add_bullet(doc, "WT（Whole Tumor）：seg > 0，代表整体肿瘤。")
    add_bullet(doc, "TC（Tumor Core）：seg == 1 或 seg == 3，代表肿瘤核心。")
    add_bullet(doc, "ET（Enhancing Tumor）：seg == 3，代表增强肿瘤。")

    add_heading(doc, "2. 数据集识别与病例发现", 2)
    add_para(doc, "数据读取由 `datasets/brats_dataset.py` 实现。`discover_cases()` 会递归扫描 `data_root`，优先识别 HDF5 切片形式；如果没有 HDF5，则扫描 `.nii`、`.nii.gz`、`.npy`、`.npz`。每个病例目录必须包含四个模态文件和一个标签文件，标签文件通过文件名中的 `seg`、`label`、`mask`、`gt` 等关键词识别。")
    add_para(doc, "这意味着云端直接上传完整 BraTS 2018 根目录时，程序会自动递归发现 `MICCAI_BraTS_2018_Data_Training` 中带 seg 标签的病例；官方 Validation 部分通常缺少 seg 标签，因此不会被训练代码当作监督训练病例。")
    add_table(doc, ["数据来源", "代码识别方式", "用途"], [
        ["BraTS Training", "四模态 + seg 标签齐全", "可训练、可验证、可自行切分测试"],
        ["BraTS Validation", "通常无 seg 标签", "可推理展示，不能本地计算 DSC/HD95"],
        ["src/data/brats2018_20cases", "20 个带标签病例子集", "本地测试、流程验证、指标演示"],
        ["src/data/mini_brats", "HDF5 切片数据", "快速 CPU smoke test"],
    ], widths=[1.7, 2.2, 2.3])

    add_heading(doc, "3. 预处理流程", 2)
    add_para(doc, "读取 NIfTI 时优先使用 nibabel；如果启用 N4 bias correction 或 nibabel 读取失败，则使用 SimpleITK。体数据进入网络前会进行空间尺寸统一，支持 `resize` 和 `crop_or_pad` 两种模式。正式 GPU 配置使用 `resize` 将病例缩放到 128x128x128。")
    add_bullet(doc, "模态映射：文件名中包含 flair/t2/t1/t1ce 或 t1c 时映射到统一模态名。")
    add_bullet(doc, "空间处理：`resize_to_shape()` 使用 scipy.ndimage.zoom；标签使用 nearest order=0，图像使用线性 order=1。")
    add_bullet(doc, "强度归一化：`normalize_nonzero()` 只在非零脑区计算均值和标准差，背景保持为 0。")
    add_bullet(doc, "标签处理：标签被缩放/裁剪后转为 int，4 -> 3，再裁剪到 `[0, num_classes-1]`，最后 one-hot。")
    add_bullet(doc, "增强：训练集可随机沿 0/1 空间轴翻转，验证/测试不增强。")

    add_heading(doc, "4. tf.data 数据流", 2)
    add_para(doc, "`make_dataset()` 将病例列表按 `dataset_fraction` 和 `max_cases` 截取后，再按照 `validation_split` 切分训练集与验证集。真实病例通过 `tf.data.Dataset.from_generator` 惰性加载；训练时可 shuffle、map 增强、repeat、batch、prefetch。测试评估由新增的 `make_eval_dataset()` 负责，直接按病例数量或 all 选择测试病例，不再误用验证切分。")
    add_table(doc, ["阶段", "数据函数", "关键参数", "输出"], [
        ["训练", "make_dataset", "dataset_fraction, max_cases, validation_split, augmentation, repeat", "train_ds, val_ds, metadata"],
        ["测试", "make_eval_dataset", "case_count/all, max_cases, preprocess_mode", "eval_ds, case_ids, metadata"],
        ["推理", "load_image", "case_dir, modalities, patch_size", "单病例 4D 输入张量"],
    ], widths=[1.1, 1.6, 2.6, 1.3])

    add_heading(doc, "5. 模型结构：HTS-Net 风格多模态 3D 分割网络", 2)
    add_para(doc, "模型入口在 `models/hts_net.py`。网络要求输入模态顺序固定为 Flair、T2、T1、T1c。输入张量按通道切成四个单模态分支，每个模态经过独立编码器层。编码器层由 Conv3D、InstanceNormalization、LeakyReLU 和 residual dilated block 构成。")
    add_image(doc, assets["architecture"], "图 2：HTS-Net 实现结构概览", width=6.4)
    add_bullet(doc, "InstanceNormalization：对每个样本、每个通道在 3D 空间维度上计算均值/方差，适合 batch_size=1 的 3D 医学图像训练。")
    add_bullet(doc, "Residual dilated block：使用 dilation_rate=2 的 3D 卷积扩大感受野，并用残差连接缓解深层训练困难。")
    add_bullet(doc, "Downsample/Upsample：下采样用 stride=2 卷积，上采样用 UpSampling3D + 1x1 卷积投影。")
    add_bullet(doc, "Deep supervision：多个解码层输出被上采样到原尺度后相加，再经过 softmax 得到最终分割概率。")

    add_heading(doc, "6. MGM 与 CMFM 模块", 2)
    add_para(doc, "MGM（modality guidance module）体现 teacher-student 思路：Flair 和 T1c 被视为 teacher 模态，先经过通道注意力增强；T2 通过 Flair 引导，T1 通过 T1c 引导。具体实现包括 GlobalMaxPooling3D、两层 Dense 生成 sigmoid attention，再进行特征缩放和残差增强。")
    add_para(doc, "CMFM（cross-modal fusion module）将四模态特征和可选上采样特征统一投影到相同通道数，拼接形成上下文，再为每个输入特征计算 1 通道 score map，经 Softmax 得到体素级融合权重。最终加权后的多模态特征拼接并通过 1x1 Conv3D 输出融合特征。")

    add_heading(doc, "7. 损失函数与评价指标", 2)
    add_para(doc, "`losses/dice_loss.py` 提供 soft Dice loss 和 Dice + categorical cross entropy 组合损失。训练配置当前使用 `loss: dice`。指标层面，测试阶段计算 WT/TC/ET 三个 BraTS 区域的 DSC 和 HD95。HD95 依赖 medpy.metric.binary.hd95；当预测或标签为空时，会返回 0、inf 或 nan，并在 JSON 保存时做安全转换。")
    add_table(doc, ["指标", "含义", "方向"], [
        ["DSC", "预测区域与真实区域的 Dice overlap", "越高越好，1 为完全重合"],
        ["HD95", "95% Hausdorff distance", "越低越好，对边界离群点更稳健"],
        ["val_loss", "验证集 soft Dice loss", "越低越好，用于 best_model 保存"],
    ], widths=[1.2, 3.4, 1.6])

    add_heading(doc, "8. 训练流程", 2)
    add_para(doc, "`train.py` 是训练入口。它读取 YAML 配置，设置随机种子，配置 GPU memory growth，提示用户输入训练数据比例，创建带时间戳的训练目录，保存 run_config.yaml，构建数据集和模型，然后用 Adam 优化器训练。")
    add_bullet(doc, "ModelCheckpoint：监控 val_loss，只保存最佳 `best_model.keras`。")
    add_bullet(doc, "ReduceLROnPlateau：验证损失停滞时学习率乘 0.5，最低 1e-7。")
    add_bullet(doc, "EarlyStopping：patience=50，并恢复最佳权重。")
    add_bullet(doc, "CSVLogger：保存每轮训练日志。")
    add_bullet(doc, "训练结束：保存 last_model.keras、training_loss.png、validation_preview.png 和 run_info.json。")
    add_table(doc, ["最近 GPU 实验字段", "值"], [
        ["discovered_cases", train_info["discovered_cases"]],
        ["selected_cases", train_info["selected_cases"]],
        ["train_samples / val_samples", f"{train_info['train_samples']} / {train_info['val_samples']}"],
        ["epochs", train_info["epochs"]],
        ["patch_size", train_info["patch_size"]],
        ["final_loss / final_val_loss", f"{fnum(train_info['final_loss'])} / {fnum(train_info['final_val_loss'])}"],
        ["best_val_loss", fnum(train_info["best_val_loss"])],
    ], widths=[2.4, 3.8])
    add_image(doc, assets["training_loss"], "图 3：最近 GPU 训练 loss 曲线", width=5.9)

    add_heading(doc, "9. 测试、验证与推理", 2)
    add_para(doc, "`test.py` 加载训练目录中的 run_config.yaml，并保留测试配置中的 data_root、max_cases、test_case_count、test_result_root 等测试侧参数。随后通过 `make_eval_dataset()` 创建测试集，加载 best_model.keras，逐病例计算 WT/TC/ET 的 DSC 和 HD95，输出 results.csv、test_info.json 和图表。")
    add_para(doc, "`infer.py` 用于无标签单病例推理。它从 case_dir 中寻找四个模态文件，调用 `load_image()` 预处理后加载模型进行 predict，最终保存 `.npy` 预测标签体。")
    add_image(doc, assets["metrics_summary"], "图 4：测试指标汇总图", width=5.8)
    add_image(doc, assets["prediction_preview"], "图 5：测试预测预览图", width=6.4)

    add_heading(doc, "10. 实验结果与解释", 2)
    metrics = test_info["metrics"]
    add_table(doc, ["区域", "DSC", "HD95"], [
        ["WT", fnum(metrics["WT_DSC"]), fnum(metrics["WT_HD95"])],
        ["TC", fnum(metrics["TC_DSC"]), fnum(metrics["TC_HD95"])],
        ["ET", fnum(metrics["ET_DSC"]), fnum(metrics["ET_HD95"])],
    ], widths=[1.2, 2.2, 2.2])
    et_zero = sum(1 for row in test_rows if float(row["ET_DSC"]) == 0.0)
    add_para(doc, f"在本地 20 个病例测试中，WT_DSC 达到 0.8098，说明整体肿瘤区域已经具备较好的主体定位能力；TC_DSC 为 0.6620，属于中等偏好；ET_DSC 为 0.5331，但有 {et_zero} 个病例 ET_DSC 为 0，说明增强肿瘤区域仍不稳定。")
    add_para(doc, "此外，ET_HD95 的平均值只统计有限值，遇到 inf 会被排除，因此 ET_HD95=3.2031 可能偏乐观。正式论文或答辩中，应明确区分训练集、验证集、独立测试集，避免把训练重叠病例的表现当作泛化指标。")

    add_heading(doc, "11. 主要第三方库及作用", 2)
    add_table(doc, ["库", "用途"], [
        ["TensorFlow/Keras", "模型搭建、训练、推理、tf.data 流水线"],
        ["NumPy", "数组处理、标签转换、指标计算"],
        ["SciPy", "三维 resize/zoom"],
        ["nibabel", "读取 NIfTI 医学影像"],
        ["SimpleITK", "备用读取与可选 N4 bias correction"],
        ["h5py", "读取 mini_brats HDF5 切片"],
        ["medpy", "HD95 指标计算"],
        ["matplotlib", "训练曲线、预测预览、指标图表"],
        ["PyYAML", "配置文件读取和保存"],
        ["Streamlit", "可视化入口界面"],
    ], widths=[1.8, 4.4])

    doc.add_section(WD_SECTION.NEW_PAGE)
    add_heading(doc, "二、代码工程方面：项目如何实现与组织", 1)
    add_heading(doc, "1. 工程目录职责", 2)
    add_table(doc, ["目录/文件", "职责"], [
        ["src/train.py", "训练入口，配置解析、数据集构建、模型训练、保存训练产物"],
        ["src/test.py", "测试评估入口，加载模型，计算 DSC/HD95，输出 CSV/JSON/PNG"],
        ["src/infer.py", "单病例无标签推理入口，输出预测 npy"],
        ["src/datasets/", "BraTS/HDF5 数据发现、读取、预处理、tf.data 构建"],
        ["src/models/", "HTS-Net、MGM、CMFM、基础 3D block"],
        ["src/losses/", "Dice loss 与 Dice+CE loss"],
        ["src/utils/", "配置、IO、指标、随机种子、可视化工具"],
        ["src/configs/", "CPU/GPU 训练配置与 test_cpu/test_gpu 测试配置"],
        ["app/", "Streamlit 可视化入口，只调用现有脚本，不侵入 src 训练代码"],
    ], widths=[2.0, 4.2])

    add_heading(doc, "2. 配置系统", 2)
    add_para(doc, "配置文件采用 YAML。`utils/config.py` 中 `load_config()` 读取配置并推导 `_project_root`；`project_path()` 统一处理相对路径和绝对路径。训练时配置控制 data_root、patch_size、batch_size、epochs、base_channels、num_levels、learning_rate、loss、augmentation、max_cases、dataset_fraction、validation_split 等参数。")
    add_para(doc, "测试配置被单独放到 `configs/test_cpu/` 和 `configs/test_gpu/`，用于避免测试逻辑直接混用训练配置。测试脚本会在加载训练 run_config 后，用当前测试配置覆盖 data_root、max_cases、test_case_count、test_result_root 等字段，确保本地测试云端模型时不会被云端路径污染。")

    add_heading(doc, "3. 运行产物管理", 2)
    add_para(doc, "训练结果按 `result/train/<run_name>_<timestamp>` 保存，测试结果按 `result/test/<train_run_name>_<test_timestamp>` 保存。每次运行都保留结构化元数据，便于后续报告、可视化 App 和 Git 管理。")
    add_table(doc, ["产物", "位置", "说明"], [
        ["best_model.keras", "训练目录", "val_loss 最优模型"],
        ["last_model.keras", "训练目录", "训练结束模型"],
        ["training_log.csv", "训练目录", "每轮 loss/val_loss/learning_rate"],
        ["run_info.json", "训练目录", "训练环境、数据规模、指标、路径"],
        ["results.csv", "测试目录", "逐病例 WT/TC/ET 指标"],
        ["test_info.json", "测试目录", "测试配置、病例列表、平均指标、图表路径"],
        ["images/*.png", "训练/测试目录", "loss 曲线、预测预览、指标图表"],
    ], widths=[1.8, 1.6, 2.8])

    add_heading(doc, "4. Streamlit 可视化入口", 2)
    add_para(doc, "新增 `app/` 是独立可视化入口，不修改 src 内训练/测试/推理代码。界面通过 services 层扫描模型、读取 JSON/CSV/图片，并用 subprocess 调用已有 `test.py` 和 `infer.py`。")
    add_bullet(doc, "`app/services/paths.py`：集中维护项目根、src、训练目录、测试目录、配置目录、输出目录。")
    add_bullet(doc, "`app/services/readers.py`：读取 run_info/test_info/results.csv 和图片列表。")
    add_bullet(doc, "`app/services/runners.py`：封装 subprocess 调用 test.py/infer.py。")
    add_bullet(doc, "`app/app.py`：提供模型选择、测试评估、单病例推理、历史结果四个页面。")

    add_heading(doc, "5. Git 与文件管理", 2)
    add_para(doc, "项目根目录已初始化本地 Git，并完成首次提交。`.gitignore` 排除了数据集、模型权重、训练/测试结果、outputs、IDE 配置和 Python 缓存，避免把大文件或生成文件纳入版本管理。")
    add_para(doc, "当前适合的工程节奏是：代码和配置进入 Git；数据、模型和结果留在本地/云端路径；重要实验通过 run_info.json 和 test_info.json 记录，必要时可将关键指标摘录进报告而不是直接提交大文件。")

    add_heading(doc, "6. 工程优点、限制与改进建议", 2)
    add_bullet(doc, "优点：模块边界清楚，数据、模型、训练、测试、推理、可视化分层明确；配置驱动，便于 CPU/GPU 切换；运行产物结构化，便于追踪实验。")
    add_bullet(doc, "限制：当前数据切分按病例排序前 N 截取，缺少固定随机/分层 train-val-test manifest；本地 20 例测试可能与训练集重叠；App 首版日志非实时流式。")
    add_bullet(doc, "建议：增加固定病例划分文件；在云端 285 例中预留独立测试集；完善 ET 小目标类别的 loss 权重或采样策略；在 App 中加入模型对比和测试报告导出。")

    add_heading(doc, "附录：推荐运行命令", 1)
    add_para(doc, "训练：")
    add_para(doc, "python train.py --config configs/brats2018_20cases_gpu.yaml")
    add_para(doc, "测试：")
    add_para(doc, "python test.py --config configs/test_gpu/brats2018_20cases.yaml --run_dir result/train/brats2018_20cases_gpu_20260614_100050")
    add_para(doc, "Streamlit 可视化入口：")
    add_para(doc, "D:\\code\\miniconda\\envs\\srt2026\\python.exe -m streamlit run app\\app.py")

    out = FINAL / "HTS-Net_BraTS项目完整技术与工程报告.docx"
    doc.save(out)
    return out


def js_string(text: str) -> str:
    return json.dumps(text, ensure_ascii=False)


def slide_module(index: int, title: str, kicker: str, body: list[str], metric_boxes=None, image=None, dark=False) -> str:
    bg = "#0B1220" if dark else "#F8FAFC"
    title_color = "#F8FAFC" if dark else "#0F172A"
    body_color = "#CBD5E1" if dark else "#334155"
    accent = "#38BDF8" if dark else "#2563EB"
    lines = [
        "export async function slide%02d(presentation, ctx) {" % index,
        "  const slide = presentation.slides.add();",
        f"  ctx.addShape(slide, {{ x: 0, y: 0, w: 1280, h: 720, fill: '{bg}', line: ctx.line() }});",
        f"  ctx.addText(slide, {{ name: 'kicker-{index:02d}-label', text: {js_string(kicker)}, x: 60, y: 38, w: 360, h: 28, fontSize: 15, bold: true, color: '{accent}', insets: {{ left: 0, right: 0, top: 0, bottom: 0 }} }});",
        f"  ctx.addText(slide, {{ text: {js_string(title)}, x: 60, y: 78, w: 930, h: 96, fontSize: 38, bold: true, color: '{title_color}', insets: {{ left: 0, right: 0, top: 0, bottom: 0 }} }});",
    ]
    y = 190
    for bullet in body:
        lines.append(f"  ctx.addText(slide, {{ text: {js_string('• ' + bullet)}, x: 75, y: {y}, w: 720, h: 44, fontSize: 21, color: '{body_color}', insets: {{ left: 0, right: 0, top: 0, bottom: 0 }} }});")
        y += 50
    if metric_boxes:
        x = 60
        for label, value, note in metric_boxes:
            lines.append(f"  ctx.addShape(slide, {{ x: {x}, y: 535, w: 260, h: 110, fill: '#E0F2FE', line: {{ style: 'solid', fill: '#7DD3FC', width: 1 }} }});")
            lines.append(f"  ctx.addText(slide, {{ text: {js_string(value)}, x: {x+18}, y: 552, w: 224, h: 42, fontSize: 30, bold: true, color: '#075985', insets: {{ left: 0, right: 0, top: 0, bottom: 0 }} }});")
            lines.append(f"  ctx.addText(slide, {{ text: {js_string(label)}, x: {x+18}, y: 596, w: 224, h: 22, fontSize: 15, bold: true, color: '#0F172A', insets: {{ left: 0, right: 0, top: 0, bottom: 0 }} }});")
            lines.append(f"  ctx.addText(slide, {{ text: {js_string(note)}, x: {x+18}, y: 620, w: 224, h: 20, fontSize: 12, color: '#475569', insets: {{ left: 0, right: 0, top: 0, bottom: 0 }} }});")
            x += 285
    if image:
        lines.append(f"  await ctx.addImage(slide, {{ path: {js_string(str(image))}, x: 805, y: 185, w: 410, h: 300, fit: 'contain', alt: 'project visual' }});")
    lines.append(f"  ctx.addText(slide, {{ text: 'HTS-Net BraTS Project | 2026-06-14', x: 60, y: 675, w: 500, h: 18, fontSize: 10, color: '{body_color}', insets: {{ left: 0, right: 0, top: 0, bottom: 0 }} }});")
    lines.append("  return slide;")
    lines.append("}")
    return "\n".join(lines)


def build_ppt_modules(train_info, test_info, assets):
    metrics = test_info["metrics"]
    slides = [
        ("HTS-Net 脑肿瘤分割项目已经形成从训练到可视化入口的完整闭环", "PROJECT OVERVIEW",
         ["BraTS 四模态 MRI 输入，输出 WT/TC/ET 相关分割区域。", "TensorFlow/Keras 实现 3D HTS-Net 风格网络。", "训练、测试、推理和 Streamlit 入口均已工程化。"],
         [("训练病例", "250", "AutoDL GPU run"), ("训练/验证", "200/50", "80/20 split"), ("最佳 val_loss", "0.3993", "epoch 16 左右")], assets["pipeline"], True),
        ("数据读取自动识别带标签训练病例，并过滤无标签 Validation 病例", "DATA PIPELINE",
         ["递归扫描 data_root，识别 Flair/T2/T1/T1c 与 seg。", "支持 NIfTI、NPY/NPZ、HDF5 mini 数据。", "标签 4 映射为内部类别 3，并转为 one-hot。"], None, assets["pipeline"], False),
        ("预处理把异构医学影像统一成可训练的 3D 张量", "PREPROCESSING",
         ["resize/crop_or_pad 统一空间尺寸。", "非零脑区 z-score 标准化，背景保持 0。", "训练集可随机翻转，测试集保持确定性。"], None, None, False),
        ("HTS-Net 采用多模态分支、教师引导和自适应跨模态融合", "MODEL",
         ["四模态先独立编码，再通过 MGM 引导模态间互补。", "CMFM 为不同模态特征计算体素级融合权重。", "解码器逐级上采样，并可启用 deep supervision。"], None, assets["architecture"], False),
        ("MGM 与 CMFM 是本项目区别于普通 3D U-Net 的核心模块", "FUSION MODULES",
         ["MGM：Flair/T1c 作为 teacher，T2/T1 作为 student。", "CMFM：上下文特征生成 softmax 权重实现 adaptive fusion。", "InstanceNorm 支持 batch_size=1 的 3D 医学图像训练。"], None, assets["architecture"], True),
        ("训练入口把配置、数据、模型、回调和产物管理串成一次可复现实验", "TRAINING",
         ["YAML 控制 patch_size、epochs、base_channels、learning_rate 等。", "ModelCheckpoint 保存 best_model.keras。", "run_info.json、training_log.csv 和曲线图记录实验过程。"], None, assets["training_loss"], False),
        ("测试入口直接按病例数量评估模型，并输出指标表和图表", "EVALUATION",
         ["test_case_count 支持 1、5、20、all。", "results.csv 记录逐病例 WT/TC/ET DSC 和 HD95。", "test_info.json 保存测试病例 ID、配置、平均指标和图表路径。"], None, assets["metrics_summary"], False),
        ("最近 GPU 模型整体肿瘤表现较好，增强肿瘤仍是主要短板", "RESULTS",
         [f"WT_DSC={fnum(metrics['WT_DSC'])}，整体肿瘤主体定位较好。", f"TC_DSC={fnum(metrics['TC_DSC'])}，肿瘤核心中等偏好。", f"ET_DSC={fnum(metrics['ET_DSC'])}，部分病例增强肿瘤漏检。"],
         [("WT_DSC", fnum(metrics["WT_DSC"]), "higher better"), ("TC_DSC", fnum(metrics["TC_DSC"]), "higher better"), ("ET_DSC", fnum(metrics["ET_DSC"]), "higher better")], assets["results"], False),
        ("推理流程支持无标签病例，适合官方 Validation 或真实病例展示", "INFERENCE",
         ["infer.py 从病例文件夹读取四模态图像。", "输出 .npy 预测标签体。", "Streamlit 页面可用滑块浏览切片、mask 和 overlay。"], None, assets["prediction_preview"], False),
        ("工程结构把算法代码、配置、结果和可视化入口分层管理", "ENGINEERING",
         ["src 负责训练、测试、推理和模型核心。", "configs 区分 CPU/GPU 训练与测试配置。", "app 独立调用现有脚本，不侵入训练代码。"], None, None, True),
        ("本地 Git 管理代码，忽略数据、模型和生成结果，保持仓库轻量", "VERSIONING",
         ["首次提交已保存项目代码和 Streamlit App。", ".gitignore 排除 src/data、src/result、checkpoints、outputs。", "后续可选择是否推送到 GitHub。"], None, None, False),
        ("下一阶段应固定独立测试集，并针对 ET 小目标稳定性优化", "NEXT STEPS",
         ["从 285 个带标签病例中固定留出独立测试集。", "增加训练轮数时继续监控 val_loss，保留 best_model。", "尝试类别权重、采样策略或更稳的学习率。", "App 第二版可加入模型对比与报告导出。"], None, None, True),
    ]
    for i, spec in enumerate(slides, start=1):
        title, kicker, body, boxes, image, dark = spec
        (PPT_SLIDES / f"slide-{i:02d}.mjs").write_text(slide_module(i, title, kicker, body, boxes, image, dark), encoding="utf-8")


def write_ppt_plan_files():
    (PPT_WORKSPACE / "profile-plan.txt").write_text(
        "task mode: create\nprimary deck-profile: engineering-platform\nrequired proof objects: pipeline map, architecture map, metric evidence, engineering structure\nQA gates: technical labels preserved, no vague platform slogans, diagrams match code behavior\n",
        encoding="utf-8",
    )
    (PPT_WORKSPACE / "claim-spine.txt").write_text(
        "Thesis: The project has evolved from HTS-Net reproduction code into a usable segmentation workflow with training, testing, inference, result tracking, and a visual entry point.\nAudience: project advisor / defense committee / developer maintainer.\nArc: dataset -> preprocessing -> model -> training -> evaluation -> engineering productization -> next steps.\n",
        encoding="utf-8",
    )
    (PPT_WORKSPACE / "design-system.txt").write_text(
        "Slide size: 1280x720. Palette: slate background, blue technical accent, green/red region accents. Typography: clean sans. Visual grammar: direct evidence images, pipeline diagrams, metric boxes, restrained engineering style.\n",
        encoding="utf-8",
    )
    (PPT_WORKSPACE / "contact-sheet-plan.txt").write_text(
        "12 slides with varied layouts: dark cover, pipeline proof, prose+diagram, metric evidence, engineering summary, next steps. No repeated card-grid cadence.\n",
        encoding="utf-8",
    )


def main():
    ensure_dirs()
    train_info, test_info, test_rows = load_project_facts()
    assets = make_assets(train_info, test_info)
    docx_path = build_docx(train_info, test_info, test_rows, assets)
    build_ppt_modules(train_info, test_info, assets)
    write_ppt_plan_files()
    manifest = {
        "docx": str(docx_path),
        "ppt_slides_dir": str(PPT_SLIDES),
        "ppt_workspace": str(PPT_WORKSPACE),
        "final_dir": str(FINAL),
    }
    (WORK / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
