#!/usr/bin/env python3
"""يسير: لغة برمجة عربية بسيطة. الاستخدام: python yaseer.py برنامج.يسر"""
import ast, hashlib, os, re, sys

from yaseer_errors import خطأ
from yaseer_messages import explain
from yaseer_math import LIB as MATH, clean, tidy, power
from yaseer_db import db_tools
from yaseer_text import diacritize
from yaseer_effects import Effects, OWNER, SERVICES
from yaseer_check import check_tree

TASHKEEL = re.compile('[\u064b-\u065f\u0670\u0640]')

TOKEN = re.compile(r'''(?P<skip>[ \t\r\u200e\u200f\u061c]+|(?:\#|//)[^\n]*)|(?P<block>/\*(?s:.*?)\*/)|(?P<open>/\*)|(?P<nl>\n)
 |(?P<imag>\d+(?:[.٫]\d+)?ت(?![\w\u064b-\u065f]))|(?P<num>\d+(?:[.٫]\d+)?)|(?P<sup>[⁰¹²³⁴-⁹]+)|(?P<str>"[^"\n]*"|«[^»\n]*»)
 |(?P<name>∫|(?![⁰¹²³⁴-⁹])[^\W\d](?:(?![⁰¹²³⁴-⁹])[\w\u064b-\u065f\u0670\u0640])*)
 |(?P<op>==|!=|<=|>=|[-+*/%٪=<>()\[\],،:^!√×÷≤≥≠])''', re.X)
SYMBOLS = {'،':',', '٪':'%', '×':'*', '÷':'/', '≤':'<=', '≥':'>=', '≠':'!='}
SUPER = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')
ALIAS = {'ادخال':'إدخال', 'تاكد':'تأكد', 'اذا':'إذا','والا':'وإلا','او':'أو','ارجع':'أرجع','اطبع':'اطبع','الى':'إلى'}
RESERVED = {'اطبع','إذا','وإلا','نهاية','كرر','مرات','طالما','لكل','في','دالة','أرجع','و','أو','ليس','صح','خطأ',
            'يحتاج','اختبار','بديل','تأكد'}

def lex(src):
    out, pos, line, opened = [], 0, 1, []  # أسطر الأقواس المفتوحة
    while pos < len(src):
        m = TOKEN.match(src, pos)
        if not m:
            if src[pos] in '"«': raise خطأ('نص غير مغلق: أضف علامة التنصيص في آخره', line)
            raise خطأ(f'رمز غير مفهوم: {src[pos]}', line)
        k, v, pos = m.lastgroup, m.group(), m.end()
        if k == 'skip': continue
        if k == 'open': raise خطأ('تعليق غير مغلق: أضف */ في آخره', line)
        if k == 'block':
            if '\n' in v: out.append(('nl', '\n', line))
            line += v.count('\n'); continue
        if k == 'name':
            v = TASHKEEL.sub('', v)  # «شفّر» و«شفر» اسم واحد
            v = ALIAS.get(v, v)
        if k == 'op': v = SYMBOLS.get(v, v)
        if k == 'op' and v in '([': opened.append(line)
        if k == 'op' and v in ')]' and opened: opened.pop()
        if not (k == 'nl' and opened): out.append((k, v, line))
        if k == 'nl': line += 1
    if opened: raise خطأ('قوس مفتوح لم يُغلق: أضف ) أو ]', opened[0])
    return out + [('nl', '\n', line), ('eof', '', line)]

