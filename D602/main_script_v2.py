import nbformat
from nbconvert.preprocessors import ExecutePreprocessor
import os
import warnings
warnings.filterwarnings('ignore')
os.chdir("C:\\Users\\amadi")

script_1 = "D602 import v2.ipynb"
script_2 = "D602 task 2 clean v2.ipynb"
script_3 = "ml_experiment_v2.ipynb"
for script in [script_1, script_2, script_3]:
    with open(script) as f:
        nb = nbformat.read(f, as_version=4)
    ep = ExecutePreprocessor(timeout=600, kernel_name="python3")
    ep.preprocess(nb, {"metadata": {"path": "C:\\Users\\amadi"}})
