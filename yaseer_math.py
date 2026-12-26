"""مكتبة الرياضيات في يسير: بايثون فقط، لتعمل في الحاسوب والمتصفح."""
import cmath, math, random
import statistics
from fractions import Fraction
from yaseer_errors import خطأ

MAX_N = 100

def tidy(x):
    """يزيل ضجيج الفاصلة العشرية: 0.49999999999999994 تصبح 0.5"""
    if isinstance(x, float):
        if not math.isfinite(x): raise خطأ('النتيجة غير معرّفة أو أكبر من اللازم')
        x = float(format(x, '.12g'))
        if x.is_integer() and abs(x) < 1e15: return int(x)
    return x

def clean(z):
    """يعيد العدد المركب حقيقياً إن انعدم جزؤه التخيلي"""
    if isinstance(z, complex):
        scale = max(1, abs(z)) * 1e-12
        if abs(z.imag) < scale: return tidy(z.real)
        return complex(0 if abs(z.real) < scale else z.real, z.imag)
    return tidy(z)

# ---------- دوال أساسية ومثلثات ----------
def power(a, b):
    if isinstance(a, int) and isinstance(b, int) and b > 0:
        if a.bit_length() * b > 10_000: raise خطأ('الأس أكبر من اللازم')
        return a ** b
    if isinstance(a, complex) or isinstance(b, complex): return clean(a ** b)
    return tidy(math.pow(a, b))

def trig(f):   # بالدرجات
    return lambda d: tidy(round(f(math.radians(d)), 12))

def tan_deg(d):
    if d % 180 == 90: raise خطأ('الظل غير معرّف عند هذه الزاوية')
    return trig(math.tan)(d)

def arc(f):    # تعيد درجات
    return lambda x: tidy(math.degrees(f(x)))

# ---------- التفاضل والتكامل (عددياً) ----------
def derivative(f, x):
    h = 1e-5 * max(1, abs(x))
    return tidy(float(format((-f(x+2*h) + 8*f(x+h) - 8*f(x-h) + f(x-2*h)) / (12*h), '.8g')))

def second_derivative(f, x):
    h = 1e-4 * max(1, abs(x))
    return tidy(float(format((f(x+h) - 2*f(x) + f(x-h)) / h**2, '.5g')))

def integral(f, a, b, n=1000):   # قاعدة سيمبسون
    if not isinstance(n, int) or not 2 <= n <= 100_000: raise خطأ('عدد الأقسام بين ٢ و١٠٠٠٠٠')
    n += n % 2
    h = (b - a) / n
    s = f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i*h) for i in range(1, n))
    return tidy(float(format(s * h / 3, '.10g')))

def limit(f, x):
    h = 1e-6
    left, right = f(x - h), f(x + h)
    if abs(left - right) > 1e-3 * max(1, abs(left)): raise خطأ('النهاية غير موجودة على ما يبدو')
    return tidy(float(format((left + right) / 2, '.6g')))

def solve(f, a, b):   # التنصيف
    fa, fb = f(a), f(b)
    if fa == 0: return a
    if fb == 0: return b
    if fa * fb > 0: raise خطأ('يجب أن تختلف إشارة الدالة بين طرفي المجال')
    for _ in range(100):
        m = (a + b) / 2; fm = f(m)
        if fa * fm <= 0: b = m
        else: a, fa = m, fm
    if abs(f(a)) > 1e-6: raise خطأ('لا يوجد جذر هنا: الدالة غير متصلة')
    return tidy(float(format(a, '.10g')))

# ---------- المصفوفات والجبر الخطي (حساب دقيق بالكسور) ----------
def matrix(m):
    if not (isinstance(m, list) and m and all(isinstance(r, list) and r for r in m)):
        raise خطأ('المصفوفة قائمة صفوف، مثل [[١، ٢]، [٣، ٤]]')
    if len({len(r) for r in m}) != 1: raise خطأ('صفوف المصفوفة غير متساوية الطول')
    if len(m) > MAX_N or len(m[0]) > MAX_N: raise خطأ('أقصى حجم للمصفوفة ١٠٠×١٠٠')
    return [[Fraction(str(v)) for v in r] for r in m]