class Parser:
    def __init__(self, toks): self.t, self.i, self.depth, self.tests = toks, 0, 0, 0
    @property
    def cur(self): return self.t[self.i]
    def is_(self, v): return self.cur[1] == v and self.cur[0] in ('name','op')
    def next(self):
        tok = self.cur; self.i += 1; return tok
    def accept(self, v):
        if self.is_(v): self.next(); return True
        return False
    def expect(self, v):
        if not self.accept(v): self.fail(f'كنت أنتظر «{v}»')
    def fail(self, msg): raise خطأ(msg, self.cur[2])
    def at(self, node, line):
        node.lineno = node.end_lineno = line; node.col_offset = node.end_col_offset = 0
        return node
    def name(self):
        k, v, _ = self.cur
        if k != 'name' or v in RESERVED: self.fail('كنت أنتظر اسماً')
        self.next(); return 'u_' + v
    def end_line(self):
        self.accept(':')
        if self.cur[1] == '=': self.fail('للمقارنة استخدم == وليس =')
        if self.cur[0] != 'nl': self.fail(f'كلام زائد في آخر السطر: {self.cur[1]}')
        self.next()
    def block(self, *stops, opened=None):
        body = []
        while True:
            while self.cur[0] == 'nl': self.next()
            if self.cur[0] == 'eof':
                if stops: raise خطأ(f'نسيت كلمة «نهاية» للكتلة التي تبدأ في السطر {opened}', opened)
                return body
            if any(self.is_(s) for s in stops): return body or [self.at(ast.Pass(), self.cur[2])]
            body.append(self.test() if not stops and self.is_('اختبار') else self.statement())
    def function(self, name, params, body, decorators, line):
        args = ast.arguments(posonlyargs=[], args=params, kwonlyargs=[], kw_defaults=[], defaults=[])
        node = ast.FunctionDef(name=name, args=args, body=body, decorator_list=decorators)
        node.type_params = []
        return self.at(node, line)
    def test(self):
        line = self.cur[2]; self.expect('اختبار')
        if self.cur[0] != 'str': self.fail('اكتب اسم الاختبار بين علامتي تنصيص')
        title = self.next()[1][1:-1]; self.end_line(); body = []
        while True:
            while self.cur[0] == 'nl': self.next()
            if self.accept('نهاية'): break
            if self.cur[0] == 'eof': raise خطأ(f'نسيت كلمة «نهاية» للاختبار في السطر {line}', line)
            if self.accept('بديل'):
                at = self.cur[2]; name = self.name()[2:]
                if name not in OWNER: self.fail(f'«{name}» ليست خدمة يمكن استبدالها')
                self.expect('('); params = []
                while not self.accept(')'):
                    params.append(self.at(ast.arg(self.name()), at))
                    if not self.is_(')'): self.expect(',')
                body.append(self.function('_fake', params, self.closed(), [], at))
                fake = self.at(ast.Name('_fake', ast.Load()), at)
                body.append(self.at(ast.Expr(self.call('_install', [self.at(ast.Constant(name), at), fake], at)), at))
            else: body.append(self.statement())
        self.tests += 1
        label = self.call('_test', [self.at(ast.Constant(title), line)], line)
        return self.function(f'_t{self.tests}', [], body or [self.at(ast.Pass(), line)], [label], line)
    def closed(self):
        line = self.cur[2]; self.end_line()
        body = self.block('نهاية', opened=line); self.expect('نهاية'); return body
    def statement(self):
        line = self.cur[2]
        if self.is_('نهاية'): self.fail('«نهاية» زائدة: لا توجد كتلة مفتوحة لتغلقها')
        if self.is_('وإلا'): self.fail('«وإلا» دون «إذا» قبلها')
        if self.accept('اطبع'):
            args = [self.expr()]
            while self.accept(','): args.append(self.expr())
            node = ast.Expr(self.call('_print', args, line))
        elif self.accept('إذا'):
            test = self.expr(); self.end_line()
            body = self.block('وإلا', 'نهاية', opened=line); other = []
            if self.accept('وإلا'):
                if self.is_('إذا'):
                    return self.at(ast.If(test, body, [self.statement()]), line)
                self.end_line(); other = self.block('نهاية', opened=line)
            self.expect('نهاية'); node = ast.If(test, body, other)
        elif self.accept('كرر'):
            n = self.expr(); self.expect('مرات'); self.depth += 1
            var = self.at(ast.Name(f'_i{self.depth}', ast.Store()), line)
            node = ast.For(var, self.call('_times', [n], line), self.closed(), [])
            self.depth -= 1
        elif self.accept('طالما'):
            test = self.expr(); node = ast.While(test, self.closed(), [])
        elif self.accept('لكل'):
            var = self.at(ast.Name(self.name(), ast.Store()), line); self.expect('في')
            seq = self.expr(); node = ast.For(var, seq, self.closed(), [])
        elif self.accept('دالة'):
            fname = self.name(); self.expect('('); params = []
            while not self.accept(')'):
                params.append(self.at(ast.arg(self.name()), line))
                if not self.is_(')'): self.expect(',')
            if len({p.arg for p in params}) != len(params): self.fail('اسم مكرر في الدالة')
            args = ast.arguments(posonlyargs=[], args=params, kwonlyargs=[], kw_defaults=[], defaults=[])
            needs = []
            if self.accept('يحتاج'):
                while True:
                    service = self.cur[1]
                    if service not in SERVICES:
                        self.fail('الخدمات المعروفة بعد «يحتاج»: ' + '، '.join(SERVICES))
                    self.next(); needs.append(self.at(ast.Constant(service), line))
                    if not self.accept(','): break
            node = ast.FunctionDef(name=fname, args=args, body=self.closed(),
                                   decorator_list=[self.call('_needs', needs, line)])
            node.type_params = []
            return self.at(node, line)
        elif self.is_('اختبار'):
            self.fail('«اختبار» يكتب في أول مستوى من البرنامج، لا داخل كتلة')
        elif self.is_('بديل'):
            self.fail('«بديل» يكتب داخل «اختبار» فقط')
        elif self.accept('تأكد'):
            e = self.expr()
            if isinstance(e, ast.Compare) and isinstance(e.ops[0], ast.Eq):
                node = ast.Expr(self.call('_equal', [e.left, e.comparators[0]], line))
            else: node = ast.Expr(self.call('_assert', [e], line))
        elif self.accept('أرجع'):
            node = ast.Return(self.expr())
        else:
            e = self.expr()
            if self.accept('='):
                if isinstance(e, ast.Name):
                    e.ctx = ast.Store(); node = ast.Assign([e], self.expr())
                elif isinstance(e, ast.Call) and getattr(e.func, 'id', '') == '_get':
                    node = ast.Expr(self.call('_set', [*e.args, self.expr()], line))
                else: self.fail('لا يمكن الإسناد إلى هذا')
            else: node = ast.Expr(e)
        if self.cur[0] != 'nl': self.fail(f'لم أفهم «{self.cur[1]}» هنا. ربما نسيت فاصلة أو عملية قبلها')
        return self.at(node, line)
    def call(self, fn, args, line):
        return self.at(ast.Call(self.at(ast.Name(fn, ast.Load()), line), args, []), line)
    LEVELS = [['أو'], ['و'], ['ليس'], ['==','!=','<','>','<=','>='], ['+','-'], ['*','/','%']]
    OPS = {'+':ast.Add,'-':ast.Sub,'*':ast.Mult,'/':ast.Div,'%':ast.Mod,'==':ast.Eq,
           '!=':ast.NotEq,'<':ast.Lt,'>':ast.Gt,'<=':ast.LtE,'>=':ast.GtE}
    def expr(self, lv=0):
        if lv == len(self.LEVELS): return self.unary()
        line = self.cur[2]
        if lv == 2:
            if self.accept('ليس'): return self.at(ast.UnaryOp(ast.Not(), self.expr(2)), line)
            return self.expr(3)
        left = self.expr(lv+1)
        while self.cur[0] in ('op','name') and self.cur[1] in self.LEVELS[lv]:
            op = self.next()[1]; right = self.expr(lv+1)
            if lv < 2: n = ast.BoolOp(ast.Or() if lv == 0 else ast.And(), [left, right])
            elif lv == 3: n = ast.Compare(left, [self.OPS[op]()], [right])
            else: n = ast.BinOp(left, self.OPS[op](), right)
            left = self.at(n, line)
        return left
    def unary(self):
        line = self.cur[2]
        if self.accept('-'): return self.at(ast.UnaryOp(ast.USub(), self.unary()), line)
        if self.accept('√'): return self.call('_sqrt', [self.unary()], line)
        node = self.postfix()
        # الأس أسبق من السالب: -٢² = -٤
        if self.cur[0] == 'sup':
            n = self.at(ast.Constant(int(self.next()[1].translate(SUPER))), line)
            node = self.call('_pow', [node, n], line)
        if self.accept('^'): node = self.call('_pow', [node, self.unary()], line)
        return node
    def postfix(self):
        line = self.cur[2]
        node = self.atom()
        while True:
            if self.accept('('): node = self.at(ast.Call(node, self.items(')'), []), line)
            elif self.accept('['):
                idx = self.expr(); self.expect(']')
                # الترقيم يبدأ من 1
                node = self.call('_get', [node, idx], line)
            elif self.accept('!'): node = self.call('_fact', [node], line)
            else: return node
    def items(self, close):
        out = []
        while not self.accept(close):
            out.append(self.expr())
            if not self.is_(close): self.expect(',')
        return out
    def atom(self):
        k, v, line = self.cur
        if k == 'num':
            self.next(); v = v.replace('٫','.')
            return self.at(ast.Constant(float(v) if '.' in v else int(v)), line)
        if k == 'imag':
            self.next()
            return self.at(ast.Constant(complex(0, float(v[:-1].replace('٫','.')))), line)
        if k == 'str': self.next(); return self.at(ast.Constant(v[1:-1]), line)
        if v in ('صح','خطأ'): self.next(); return self.at(ast.Constant(v == 'صح'), line)
        if self.accept('('):
            e = self.expr(); self.expect(')'); return e
        if self.accept('['): return self.at(ast.List(self.items(']'), ast.Load()), line)
        return self.at(ast.Name(self.name(), ast.Load()), line)

