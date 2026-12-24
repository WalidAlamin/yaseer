"""يسجّل نواة يسير في Jupyter. شغّله من داخل مجلد المشروع."""
import json, os, sys, tempfile
from jupyter_client.kernelspec import KernelSpecManager

here = os.path.dirname(os.path.abspath(__file__))
spec = {'argv': [sys.executable, os.path.join(here, 'yaseer_kernel.py'), '-f', '{connection_file}'],
        'display_name': 'يسير', 'language': 'yaseer'}
with tempfile.TemporaryDirectory() as d:
    with open(os.path.join(d, 'kernel.json'), 'w', encoding='utf-8') as f:
        json.dump(spec, f, ensure_ascii=False)
    KernelSpecManager().install_kernel_spec(d, 'yaseer', user=True)
print('تم التثبيت. شغّل: jupyter lab ثم اختر «يسير»')