def num(q):
    return q.numerator if q.denominator == 1 else tidy(float(q))

def out(m): return [[num(v) for v in r] for r in m]

def square(m):
    m = matrix(m)
    if len(m) != len(m[0]): raise خطأ('المصفوفة يجب أن تكون مربعة')
    return m

def combine(a, b, sign):
    a, b = matrix(a), matrix(b)
    if (len(a), len(a[0])) != (len(b), len(b[0])): raise خطأ('المصفوفتان مختلفتان في الحجم')
    return out([[x + sign*y for x, y in zip(r, s)] for r, s in zip(a, b)])

def multiply(a, b):
    a, b = matrix(a), matrix(b)
    if len(a[0]) != len(b): raise خطأ('أعمدة الأولى يجب أن تساوي صفوف الثانية')
    return out([[sum(x*y for x, y in zip(r, c)) for c in zip(*b)] for r in a])

def reduce(m, cols):
    """اختزال صفي؛ يعيد (المصفوفة، الرتبة، المحدد)"""
    r, det = 0, Fraction(1)
    for c in range(cols):
        p = next((i for i in range(r, len(m)) if m[i][c]), None)
        if p is None: det = Fraction(0); continue
        if p != r: m[r], m[p] = m[p], m[r]; det = -det
        det *= m[r][c]
        m[r] = [v / m[r][c] for v in m[r]]
        for i in range(len(m)):
            if i != r and m[i][c]:
                k = m[i][c]; m[i] = [x - k*y for x, y in zip(m[i], m[r])]
        r += 1
        if r == len(m): break
    return m, r, det

def determinant(m):
    m = square(m); _, rank, det = reduce(m, len(m))
    return num(det) if rank == len(m) else 0

def inverse(m):
    m = square(m); n = len(m)
    m, rank, _ = reduce([r + [Fraction(int(i == j)) for j in range(n)] for i, r in enumerate(m)], n)
    if rank < n: raise خطأ('المصفوفة ليس لها معكوس (محددها صفر)')
    return out([r[n:] for r in m])

def linear_system(a, b):
    a = square(a); n = len(a)
    if len(b) != n: raise خطأ('عدد النواتج لا يساوي عدد المعادلات')
    m, rank, _ = reduce([r + [Fraction(str(v))] for r, v in zip(a, b)], n)
    if rank < n: raise خطأ('ليس للنظام حل وحيد')
    return [num(r[n]) for r in m]

def dot(a, b):
    if len(a) != len(b): raise خطأ('المتجهان مختلفان في الطول')
    return tidy(sum(x*y for x, y in zip(a, b)))

# ---------- المعادلات المالية (المعدل نسبة مئوية: ٥ تعني ٥٪) ----------
def positive(*values):
    if any(v <= 0 for v in values): raise خطأ('يجب أن تكون القيم أكبر من صفر')

def money(x): return tidy(round(float(x), 2))

def monthly_payment(loan, rate, months):
    positive(loan, months)
    r = rate / 1200
    return money(loan / months if r == 0 else loan * r / (1 - (1 + r) ** -months))

def compound(principal, rate, years, times=1):
    positive(times)
    return money(principal * (1 + rate / 100 / times) ** (times * years))

def npv(rate, flows):   # أول تدفق الآن
    return money(sum(c / (1 + rate / 100) ** i for i, c in enumerate(flows)))

def irr(flows):
    f = lambda r: sum(c / (1 + r) ** i for i, c in enumerate(flows))
    return tidy(round(solve(f, -0.99, 10) * 100, 4))

# ---------- الإحصاء والاحتمالات ----------
def values(data):
    if not isinstance(data, list) or not data: raise خطأ('أحتاج قائمة أعداد غير فارغة')
    return data

def median(d): return tidy(statistics.median(values(d)))
def mode(d): return statistics.multimode(values(d))

