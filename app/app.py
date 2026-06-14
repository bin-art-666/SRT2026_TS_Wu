from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import streamlit as st

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from services.paths import (  # noqa: E402
    APP_OUTPUT_ROOT,
    CONFIG_ROOT,
    DATA_ROOT,
    PROJECT_ROOT,
    SRC_ROOT,
    TEST_ROOT,
    checkpoint_path,
    data_dirs,
    latest_child,
    relative_to_project,
    test_runs,
    train_runs,
    yaml_configs,
)
from services.readers import image_files, read_csv, read_json, test_run_summary, train_run_summary  # noqa: E402
from services.runners import default_python, run_infer, run_test  # noqa: E402


st.set_page_config(page_title="HTS-Net Visual Console", layout="wide")


def main() -> None:
    st.title("HTS-Net Brain Tumor Segmentation Console")
    python_exe = sidebar_settings()
    tabs = st.tabs(["模型选择", "测试评估", "单病例推理", "历史结果"])
    with tabs[0]:
        model_page()
    with tabs[1]:
        test_page(python_exe)
    with tabs[2]:
        infer_page(python_exe)
    with tabs[3]:
        history_page()


def sidebar_settings() -> str:
    st.sidebar.header("环境")
    st.sidebar.caption(f"项目根目录: `{PROJECT_ROOT}`")
    st.sidebar.caption(f"源码目录: `{SRC_ROOT}`")
    python_exe = st.sidebar.text_input("Python 解释器", value=default_python())
    st.sidebar.caption("如果不是 srt2026 环境，可填 D:\\code\\miniconda\\envs\\srt2026\\python.exe")
    st.sidebar.metric("训练目录", len(train_runs()))
    st.sidebar.metric("测试目录", len(test_runs()))
    return python_exe


def model_page() -> None:
    runs = train_runs()
    if not runs:
        st.warning("未找到训练结果目录。")
        return
    summaries = [train_run_summary(path) for path in runs]
    df = pd.DataFrame(summaries)
    st.dataframe(df.drop(columns=["path"]), use_container_width=True)

    selected_name = st.selectbox("选择模型目录", [path.name for path in runs], index=len(runs) - 1)
    run_dir = next(path for path in runs if path.name == selected_name)
    show_train_run(run_dir)


def show_train_run(run_dir: Path) -> None:
    info = read_json(run_dir / "run_info.json")
    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("训练摘要")
        if info:
            st.json(info, expanded=False)
        else:
            st.info("未找到 run_info.json")
    with col2:
        st.subheader("训练文件")
        st.write(f"`{run_dir}`")
        st.write(f"best_model.keras: `{(run_dir / 'best_model.keras').exists()}`")
        st.write(f"last_model.keras: `{(run_dir / 'last_model.keras').exists()}`")

    image_dir = run_dir / "images"
    training_loss = image_dir / "training_loss.png"
    preview = image_dir / "validation_preview.png"
    img_col1, img_col2 = st.columns(2)
    with img_col1:
        if training_loss.exists():
            st.image(str(training_loss), caption="training_loss.png", use_container_width=True)
        else:
            st.info("未找到 training_loss.png")
    with img_col2:
        if preview.exists():
            st.image(str(preview), caption="validation_preview.png", use_container_width=True)
        else:
            st.info("未找到 validation_preview.png")


