# HTS-Net Streamlit Visual Console

This folder is an independent visual entry point for the project. It does not
modify the existing `src/train.py`, `src/test.py`, `src/infer.py`, model code,
dataset code, or configuration files.

## Start

```powershell
cd D:\srt2026\teacher_student
streamlit run app\app.py


python.exe -m streamlit run app\app.py
```

If Streamlit is not installed in the active environment:

```powershell
D:\code\miniconda\envs\srt2026\python.exe -m pip install -r app\requirements.txt
```

## Pages

- `模型选择`: scan training runs and show model summaries.
- `测试评估`: call the existing `src/test.py`, then display metrics and charts.
- `单病例推理`: call the existing `src/infer.py`, then browse prediction slices.
- `历史结果`: browse old `src/result/test` outputs.

## Notes

- The app calls existing scripts through subprocess.
- Test case count is passed to `test.py` via stdin.
- Inference outputs are saved under `outputs/app`.