def variance(d, sample=False):
    if sample and len(values(d)) < 2: raise خطأ('تباين العينة يحتاج قيمتين على الأقل')
    return tidy((statistics.variance if sample else statistics.pvariance)(values(d)))

def std(d, sample=False): return tidy(math.sqrt(variance(d, sample)))

def quartiles(d):   # طريقة المناهج: وسيط كل نصف
    s = sorted(values(d))
    if len(s) < 2: raise خطأ('الربيعيات تحتاج قيمتين على الأقل')
    half = len(s) // 2
    return [median(s[:half]), median(s), median(s[-half:])]

def regression(x, y):   # ص = أ س + ب
    if len(x) != len(y) or len(set(x)) < 2: raise خطأ('أحتاج قائمتين متساويتين بقيم س مختلفة')
    mx, my = sum(x) / len(x), sum(y) / len(y)
    a = sum((i-mx)*(j-my) for i, j in zip(x, y)) / sum((i-mx)**2 for i in x)
    return [tidy(a), tidy(my - a*mx)]

def correlation(x, y):
    a = regression(x, y)[0]
    if len(set(y)) < 2: raise خطأ('لا يوجد ارتباط لقيم ص ثابتة')
    return tidy(float(format(a * statistics.pstdev(x) / statistics.pstdev(y), '.10g')))

def choose(f):
    def g(n, r):
        if not (isinstance(n, int) and isinstance(r, int) and 0 <= r <= n <= 1000):
            raise خطأ('يشترط ٠ ≤ ر ≤ ن ≤ ١٠٠٠')
        return f(n, r)
    return g

# ---------- الأعداد المركبة ----------
def complex_sqrt(z): return clean(cmath.sqrt(z))
def argument(z): return tidy(math.degrees(cmath.phase(z)))
def polar(r, angle): return clean(cmath.rect(r, math.radians(angle)))

def quadratic(a, b, c):
    if a == 0: raise خطأ('معامل س² لا يساوي صفراً')
    d = cmath.sqrt(b*b - 4*a*c)
    return [clean((-b + d) / (2*a)), clean((-b - d) / (2*a))]

# ---------- المعادلات التفاضلية (رونج-كوتا، حل عددي) ----------
def ode_path(f, x0, y0, x1, n=100):
    if not isinstance(n, int) or not 1 <= n <= 10_000: raise خطأ('عدد الخطوات بين ١ و١٠٠٠٠')
    h, x, y, path = (x1 - x0) / n, x0, y0, [[x0, y0]]
    for i in range(1, n + 1):
        k1 = f(x, y); k2 = f(x + h/2, y + h*k1/2)
        k3 = f(x + h/2, y + h*k2/2); k4 = f(x + h, y + h*k3)
        y += h * (k1 + 2*k2 + 2*k3 + k4) / 6
        x = x0 + i*h
        path.append([tidy(x), tidy(float(format(y, '.10g')))])
    return path

def ode(f, x0, y0, x1, n=1000): return ode_path(f, x0, y0, x1, n)[-1][1]

def ode2(f, x0, y0, d0, x1, n=1000):   # ص'' = د(س، ص، ص')
    if not isinstance(n, int) or not 1 <= n <= 10_000: raise خطأ('عدد الخطوات بين ١ و١٠٠٠٠')
    h, y, v = (x1 - x0) / n, y0, d0
    for i in range(n):
        x = x0 + i*h
        a1, b1 = v, f(x, y, v)
        a2, b2 = v + h*b1/2, f(x + h/2, y + h*a1/2, v + h*b1/2)
        a3, b3 = v + h*b2/2, f(x + h/2, y + h*a2/2, v + h*b2/2)
        a4, b4 = v + h*b3, f(x + h, y + h*a3, v + h*b3)
        y += h * (a1 + 2*a2 + 2*a3 + a4) / 6
        v += h * (b1 + 2*b2 + 2*b3 + b4) / 6
    return tidy(float(format(y, '.10g')))