def test_page(python_exe: str) -> None:
    runs = train_runs()
    configs = yaml_configs()
    if not runs:
        st.warning("未找到训练模型。")
        return
    if not configs:
        st.warning("未找到配置文件。")
        return

    selected_run = st.selectbox("训练目录", [path.name for path in runs], index=len(runs) - 1)
    run_dir = next(path for path in runs if path.name == selected_run)
    checkpoint_options = [name for name in ("best_model.keras", "last_model.keras") if (run_dir / name).exists()]
    if not checkpoint_options:
        st.error("该训练目录下没有 best_model.keras 或 last_model.keras。")
        return

    default_config = CONFIG_ROOT / "test_gpu" / "brats2018_20cases.yaml"
    default_index = next((i for i, path in enumerate(configs) if path == default_config), 0)
    config_path = st.selectbox(
        "测试配置",
        configs,
        index=default_index,
        format_func=lambda path: relative_to_project(path),
    )
    checkpoint_name = st.radio("Checkpoint", checkpoint_options, horizontal=True)
    case_count = st.text_input("测试数量", value="1", help="可输入 1、5、20 或 all")
    st.caption(f"命令会调用现有 `src/test.py`，并把 `{case_count}` 写入 stdin。")

    if st.button("开始测试", type="primary"):
        before = {path.name for path in test_runs()}
        with st.spinner("正在运行 test.py，请等待..."):
            try:
                result = run_test(python_exe, Path(config_path), run_dir, checkpoint_name, case_count.strip() or "all")
            except Exception as exc:
                st.error(f"测试启动失败: {exc}")
                return
        show_process_result(result)
        latest = latest_child(TEST_ROOT, before=before) or latest_child(TEST_ROOT)
        if latest:
            st.success(f"测试结果目录: {latest}")
            show_test_result(latest)


def infer_page(python_exe: str) -> None:
    runs = train_runs()
    configs = yaml_configs()
    if not runs or not configs:
        st.warning("需要至少一个模型和一个配置文件。")
        return

    selected_run = st.selectbox("模型目录", [path.name for path in runs], index=len(runs) - 1, key="infer_run")
    run_dir = next(path for path in runs if path.name == selected_run)
    checkpoint_options = [name for name in ("best_model.keras", "last_model.keras") if (run_dir / name).exists()]
    checkpoint_name = st.radio("Checkpoint", checkpoint_options, horizontal=True, key="infer_ckpt")
    checkpoint = checkpoint_path(run_dir, checkpoint_name)

    default_config = CONFIG_ROOT / "test_gpu" / "brats2018_20cases.yaml"
    default_index = next((i for i, path in enumerate(configs) if path == default_config), 0)
    config_path = st.selectbox(
        "推理配置",
        configs,
        index=default_index,
        format_func=lambda path: relative_to_project(path),
        key="infer_config",
    )

    dataset_options = data_dirs()
    selected_base = st.selectbox(
        "常用数据目录",
        dataset_options,
        format_func=lambda path: relative_to_project(path),
    ) if dataset_options else None
    default_case = ""
    if selected_base:
        case_dirs = [path for path in selected_base.rglob("*") if path.is_dir()]
        if case_dirs:
            default_case = str(case_dirs[0])
    case_dir_text = st.text_input("病例文件夹", value=default_case)
    output_name = st.text_input("输出文件名", value="streamlit_infer_pred.npy")
    output_path = APP_OUTPUT_ROOT / output_name

    if st.button("开始单病例推理", type="primary"):
        case_dir = Path(case_dir_text)
        if not case_dir.exists():
            st.error("病例文件夹不存在。")
            return
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with st.spinner("正在运行 infer.py，请等待..."):
            try:
                result = run_infer(python_exe, Path(config_path), checkpoint, case_dir, output_path)
            except Exception as exc:
                st.error(f"推理启动失败: {exc}")
                return
        show_process_result(result)
        if output_path.exists():
            st.success(f"预测已保存: {output_path}")
            show_prediction_volume(output_path, case_dir)


def history_page() -> None:
    runs = test_runs()
    if not runs:
        st.warning("未找到测试结果。")
        return
    summaries = [test_run_summary(path) for path in runs]
    df = pd.DataFrame(summaries)
    st.dataframe(df.drop(columns=["path"]), use_container_width=True)
    selected = st.selectbox("选择测试结果", [path.name for path in runs], index=len(runs) - 1)
    test_dir = next(path for path in runs if path.name == selected)
    show_test_result(test_dir)