DIGITS = str.maketrans('0123456789.', '٠١٢٣٤٥٦٧٨٩٫')

TOKEN_ASCII = re.compile(r'[A-Za-z0-9_+/=.\-]+')

def localize(text):
    """يعرّب الأرقام داخل أي نص معروض، ويترك الرموز اللاتينية كالمفاتيح والبصمات"""
    def fix(m):
        t = m[0]
        if re.search('[A-Za-z]', t): return t
        if re.fullmatch(r'-?\d+\.\d+\.?', t): t = re.sub(r'(?<=\d)\.(?=\d)', '٫', t)
        return t.translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))
    return TOKEN_ASCII.sub(fix, text)

def show(v, arabic=False):
    rec = lambda x: show(x, arabic)
    if v is True: return 'صح'
    if v is False: return 'خطأ'
    if v is None: return 'لا شيء'
    if isinstance(v, list): return '[' + '، '.join(map(rec, v)) + ']'
    if isinstance(v, dict): return '{' + '، '.join(f'{rec(k)}: {rec(x)}' for k, x in v.items()) + '}'
    if isinstance(v, complex):
        z = clean(v)
        if isinstance(z, complex):
            re_, im = tidy(z.real), tidy(z.imag)
            unit = ('' if abs(im) == 1 else rec(abs(im))) + 'ت'
            if re_ == 0: return ('-' if im < 0 else '') + unit
            return f"{rec(re_)} {'-' if im < 0 else '+'} {unit}"
        v = z
    if isinstance(v, (int, float)):
        text = format(v, '.12g') if isinstance(v, float) else str(v)
        return text.translate(DIGITS) if arabic else text
    return str(v)

