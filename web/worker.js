// يشغّل المفسّر في خيط منفصل حتى يمكن إيقافه
const BASE = 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/';
const ready = (async () => {
  const { loadPyodide } = await import(BASE + 'pyodide.mjs');
  const py = await loadPyodide({ indexURL: BASE });
  for (const name of ['yaseer_errors.py', 'yaseer_messages.py', 'yaseer_math.py', 'yaseer_db.py', 'yaseer_text.py', 'yaseer_effects.py', 'yaseer_check.py', 'yaseer.py']) {
    const res = await fetch('../' + name, { cache: 'no-cache' });
    if (!res.ok) throw new Error(name);
    py.FS.writeFile(name, await res.text());
  }
  py.runPython(`
import sys
sys.path.insert(0, '.')
import yaseer

def run_web(src, inputs, arabic, mode, emit):
    lines, count = inputs.split('\\n') if inputs else [], 0
    def out(*parts):
        nonlocal count
        count += 1
        if count > 2000: raise KeyboardInterrupt
        emit(' '.join(parts))
    def ask(prompt):
        if not lines: raise yaseer.خطأ('اكتب الإجابة في خانة «المدخلات» قبل التشغيل')
        value = lines.pop(0); echo = prompt + value
        out(yaseer.localize(echo) if arabic else echo); return value
    yaseer.run(src, out, yaseer.make_env(out, ask, arabic=arabic), arabic=arabic, mode=mode)
`);
  return py;
})();
ready.then(() => postMessage({ type: 'ready' }), () => postMessage({ type: 'fail' }));

onmessage = async ({ data }) => {
  try {
    const py = await ready;
    if (/مفتاح_جديد|ش[\u064b-\u065f]*ف[\u064b-\u065f]*ر|فك_التشفير/.test(data.code))
      await py.loadPackage('cryptography');
    await py.loadPackagesFromImports('import sqlite3');
    py.globals.get('run_web')(data.code, data.inputs, data.arabic, data.mode, text => postMessage({ type: 'out', text }));
  } catch (e) {
    postMessage({ type: 'out', text: 'تعذر التشغيل. تحقق من الاتصال بالإنترنت.' });
  }
  postMessage({ type: 'done' });
};