def show_test_result(test_dir: Path) -> None:
    info = read_json(test_dir / "test_info.json")
    csv = read_csv(test_dir / "results.csv")
    metrics = info.get("metrics", {})
    if metrics:
        cols = st.columns(6)
        for col, key in zip(cols, ("WT_DSC", "TC_DSC", "ET_DSC", "WT_HD95", "TC_HD95", "ET_HD95")):
            value = metrics.get(key)
            col.metric(key, f"{value:.4f}" if isinstance(value, (int, float)) else "-")
    else:
        st.info("未找到 metrics。")

    chart_dir = test_dir / "images"
    for name in ("metrics_summary.png", "metrics_per_case.png", "metrics_distribution.png"):
        path = chart_dir / name
        if path.exists():
            st.image(str(path), caption=name, use_container_width=True)
        else:
            st.info(f"未找到 {name}")

    if not csv.empty:
        st.subheader("results.csv")
        st.dataframe(csv, use_container_width=True)
    else:
        st.info("未找到 results.csv 或读取失败。")

    st.subheader("预览图")
    previews = [path for path in image_files(chart_dir) if path.name.startswith("batch")]
    if previews:
        cols = st.columns(2)
        for index, path in enumerate(previews[:8]):
            cols[index % 2].image(str(path), caption=path.name, use_container_width=True)
    else:
        st.info("未找到 batch 预览图。")

    with st.expander("test_info.json"):
        st.json(info, expanded=False)


def show_process_result(result) -> None:
    if result.returncode == 0:
        st.success("命令执行完成。")
    else:
        st.error(f"命令失败，返回码 {result.returncode}")
    if result.stdout:
        st.code(result.stdout, language="text")
    if result.stderr:
        st.code(result.stderr, language="text")


def show_prediction_volume(output_path: Path, case_dir: Path) -> None:
    pred = np.load(output_path)
    if pred.ndim != 3:
        st.warning(f"预测结果维度不是 3D: {pred.shape}")
        return
    slice_index = st.slider("slice index", 0, pred.shape[0] - 1, pred.shape[0] // 2)
    mask = pred[slice_index]
    flair = load_flair_slice(case_dir, slice_index, pred.shape)

    col1, col2, col3 = st.columns(3)
    if flair is not None:
        col1.image(normalize_image(flair), caption="Flair", clamp=True, use_container_width=True)
        col3.image(make_overlay(flair, mask), caption="Overlay", clamp=True, use_container_width=True)
    else:
        col1.info("未找到可显示的 Flair 图像。")
        col3.info("缺少原图，无法生成 overlay。")
    col2.image(mask.astype(float) / max(float(mask.max()), 1.0), caption="Prediction mask", clamp=True, use_container_width=True)


def load_flair_slice(case_dir: Path, slice_index: int, target_shape: tuple[int, ...]) -> np.ndarray | None:
    flair_files = [path for path in case_dir.iterdir() if path.is_file() and "flair" in path.name.lower()]
    if not flair_files:
        return None
    path = flair_files[0]
    try:
        if path.suffix.lower() == ".npy":
            volume = np.load(path)
        else:
            import nibabel as nib

            volume = np.asarray(nib.load(str(path)).get_fdata(), dtype=np.float32)
    except Exception:
        return None
    if volume.ndim != 3:
        return None
    source_index = min(max(slice_index, 0), volume.shape[0] - 1)
    image = volume[source_index]
    if image.shape != target_shape[1:3]:
        return normalize_image(image)
    return image


def normalize_image(image: np.ndarray) -> np.ndarray:
    image = image.astype(np.float32)
    low, high = np.percentile(image, [1, 99])
    if high <= low:
        return np.zeros_like(image)
    return np.clip((image - low) / (high - low), 0.0, 1.0)


def make_overlay(image: np.ndarray, mask: np.ndarray) -> np.ndarray:
    base = normalize_image(image)
    rgb = np.repeat(base[..., None], 3, axis=-1)
    colors = np.array(
        [
            [0.0, 0.0, 0.0],
            [0.95, 0.20, 0.20],
            [0.20, 0.75, 0.25],
            [0.20, 0.45, 1.00],
        ],
        dtype=np.float32,
    )
    clipped = np.clip(mask.astype(int), 0, len(colors) - 1)
    active = clipped > 0
    rgb[active] = 0.45 * rgb[active] + 0.55 * colors[clipped[active]]
    return np.clip(rgb, 0.0, 1.0)


if __name__ == "__main__":
    main()