def index(i):
    if not isinstance(i, int) or i < 1: raise خطأ('الموضع عدد صحيح يبدأ من 1')
    return i - 1

def get(box, key):
    return box[key] if isinstance(box, dict) else box[index(key)]

def put(box, key, value):
    if isinstance(box, dict): box[key] = value
    else: box[index(key)] = value

def number(s):
    try: return int(s)
    except ValueError:
        try: return float(str(s).replace('٫','.'))
        except ValueError: raise خطأ(f'ليس عدداً: {s}')

LIB = {
    'اسأل': None,
    'عدد': number, 'نص': show, 'طول': len,
    'أضف': lambda l, x: l.append(x),
    'مدى': lambda a, b: list(range(a, b+1)),
    'أزل_التشكيل': lambda s: TASHKEEL.sub('', s),
    'وحد_الحروف': lambda s: re.sub('[أإآ]', 'ا', TASHKEEL.sub('', s)).replace('ى','ي'),
    'كلمات': lambda s: re.findall(r'[\w\u064b-\u065f\u0670]+', s),
    'استبدل': lambda s, a, b: s.replace(a, b),
    'قسّم': lambda s, sep: s.split(sep),
    'يحتوي': lambda box, x: x in box,
    'قاموس': dict,
    'مفاتيح': lambda d: list(d.keys()),
    'بصمة': lambda s: hashlib.sha256(s.encode()).hexdigest(),
    'مفتاح_جديد': lambda: fernet().generate_key().decode(),
    'شفّر': lambda s, key: cipher(key).encrypt(s.encode()).decode(),
    'فك_التشفير': lambda token, key: decrypt(token, key),
}
LIB.update(MATH)
LIB['شكّل'] = diacritize
LIB = {TASHKEEL.sub('', k): v for k, v in LIB.items()}
for _name, _f in LIB.items():
    if getattr(_f, '__name__', '') == '<lambda>': _f.__qualname__ = 'u_' + _name

