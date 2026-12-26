"""نواة Jupyter للغة يسير."""
import os
from ipykernel.kernelbase import Kernel
from ipykernel.kernelapp import IPKernelApp
import yaseer

class YaseerKernel(Kernel):
    implementation, implementation_version = 'yaseer', '0.1'
    banner = 'يسير 0.1'
    language_info = {'name': 'yaseer', 'mimetype': 'text/plain', 'file_extension': '.يسر'}

    def __init__(self, **kw):
        super().__init__(**kw)
        paths = lambda name: filter(None, os.environ.get(name, '').split(os.pathsep))
        self.env = yaseer.make_env(self.write, lambda q: self.raw_input(q), arabic=True,
                                   allowed=paths('YASEER_READ'), databases=paths('YASEER_DB'))

    def write(self, *parts):
        # علامة RLM ليظهر السطر من اليمين
        self.send_response(self.iopub_socket, 'stream',
                           {'name': 'stdout', 'text': '\u200f' + ' '.join(parts) + '\n'})

    def do_execute(self, code, silent, store_history=True, user_expressions=None,
                   allow_stdin=False, **kw):
        self._allow_stdin = allow_stdin  # ضروري حتى تعمل «اسأل»
        out = (lambda *a: None) if silent else self.write
        ok = yaseer.run(code, out, self.env, arabic=True)
        base = {'execution_count': self.execution_count}
        if ok:
            return {'status': 'ok', 'payload': [], 'user_expressions': {}, **base}
        return {'status': 'error', 'ename': 'خطأ', 'evalue': '', 'traceback': [], **base}

if __name__ == '__main__':
    IPKernelApp.launch_instance(kernel_class=YaseerKernel)