LIB = {
    'عشوائي': random.randint,
    'باي': math.pi, 'ثابت_أويلر': math.e,
    'قرّب': lambda x, n=0: tidy(round(x, n)),
    'مطلق': abs, 'أس': power, 'جذر': lambda x: tidy(math.sqrt(x)),
    'لو': lambda x, base=10: tidy(math.log10(x) if base == 10 else math.log(x, base)),
    'لط': lambda x: tidy(math.log(x)),
    'مضروب': lambda n: math.factorial(n) if n <= 1000 else power(10, 10**6),
    'مجموع': lambda l: tidy(sum(l)), 'متوسط': lambda l: tidy(sum(l) / len(l)),
    'أكبر': max, 'أصغر': min,
    'جا': trig(math.sin), 'جتا': trig(math.cos), 'ظا': tan_deg,
    'قوس_جا': arc(math.asin), 'قوس_جتا': arc(math.acos), 'قوس_ظا': arc(math.atan),
    'جا_راديان': math.sin, 'جتا_راديان': math.cos,
    'مشتقة': derivative, 'مشتقة_ثانية': second_derivative,
    'تكامل': integral, 'نهاية_الدالة': limit, 'حل': solve,
    'جمع_مصفوفات': lambda a, b: combine(a, b, 1), 'طرح_مصفوفات': lambda a, b: combine(a, b, -1),
    'ضرب_مصفوفات': multiply, 'منقول': lambda m: out([list(c) for c in zip(*matrix(m))]),
    'محدد': determinant, 'معكوس': inverse,
    'رتبة': lambda m: reduce(matrix(m), len(m[0]))[1],
    'حل_معادلات': linear_system, 'ضرب_قياسي': dot,
    'طول_متجه': lambda v: tidy(math.sqrt(sum(x*x for x in v))),
    'وسيط': median, 'منوال': mode, 'تباين': variance, 'انحراف_معياري': std,
    'تباين_العينة': lambda d: variance(d, True), 'انحراف_العينة': lambda d: std(d, True),
    'المدى': lambda d: tidy(max(values(d)) - min(d)), 'ربيعيات': quartiles,
    'خط_الانحدار': regression, 'معامل_الارتباط': correlation,
    'توافيق': choose(math.comb), 'تباديل': choose(math.perm),
    'ت': 1j, 'جذر_مركب': complex_sqrt, 'الحقيقي': lambda z: tidy(complex(z).real),
    'التخيلي': lambda z: tidy(complex(z).imag), 'مرافق': lambda z: clean(z.conjugate()),
    'مقياس': lambda z: tidy(abs(z)), 'سعة': argument, 'قطبي': polar,
    'حل_تربيعية': quadratic,
    'معادلة_تفاضلية': ode, 'مسار_الحل': ode_path, 'معادلة_تفاضلية_ثانية': ode2,
    'فائدة_بسيطة': lambda p, r, t: money(p * r / 100 * t),
    'فائدة_مركبة': compound, 'قسط_شهري': monthly_payment,
    'القيمة_المستقبلية': compound,
    'القيمة_الحالية': lambda f, r, t: money(f / (1 + r / 100) ** t),
    'صافي_القيمة_الحالية': npv, 'معدل_العائد_الداخلي': irr,
}

def reciprocal(name):
    def g(d):
        v = LIB[name](d)
        if v == 0: raise خطأ('النسبة غير معرّفة عند هذه الزاوية')
        return tidy(1 / v)
    return g

# الرموز كما تظهر في المناهج العربية
LIB.update({
    'ظتا': lambda d: LIB['ظا'](90 - d), 'قا': reciprocal('جتا'), 'قتا': reciprocal('جا'),
    'π': math.pi, 'ط': math.pi, 'ه': math.e,
    'لو_ه': LIB['لط'], 'نها': limit, 'مج': LIB['مجموع'], 'Σ': LIB['مجموع'], '∫': integral,
    'ق': LIB['توافيق'], 'ل': LIB['تباديل'], 'σ': std,
})