def fernet():
    try: from cryptography.fernet import Fernet
    except ImportError: raise خطأ('التشفير يحتاج: pip install cryptography')
    return Fernet

def cipher(key):
    try: return fernet()(key)
    except (ValueError, TypeError): raise خطأ('المفتاح غير صالح')

def decrypt(token, key):
    c = cipher(key)
    from cryptography.fernet import InvalidToken
    try: return c.decrypt(token.encode()).decode()
    except InvalidToken: raise خطأ('تعذر فك التشفير: المفتاح خاطئ أو النص تغيّر')

MAX_FILE = 10_000_000

def file_tools(allowed):
    # لا يُقرأ إلا ملف أذن به المستخدم من خارج البرنامج
    ok = {os.path.realpath(p) for p in allowed}
    def read(path):
        real = os.path.realpath(path)
        if real not in ok: raise خطأ(f'لا يوجد إذن بقراءة «{path}»')
        try:
            if not os.path.isfile(real): raise خطأ(f'ليس ملفاً عادياً: {path}')
            with open(real, 'rb') as f: data = f.read(MAX_FILE + 1)
        except OSError: raise خطأ(f'تعذرت قراءة «{path}»')
        if len(data) > MAX_FILE: raise خطأ('الملف أكبر من ١٠ ميغابايت')
        return data
    return {'u_اقرأ': lambda p: read(p).decode('utf-8-sig', 'replace').splitlines(),
            'u_بصمة_ملف': lambda p: hashlib.sha256(read(p)).hexdigest()}

def make_env(out=print, ask=input, allowed=(), databases=(), arabic=False):
    # لا يصل البرنامج إلا إلى ما في هذا القاموس
    fix = localize if arabic else str
    effects = Effects()
    env = {'__builtins__': {}, '_get': get, '_set': put,
            '_times': lambda n: range(n),
            '_print': lambda *a: out(*(fix(show(x, arabic)) for x in a)),
            '_show': lambda v: None if v is None else out(fix(show(v, arabic))),
            '_pow': power, '_sqrt': MATH['جذر'], '_fact': MATH['مضروب'],
            **{'u_'+k: v for k, v in LIB.items()},
            'u_اسأل': lambda q='': ask(q + ' '),
            'u_نص': lambda v: show(v, arabic),
            **file_tools(allowed),
            **{'u_' + TASHKEEL.sub('', k): v for k, v in db_tools(databases).items()}}
    for name in OWNER:
        env['u_' + name] = effects.guard(name, env['u_' + name])

    def check_true(value):
        if not value: raise خطأ('لم يتحقق الشرط بعد «تأكد»')
    def check_equal(a, b):
        if a != b: raise خطأ(f'المتوقع {show(b, arabic)}، والناتج {show(a, arabic)}')
    def install(name, fake):
        env['u_' + name] = effects.guard(name, fake)
    env.update(_effects=effects, _needs=effects.needs, _test=effects.test,
               _install=install, _assert=check_true, _equal=check_equal)
    return env

