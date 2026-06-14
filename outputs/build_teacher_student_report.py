from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(r"D:\srt2026\teacher_student")
SRC = ROOT / "src"
OUT = ROOT / "outputs" / "teacher_student_report"
DOCX = OUT / "HTSNet_BraTS_项目报告_含运行验证.docx"
TRAIN_IMG = SRC / "result" / "train" / "20260613_200037" / "images" / "training_loss.png"
PREVIEW_IMG = SRC / "result" / "train" / "20260613_200037" / "images" / "validation_preview.png"
TEST_IMG = SRC / "result" / "test" / "20260613_200037_20260613_200204" / "images" / "batch0_item0.png"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text: str, bold: bool = False) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    run.bold = bold
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    run.font.size = Pt(9.5)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table(doc: Document, headers: list[str], rows: list[list[str]], widths: list[float] | None = None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True)
        set_cell_shading(table.rows[0].cells[i], "E8EEF5")
        if widths:
            table.rows[0].cells[i].width = Inches(widths[i])
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            set_cell_text(cells[i], value)
            if widths:
                cells[i].width = Inches(widths[i])
    doc.add_paragraph()
    return table


def add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r.font.size = Pt(10.5)


def add_number(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r.font.size = Pt(10.5)


def add_callout(doc: Document, title: str, body: str, fill: str = "F4F6F9") -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.rows[0].cells[0]
    set_cell_shading(cell, fill)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(title)
    r.bold = True
    r.font.color.rgb = RGBColor(31, 77, 120)
    r.font.name = "Calibri"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r.font.size = Pt(10.5)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(2)
    r2 = p2.add_run(body)
    r2.font.name = "Calibri"
    r2._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r2.font.size = Pt(10)
    doc.add_paragraph()


def style_doc(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    for name, size, color, before, after in [
        ("Heading 1", 16, "2E74B5", 16, 8),
        ("Heading 2", 13, "2E74B5", 12, 6),
        ("Heading 3", 12, "1F4D78", 8, 4),
    ]:
        st = styles[name]
        st.font.name = "Calibri"
        st._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        st.font.size = Pt(size)
        st.font.color.rgb = RGBColor.from_string(color)
        st.font.bold = True
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)


def add_code(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(40, 40, 40)


def add_image_if_exists(doc: Document, path: Path, caption: str, width: float = 6.2) -> None:
    if not path.exists():
        add_callout(doc, "图片缺失", f"未找到图片：{path}", fill="FFF2CC")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(width))
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.runs[0].italic = True
    cap.runs[0].font.size = Pt(9)


def build_docx() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    doc = Document()
    style_doc(doc)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("HTS-Net BraTS 脑肿瘤分割项目报告")
    r.bold = True
    r.font.name = "Calibri"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    r.font.size = Pt(22)
    r.font.color.rgb = RGBColor(11, 37, 69)
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.add_run("包含基础知识、项目构建逻辑、代码正确性验证、运行结果解释与后续训练建议").italic = True
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run("项目路径：D:\\srt2026\\teacher_student | 本地验证日期：2026-06-13")
    doc.add_paragraph()
    add_callout(
        doc,
        "报告结论摘要",
        "本项目基于 TensorFlow（深度学习框架）/ Keras（高级神经网络 API）构建了 3D CNN（三维卷积神经网络）风格的多模态医学图像分割模型。项目没有使用 GNN（Graph Neural Network，图神经网络）。目前本地 CPU（Central Processing Unit，中央处理器）配置已经完成训练、测试、保存与可视化流程验证；本地低精度结果用于证明工程链路跑通，正式精度需要在 GPU（Graphics Processing Unit，图形处理器）服务器上使用完整配置训练。",
    )

    doc.add_heading("1. 基础相关知识", level=1)
    doc.add_heading("1.1 医学图像分割任务是什么", level=2)
    doc.add_paragraph(
        "医学图像分割是 Medical Image Segmentation（医学图像分割）任务，目标是对医学影像中的每一个像素或体素进行分类。对于二维图像，基本单位是 Pixel（像素）；对于三维医学影像，基本单位是 Voxel（体素）。本项目处理的是脑部 MRI（Magnetic Resonance Imaging，磁共振成像）数据，因此更接近三维体素级分割。"
    )
    doc.add_paragraph(
        "在 BraTS（Brain Tumor Segmentation，脑肿瘤分割挑战）任务中，模型需要识别肿瘤相关区域，例如 WT（Whole Tumor，整体肿瘤区域）、TC（Tumor Core，肿瘤核心区域）和 ET（Enhancing Tumor，增强肿瘤区域）。"
    )
    add_table(
        doc,
        ["英文术语", "中文注释", "在本项目中的含义"],
        [
            ["MRI", "Magnetic Resonance Imaging（磁共振成像）", "输入影像来源"],
            ["BraTS", "Brain Tumor Segmentation（脑肿瘤分割挑战）", "项目使用的数据任务类型"],
            ["Voxel", "体素", "三维图像中的最小空间单位"],
            ["Segmentation", "分割", "为每个体素预测类别"],
            ["Mask", "掩膜/标签图", "真实肿瘤区域标注或模型预测结果"],
        ],
        [1.5, 2.0, 3.0],
    )

    doc.add_heading("1.2 多模态 MRI（磁共振成像）为什么重要", level=2)
    doc.add_paragraph(
        "本项目输入四种 MRI 模态：Flair（液体衰减反转恢复序列）、T2（T2 加权成像）、T1（T1 加权成像）和 T1c（增强 T1 加权成像）。不同模态对脑组织、肿瘤、水肿、增强区域的显示效果不同，因此多模态融合可以让模型获得更丰富的信息。"
    )
    add_table(
        doc,
        ["模态", "中文注释", "常见作用"],
        [
            ["Flair", "Fluid Attenuated Inversion Recovery（液体衰减反转恢复序列）", "常用于突出水肿和病灶区域"],
            ["T2", "T2-weighted imaging（T2 加权成像）", "对液体和水肿较敏感"],
            ["T1", "T1-weighted imaging（T1 加权成像）", "提供解剖结构信息"],
            ["T1c", "Contrast-enhanced T1（增强 T1 加权成像）", "有助于观察增强肿瘤区域"],
        ],
        [1.2, 2.6, 2.7],
    )

    doc.add_heading("1.3 关键评估指标", level=2)
    doc.add_paragraph(
        "项目测试阶段输出 DSC（Dice Similarity Coefficient，Dice 相似系数）和 HD95（95% Hausdorff Distance，95% 豪斯多夫距离）。DSC（Dice 相似系数）衡量预测区域与真实区域重叠程度，越接近 1 越好；HD95（95% 豪斯多夫距离）衡量边界距离误差，越低越好。"
    )
    add_table(
        doc,
        ["指标", "中文注释", "方向", "解释"],
        [
            ["DSC", "Dice Similarity Coefficient（Dice 相似系数）", "越高越好", "预测分割和真实标签重叠越多，数值越高"],
            ["HD95", "95% Hausdorff Distance（95% 豪斯多夫距离）", "越低越好", "预测边界和真实边界越接近，数值越低"],
            ["Loss", "损失值", "越低越好", "训练过程中优化器要最小化的目标"],
            ["Validation Loss", "验证集损失", "越低越好", "用于观察模型在未直接训练数据上的表现"],
        ],
        [1.3, 2.2, 1.2, 1.8],
    )

    doc.add_heading("2. 项目整体构建逻辑", level=1)
    doc.add_paragraph(
        "项目采用配置驱动方式运行，即通过 YAML（YAML Ain't Markup Language，配置文件格式）控制数据路径、输入尺寸、训练轮数、模型通道数、保存目录等参数。主要代码按功能拆分为 configs（配置）、datasets（数据集读取）、models（模型结构）、losses（损失函数）、utils（工具函数）、train.py（训练入口）、test.py（测试入口）和 infer.py（推理入口）。"
    )
    add_table(
        doc,
        ["文件/目录", "中文注释", "作用"],
        [
            ["configs/local_cpu.yaml", "本地 CPU 测试配置", "小尺寸、少轮数，用于验证流程"],
            ["configs/autodl_gpu.yaml", "服务器 GPU 训练配置", "大尺寸、更多 epoch（训练轮数），用于正式训练"],
            ["datasets/brats_dataset.py", "BraTS 数据集读取模块", "发现病例、读取 h5/nii/npy/npz、预处理、构建 tf.data.Dataset（数据管道）"],
            ["models/hts_net.py", "HTS-Net 模型主体", "组合编码器、MGM（模态引导模块）、CMFM（跨模态融合模块）、解码器"],
            ["models/blocks.py", "基础网络块", "Conv3D（三维卷积）、InstanceNormalization（实例归一化）、Residual Block（残差块）"],
            ["models/mgm.py", "Modality Guidance Module（模态引导模块）", "使用强模态辅助弱模态特征"],
            ["models/cmfm.py", "Cross-Modal Fusion Module（跨模态融合模块）", "对多模态特征加权融合"],
            ["losses/dice_loss.py", "Dice 损失函数", "用于医学图像分割训练"],
            ["utils/visualization.py", "可视化工具", "生成 loss 曲线和预测结果图片"],
            ["train.py", "训练入口", "训练模型、保存 best_model（最佳模型）和日志"],
            ["test.py", "测试入口", "加载模型、计算指标、保存测试结果和图片"],
        ],
        [1.8, 1.8, 2.9],
    )

    doc.add_heading("3. 模型结构说明", level=1)
    doc.add_paragraph(
        "本项目不是 GNN（Graph Neural Network，图神经网络），而是 3D CNN（三维卷积神经网络）+ U-Net（编码器-解码器分割网络）风格结构。代码中没有 node（节点）、edge（边）、adjacency matrix（邻接矩阵）、message passing（消息传递）、GCN（Graph Convolutional Network，图卷积网络）或 GAT（Graph Attention Network，图注意力网络）等典型图神经网络组件。"
    )
    add_callout(
        doc,
        "模型一句话概括",
        "输入四模态 MRI（磁共振成像）体数据，分别编码每个模态，通过 MGM（模态引导模块）和 CMFM（跨模态融合模块）增强模态互补信息，最后通过 Decoder（解码器）输出体素级肿瘤分割结果。",
    )
    doc.add_heading("3.1 主体流程", level=2)
    for item in [
        "Input（输入）：形状为 patch_size（图像块大小）+ modality channels（模态通道数），本地测试为 32 x 32 x 32 x 4。",
        "ModalitySlice（模态切片层）：将 Flair、T2、T1、T1c 四个通道拆成四条分支。",
        "Encoder（编码器）：每个模态独立通过 Conv3D（三维卷积）和 Residual Dilated Block（残差空洞卷积块）提取特征。",
        "MGM（Modality Guidance Module，模态引导模块）：Flair 引导 T2，T1c 引导 T1，体现 Teacher-Student（教师-学生）思想。",
        "CMFM（Cross-Modal Fusion Module，跨模态融合模块）：对不同模态特征计算权重并融合。",
        "Decoder（解码器）：逐层 UpSampling3D（三维上采样），恢复空间分辨率。",
        "Deep Supervision（深监督）：多个解码层输出分割头并相加，有助于训练收敛。",
        "Softmax（归一化分类函数）：输出每个体素属于各类别的概率。",
    ]:
        add_bullet(doc, item)

    doc.add_heading("3.2 关键模型模块", level=2)
    add_table(
        doc,
        ["模块", "英文+中文", "实现方式", "作用"],
        [
            ["基础卷积块", "Conv3D（3D 卷积）+ InstanceNormalization（实例归一化）+ LeakyReLU（带泄露修正线性单元）", "models/blocks.py", "提取三维空间特征"],
            ["残差空洞块", "Residual Dilated Block（残差空洞卷积块）", "dilation_rate=2（空洞率为 2）", "扩大感受野并缓解深层训练困难"],
            ["MGM", "Modality Guidance Module（模态引导模块）", "GlobalMaxPooling3D（全局最大池化）+ Dense（全连接层）+ Multiply（乘法注意力）", "增强 teacher 模态特征，并指导 student 模态"],
            ["CMFM", "Cross-Modal Fusion Module（跨模态融合模块）", "Concatenate（拼接）+ Conv3D（卷积）+ Softmax（权重归一化）", "自适应融合多模态特征"],
            ["输出头", "Segmentation Head（分割头）", "1x1x1 Conv3D + Softmax", "输出体素类别概率"],
        ],
        [1.2, 2.2, 1.4, 1.7],
    )

    doc.add_heading("4. 数据读取与预处理逻辑", level=1)
    doc.add_paragraph(
        "数据读取在 brats_dataset.py 中完成。程序会先从 data_root（数据集根路径）发现病例。如果存在 h5 文件，会按 volume_x_slice_y.h5 命名规则把二维切片组合成三维病例；如果是 BraTS 常见病例文件夹，则读取 nii（NIfTI 医学影像格式）、npy（NumPy 数组文件）或 npz（压缩 NumPy 文件）。"
    )
    add_number(doc, "discover_cases（发现病例）：扫描数据目录，寻找 h5 或 BraTS 病例文件。")
    add_number(doc, "load_case（读取病例）：读取图像和标签，形成 image（图像）与 one-hot label（独热标签）。")
    add_number(doc, "spatial_transform（空间变换）：根据 preprocess_mode（预处理模式）进行 resize（缩放）或 crop_or_pad（裁剪/填充）。")
    add_number(doc, "normalize_nonzero（非零区域归一化）：对非背景区域做强度标准化。")
    add_number(doc, "make_dataset（构建数据集）：生成 tf.data.Dataset（TensorFlow 数据管道），支持 shuffle（打乱）、augmentation（数据增强）、batch（批量）和 prefetch（预取）。")

    doc.add_heading("5. 训练与测试流程", level=1)
    doc.add_heading("5.1 本地训练命令", level=2)
    add_code(doc, r"cd D:\srt2026\teacher_student\src")
    add_code(doc, r"python train.py --config configs\local_cpu.yaml")
    doc.add_paragraph(
        "本地配置 local_cpu.yaml（本地 CPU 配置）用于快速验证流程，典型参数为 patch_size（图像块大小）= [32, 32, 32]、epochs（训练轮数）= 2、base_channels（基础通道数）= 4、augmentation（数据增强）= false。"
    )
    doc.add_heading("5.2 测试命令", level=2)
    add_code(doc, r"python test.py --config configs\local_cpu.yaml --run_dir result\train\20260613_200037")
    doc.add_paragraph(
        "测试脚本会加载 best_model.keras（验证损失最低的最佳模型），计算 WT/TC/ET 三类区域的 DSC（Dice 相似系数）和 HD95（95% 豪斯多夫距离），并生成 results.csv（结果表）、test_info.json（测试信息）和预测可视化图片。"
    )

    doc.add_heading("6. 本地运行结果解释", level=1)
    add_image_if_exists(doc, TRAIN_IMG, "图 1：Training Loss（训练损失）曲线。两轮训练中 train loss（训练损失）和 val loss（验证损失）均下降，说明训练流程正常、模型参数确实在更新。")
    doc.add_paragraph(
        "本地运行日志中，train loss（训练损失）从 0.8279 降到 0.7831，val loss（验证损失）从 0.7831 降到 0.7551。由于只训练 2 个 epoch（训练轮数），这个下降只能说明工程流程正确和模型开始学习，不能代表最终分割精度。"
    )
    add_image_if_exists(doc, PREVIEW_IMG, "图 2：Validation Preview（验证样例预测图）。四栏分别为 image（原图）、ground truth（真实标签）、prediction（模型预测）、overlay（预测叠加图）。")
    doc.add_paragraph(
        "从预测图可以看到 prediction（预测）区域比较粗糙，明显大于 ground truth（真实标签）。这是因为本地测试配置精度较低：输入尺寸小、训练轮数少、数据比例少、模型通道数小。这属于预期现象，不代表代码错误。"
    )
    add_table(
        doc,
        ["指标", "结果", "解释"],
        [
            ["WT_DSC", "0.2428", "Whole Tumor Dice（整体肿瘤 Dice 相似系数），数值偏低，说明整体肿瘤预测仍较粗糙"],
            ["WT_HD95", "14.8997", "Whole Tumor HD95（整体肿瘤 95% 边界距离），越低越好"],
            ["TC_DSC", "0.0599", "Tumor Core Dice（肿瘤核心 Dice 相似系数），当前模型基本未学好核心区域"],
            ["TC_HD95", "17.9165", "Tumor Core HD95（肿瘤核心 95% 边界距离）"],
            ["ET_DSC", "0.0965", "Enhancing Tumor Dice（增强肿瘤 Dice 相似系数），当前模型仍欠训练"],
            ["ET_HD95", "16.1555", "Enhancing Tumor HD95（增强肿瘤 95% 边界距离）"],
        ],
        [1.2, 1.1, 4.2],
    )

    doc.add_heading("7. 保存目录改造说明", level=1)
    doc.add_paragraph(
        "根据项目使用需求，已将训练结果和测试结果分开保存，并新增可视化图片输出。这样便于报告整理和结果追踪。"
    )
    add_table(
        doc,
        ["类别", "保存路径", "主要文件"],
        [
            ["训练结果", r"src\result\train\时间戳", "best_model.keras（最佳模型）、last_model.keras（最后模型）、training_log.csv（训练日志）、run_info.json（运行信息）、images/training_loss.png（损失曲线）、images/validation_preview.png（验证预览图）"],
            ["测试结果", r"src\result\test\训练目录名_测试时间", "results.csv（测试指标）、test_info.json（测试信息）、images/*.png（预测可视化图片）"],
        ],
        [1.1, 2.0, 3.4],
    )

    doc.add_heading("8. 关键库及使用方式", level=1)
    add_table(
        doc,
        ["库", "中文注释", "项目中怎么用"],
        [
            ["TensorFlow", "深度学习框架", "构建 tf.data.Dataset（数据管道）、训练模型、GPU/CPU 设备检测"],
            ["Keras", "TensorFlow 的高级神经网络 API", "定义 Model（模型）、Layer（层）、Callback（回调）、保存/加载 .keras 模型"],
            ["NumPy", "数值计算库", "处理图像数组、标签数组、预测结果"],
            ["h5py", "HDF5 文件读取库", "读取 .h5 切片数据中的 image（图像）和 mask（标签）"],
            ["SciPy", "科学计算库", "使用 scipy.ndimage.zoom 做 resize（缩放）"],
            ["Nibabel", "医学影像 NIfTI 读取库", "读取 .nii 和 .nii.gz 医学影像"],
            ["SimpleITK", "医学图像处理库", "备用读取医学影像，并支持 N4 bias correction（N4 偏置场校正）"],
            ["MedPy", "医学图像评估库", "辅助计算 HD95（95% 豪斯多夫距离）"],
            ["Matplotlib", "绘图库", "生成 training_loss.png（训练曲线）和 prediction preview（预测预览图）"],
            ["PyYAML", "YAML 配置读取库", "读取 local_cpu.yaml（本地配置）和 autodl_gpu.yaml（服务器配置）"],
        ],
        [1.3, 1.7, 3.5],
    )

    doc.add_heading("9. 代码正确性验证结论", level=1)
    doc.add_paragraph("已经验证通过的内容包括：")
    for item in [
        "数据路径读取正常，程序能发现 real cases（真实病例）。",
        "模型可以成功 build（构建）、compile（编译）和 fit（训练）。",
        "Loss（损失值）在两轮本地训练中下降，说明反向传播和参数更新正常。",
        "best_model.keras（最佳模型）和 last_model.keras（最后模型）可以保存。",
        "test.py（测试脚本）可以重新加载模型并计算 DSC（Dice 相似系数）与 HD95（95% 豪斯多夫距离）。",
        "训练结果和测试结果已经分开保存。",
        "可视化图片可以生成，方便直接观察模型预测效果。",
    ]:
        add_bullet(doc, item)
    doc.add_paragraph("仍需正式验证的内容包括：")
    for item in [
        "完整 BraTS（脑肿瘤分割挑战）数据集上的最终精度。",
        "服务器 GPU（图形处理器）长时间训练时的稳定性。",
        "与原论文指标的严格对比。",
        "不同 patch_size（图像块大小）、base_channels（基础通道数）、epochs（训练轮数）对结果的影响。",
    ]:
        add_bullet(doc, item)

    doc.add_heading("10. 正式训练建议", level=1)
    doc.add_paragraph("正式服务器训练建议使用 configs/autodl_gpu.yaml（AutoDL GPU 配置）：")
    add_code(doc, "python train.py --config configs/autodl_gpu.yaml")
    add_table(
        doc,
        ["参数", "本地测试", "服务器正式训练", "原因"],
        [
            ["patch_size（图像块大小）", "[32, 32, 32]", "[128, 128, 128]", "更大输入保留更多空间信息"],
            ["epochs（训练轮数）", "2", "100", "充分训练模型"],
            ["base_channels（基础通道数）", "4", "8", "提高模型表达能力"],
            ["augmentation（数据增强）", "false", "true", "提升泛化能力"],
            ["device（设备）", "cpu", "gpu", "GPU 适合深度学习训练"],
        ],
        [1.4, 1.3, 1.4, 2.2],
    )

    doc.add_heading("11. 可直接写入报告的总结", level=1)
    doc.add_paragraph(
        "本项目围绕 BraTS（Brain Tumor Segmentation，脑肿瘤分割挑战）任务，基于 TensorFlow（深度学习框架）和 Keras（高级神经网络 API）实现了一个 3D CNN（三维卷积神经网络）风格的多模态脑肿瘤分割模型。模型以 Flair（液体衰减反转恢复序列）、T2（T2 加权成像）、T1（T1 加权成像）和 T1c（增强 T1 加权成像）四种 MRI（磁共振成像）模态作为输入，通过独立编码器提取单模态特征，并利用 MGM（Modality Guidance Module，模态引导模块）和 CMFM（Cross-Modal Fusion Module，跨模态融合模块）增强不同模态之间的信息互补。随后模型通过 Decoder（解码器）恢复空间分辨率，并通过 Softmax（归一化分类函数）输出体素级分割结果。"
    )
    doc.add_paragraph(
        "本地实验采用 CPU（中央处理器）低配置进行 smoke test（冒烟测试/流程测试），完成了训练、测试、模型保存、指标计算和图片可视化流程。实验中 train loss（训练损失）和 val loss（验证损失）均出现下降，证明模型训练链路正常；测试阶段成功输出 DSC（Dice 相似系数）和 HD95（95% 豪斯多夫距离）等评价指标。由于本地配置只训练 2 个 epoch（训练轮数），且输入尺寸和数据比例较小，因此当前分割精度较低属于预期现象。后续需要在 GPU（图形处理器）服务器上使用完整数据和更大训练配置进行正式性能评估。"
    )

    footer = doc.sections[0].footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("HTS-Net BraTS 项目报告 | 本地流程验证版")

    doc.save(DOCX)


if __name__ == "__main__":
    build_docx()
    print(DOCX)
