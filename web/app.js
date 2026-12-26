import { highlight } from './highlight.js';

const $ = id => document.getElementById(id);
const code = $('code'), hl = $('hl'), out = $('out');
const EXAMPLES = {
  'مرحباً': 'الاسم = اسأل("ما اسمك؟")\nاطبع "مرحباً يا"، الاسم\n',
  'الدرجات': 'الدرجات = [٨٥، ٤٢، ٩٣]\nلكل د في الدرجات\n    إذا د >= ٥٠\n        اطبع د، "ناجح"\n    وإلا\n        اطبع د، "راسب"\n    نهاية\nنهاية\n',
  'الدوال': 'دالة مربع(س)\n    أرجع س * س\nنهاية\n\nلكل ع في مدى(١، ٥)\n    اطبع ع، مربع(ع)\nنهاية\n',
  'الرياضيات': 'اطبع "جا ٣٠ ="، جا(٣٠)\n\nدالة د(س)\n    أرجع س * س\nنهاية\n\nاطبع "المشتقة عند ٣:"، مشتقة(د، ٣)\nاطبع "التكامل من ٠ إلى ٣:"، تكامل(د، ٠، ٣)\nاطبع "حل المعادلتين:"، حل_معادلات([[٢، ١]، [١، ٣]]، [٥، ١٠])\n',
  'الإحصاء': 'د = [٤، ٨، ٦، ٥، ٧]\nاطبع "المتوسط:"، متوسط(د)\nاطبع "الوسيط:"، وسيط(د)\nاطبع "σ ="، σ(د)\nاطبع "ق(٥، ٢) ="، ق(٥، ٢)\n',
  'الأعداد المركبة': 'ع = ٣ + ٤ت\nاطبع "المقياس:"، مقياس(ع)\nاطبع "المرافق:"، مرافق(ع)\nاطبع "ت² ="، ت²\nاطبع "حل س² - ٢س + ٥ = ٠:"، حل_تربيعية(١، -٢، ٥)\n',
  'معادلة تفاضلية': '# ص\' = ص ، ص(٠) = ١\nدالة د(س، ص)\n    أرجع ص\nنهاية\n\nاطبع "ص(١) ="، معادلة_تفاضلية(د، ٠، ١، ١)\n',
  'المالية': 'اطبع "القسط الشهري:"، قسط_شهري(١٠٠٠٠، ٥، ١٢)\nاطبع "بعد ٣ سنوات:"، فائدة_مركبة(١٠٠٠، ٧، ٣)\n',
  'قاعدة بيانات': 'ق = قاعدة("ذاكرة")\nأنشئ_جدول(ق، "طلاب"، ["الاسم"، "الدرجة"])\nأدرج(ق، "طلاب"، ["سارة"، ٩٠])\nأدرج(ق، "طلاب"، ["علي"، ٤٥])\nاطبع اختر(ق، "طلاب"، "الدرجة"، ">="، ٥٠)\n',
  'التشفير': 'المفتاح = مفتاح_جديد()\nسري = شفّر("موعدنا غداً"، المفتاح)\nاطبع فك_التشفير(سري، المفتاح)\n',
};

function paint() {
  hl.innerHTML = highlight(code.value) + '\n ';
  sync();
  try { localStorage.setItem('yaseer-code', code.value); } catch {}
}
function sync() { hl.scrollTop = code.scrollTop; hl.scrollLeft = code.scrollLeft; }
function insert(text) {
  code.focus();
  code.setRangeText(text, code.selectionStart, code.selectionEnd, 'end');
  paint();
}

code.addEventListener('input', paint);
code.addEventListener('scroll', sync);
code.addEventListener('keydown', e => {
  if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); run(); }
  else if (e.key === 'Enter') {
    // مسافة بادئة تلقائية
    e.preventDefault();
    const line = code.value.slice(0, code.selectionStart).split('\n').pop();
    const opens = /^\s*(إذا|اذا|وإلا|والا|كرر|طالما|لكل|دالة)(\s|:|$)/.test(line);
    insert('\n' + line.match(/^ */)[0] + (opens ? '    ' : ''));
  } else if (e.key === 'Tab' && !e.shiftKey) { e.preventDefault(); insert('    '); }
  else if (e.key === 'Escape') code.blur();
});

for (const word of ['اطبع ', 'إذا ', 'وإلا', 'نهاية', 'لكل ', 'دالة ', ' = ', '"', '(', ')', '، ', '√', '²', '^', '×', '÷', '≤', '≥', 'π', 'ت']) {
  const b = document.createElement('button');
  b.textContent = word.trim() || word;
  b.onclick = () => insert(word);
  $('keys').append(b);
}
for (const name of Object.keys(EXAMPLES)) $('examples').add(new Option(name, name));
$('examples').onchange = e => {
  if (e.target.value) { code.value = EXAMPLES[e.target.value]; paint(); }
  e.target.value = '';
};

let worker, timer;
function start() {
  $('run').disabled = true; $('stop').disabled = true;
  $('status').textContent = 'جارٍ تحميل المفسّر…';
  worker = new Worker('worker.js', { type: 'module' });
  worker.onmessage = ({ data }) => {
    if (data.type === 'out') out.textContent += data.text + '\n';
    else if (data.type === 'fail') $('status').textContent = 'تعذر التحميل. حدّث الصفحة.';
    else { clearTimeout(timer); $('run').disabled = false; $('stop').disabled = true; $('status').textContent = 'جاهز'; }
  };
}
function halt(message) {
  clearTimeout(timer); worker.terminate(); out.textContent += message + '\n'; start();
}
function run() {
  if ($('run').disabled) return;
  out.textContent = '';
  $('run').disabled = true; $('stop').disabled = false; $('status').textContent = 'يعمل…';
  timer = setTimeout(() => halt('أُوقف البرنامج: تجاوز ٣٠ ثانية'), 30000);
  worker.postMessage({ code: code.value, inputs: $('inputs').value, arabic: $('arabic').checked });
}
$('run').onclick = run;
$('stop').onclick = () => halt('أُوقف البرنامج');

let saved = null;
try { saved = localStorage.getItem('yaseer-code'); } catch {}
code.value = saved ?? EXAMPLES['الدرجات'];
paint();
start();