def script_line(error):
    """آخر سطر من برنامج يسير مرّ به الخطأ"""
    line, tb = None, error.__traceback__
    while tb:
        if tb.tb_frame.f_code.co_filename == '<يسير>': line = tb.tb_lineno
        tb = tb.tb_next
    return line

def location(error):
    line = script_line(error)
    return f' (السطر {line})' if line else ''

def assigned(src):
    """الأسماء التي يعرّفها البرنامج، لاقتراح التصحيح"""
    try: t = lex(src)
    except خطأ: return []
    return [v for i, (k, v, _) in enumerate(t[:-1]) if k == 'name' and v not in RESERVED
            and (t[i+1][1] == '=' or i and t[i-1][1] in ('دالة', 'لكل'))]

def run(src, out=print, env=None, allowed=(), databases=(), arabic=False, mode='شغل'):
    try:
        p = Parser(lex(src))
        body = p.block()
        # كما في Jupyter: تظهر قيمة آخر تعبير
        if env is not None and body and isinstance(body[-1], ast.Expr):
            last = body[-1]
            last.value = p.call('_show', [last.value], last.lineno)
        say = lambda text: out(localize(text) if arabic else text)
        tree = ast.Module(body=body, type_ignores=[])
        if mode == 'افحص':
            compile(tree, '<يسير>', 'exec')
            problems = check_tree(tree, {*LIB, *OWNER})
            for line, msg in problems: say(f'السطر {line}: {msg}')
            say(f'وجدت {len(problems)} من المشاكل' if problems else 'لا مشاكل')
            return not problems
        if env is None:
            env = make_env(out, allowed=allowed, databases=databases, arabic=arabic)
        effects = env['_effects']
        if mode == 'اختبر':
            # التعريفات والمتغيرات والاختبارات فقط، دون أي خدمة حقيقية
            tree.body = [n for n in body if isinstance(n, (ast.FunctionDef, ast.Assign))]
            effects.testing, effects.current, effects.tests = True, set(), []
        exec(compile(tree, '<يسير>', 'exec'), env)
        if mode != 'اختبر': return True
        if not effects.tests:
            say('لا توجد اختبارات في هذا البرنامج'); return True
        def report(name, error):
            if error is None: say(f'✓ {name}')
            else: say(f'✗ {name}: ' + explain(error, list(LIB))[0] + location(error))
        failed = effects.run_tests(env, report)
        say(f'نجح {len(effects.tests) - failed} من {len(effects.tests)}')
        return not failed
    except Exception as e: error = e
    except KeyboardInterrupt as e: error = e
    known = [*LIB, *assigned(src), *(k[2:] for k in (env or {}) if k.startswith('u_'))]
    msg, line = explain(error, known)
    line = script_line(error) or line
    message = f"خطأ{f' في السطر {line}' if line else ''}: {msg}"
    out(localize(message) if arabic else message)
    return False

def main():
    args, allowed, databases = sys.argv[1:], [], []
    # الأرقام العربية هي الأصل
    arabic = '--أرقام-غربية' not in args
    args = [a for a in args if a not in ('--أرقام-عربية', '--أرقام-غربية')]
    modes = {'شغل': 'شغل', 'افحص': 'افحص', 'اختبر': 'اختبر'}
    mode = modes.get(TASHKEEL.sub('', args[0])) if args else None
    if mode: args = args[1:]
    flags = {'--اقرأ': allowed, '--read': allowed, '--قاعدة': databases, '--db': databases}
    while len(args) >= 2 and args[0] in flags:
        flags[args[0]].append(args[1]); args = args[2:]
    if len(args) != 1: sys.exit('الاستخدام: python yaseer.py [شغّل|افحص|اختبر] [--اقرأ ملف] [--قاعدة ملف] برنامج.يسر')
    with open(args[0], encoding='utf-8-sig') as f:
        sys.exit(0 if run(f.read(), allowed=allowed, databases=databases, arabic=arabic, mode=mode or 'شغل') else 1)

if __name__ == '__main__': main()
