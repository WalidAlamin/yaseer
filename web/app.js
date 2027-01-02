import { highlight, LIB } from './highlight.js';
import { arabize, suggest } from './assist.js';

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

// الدروس تُقرأ من ملفاتها
const LESSONS = [
  '01_مرحبا',
  '02_المتغيرات',
  '03_الحساب',
  '04_الإدخال',
  '05_الشروط',
  '06_التكرار',
  '07_القوائم',
  '08_الدوال',
  '09_مشروع_الدرجات',
  '10_لعبة_التخمين',
];
function addLessons() {
  const group = document.createElement('optgroup');
  group.label = 'دروس للمبتدئين';
  for (const name of LESSONS) group.append(new Option(name.replace(/_/g, ' '), 'lesson:' + name));
  $('examples').append(group);
}

let current = null;
function complete(word) {
  const call = /^(?!باي$|ثابت_أويلر$)/.test(word) && LIB.split('|').includes(word)
    && !['π', 'ط', 'ه', 'ت'].includes(word);
  code.focus();
  code.setRangeText(word + (call ? '(' : ' '), code.selectionStart - current.prefix.length, code.selectionStart, 'end');
  paint();
}
function offer() {
  current = code.selectionStart === code.selectionEnd ? suggest(code.value, code.selectionStart) : null;
  $('complete').replaceChildren(...(current?.words ?? []).map(word => {
    const b = document.createElement('button');
    b.textContent = word;
    b.onpointerdown = e => e.preventDefault();  // تبقى لوحة المفاتيح مفتوحة
    b.onclick = () => complete(word);
    return b;
  }));
}

function paint() {
  const fixed = arabize(code.value);
  if (fixed !== code.value) {
    const { selectionStart: a, selectionEnd: b } = code;
    code.value = fixed;
    code.setSelectionRange(a, b);
  }
  $('lines').textContent = code.value.split('\n')
    .map((_, i) => (i + 1).toLocaleString('ar-EG', { useGrouping: false })).join('\n') + '\n ';
  offer();
  hl.innerHTML = highlight(code.value) + '\n ';
  sync();
  try { localStorage.setItem('yaseer-code', code.value); } catch {}
}
function sync() { $('lines').scrollTop = hl.scrollTop = code.scrollTop; hl.scrollLeft = code.scrollLeft; }
function insert(text) {
  code.focus();
  code.setRangeText(text, code.selectionStart, code.selectionEnd, 'end');
  paint();
}

code.addEventListener('input', e => { if (!e.isComposing) paint(); else { hl.innerHTML = highlight(code.value) + '\n '; offer(); } });
code.addEventListener('compositionend', paint);
code.addEventListener('click', offer);
code.addEventListener('keyup', e => { if (e.key.startsWith('Arrow')) offer(); });
code.addEventListener('scroll', sync);
code.addEventListener('keydown', e => {
  if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); run(); }
  else if (e.key === 'Enter') {
    // مسافة بادئة تلقائية
    e.preventDefault();
    const line = code.value.slice(0, code.selectionStart).split('\n').pop();
    const opens = /^\s*(إذا|اذا|وإلا|والا|كرر|طالما|لكل|دالة)(\s|:|$)/.test(line);
    insert('\n' + line.match(/^ */)[0] + (opens ? '    ' : ''));
  } else if (e.key === 'Tab' && !e.shiftKey) {
    e.preventDefault();
    current ? complete(current.words[0]) : insert('    ');
  }
  else if (e.key === 'Escape') code.blur();
});

for (const word of ['اطبع ', 'إذا ', 'وإلا', 'نهاية', 'لكل ', 'دالة ', ' = ', '"', '(', ')', '، ', '√', '²', '^', '×', '÷', '≤', '≥', '٪', '٫', 'π', 'ت']) {
  const b = document.createElement('button');
  b.textContent = word.trim() || word;
  b.onclick = () => insert(word);
  $('keys').append(b);
}
for (const name of Object.keys(EXAMPLES)) $('examples').add(new Option(name, name));
addLessons();
$('examples').onchange = async e => {
  const choice = e.target.value;
  e.target.value = '';
  if (!choice) return;
  if (!choice.startsWith('lesson:')) code.value = EXAMPLES[choice];
  else {
    const file = encodeURIComponent('أمثلة') + '/' + encodeURIComponent('دروس') + '/'
      + encodeURIComponent(choice.slice(7) + '.يسر');
    const res = await fetch('../' + file).catch(() => null);
    if (!res?.ok) { $('status').textContent = 'تعذر تحميل الدرس'; return; }
    code.value = await res.text();
  }
  paint();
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
function run(mode = 'شغل') {
  if ($('run').disabled) return;
  out.textContent = '';
  $('run').disabled = true; $('stop').disabled = false; $('status').textContent = 'يعمل…';
  timer = setTimeout(() => halt('أُوقف البرنامج: تجاوز ٣٠ ثانية'), 30000);
  worker.postMessage({ code: code.value, inputs: $('inputs').value, arabic: $('arabic').checked, mode });
}
$('run').onclick = () => run();
$('check').onclick = () => run('افحص');
$('test').onclick = () => run('اختبر');
$('stop').onclick = () => halt('أُوقف البرنامج');

let saved = null;
try { saved = localStorage.getItem('yaseer-code'); } catch {}
code.value = saved ?? EXAMPLES['الدرجات'];
paint();
start();
