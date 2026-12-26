"""مكتبة الرياضيات في يسير: بايثون فقط، لتعمل في الحاسوب والمتصفح."""
import math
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

# ---------- دوال أساسية ومثلثات ----------
def power(a, b):
    if isinstance(a, int) and isinstance(b, int) and b > 0:
        if a.bit_length() * b > 10_000: raise خطأ('الأس أكبر من اللازم')
        return a ** b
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

LIB = {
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
    'فائدة_بسيطة': lambda p, r, t: money(p * r / 100 * t),
    'فائدة_مركبة': compound, 'قسط_شهري': monthly_payment,
    'القيمة_المستقبلية': compound,
    'القيمة_الحالية': lambda f, r, t: money(f / (1 + r / 100) ** t),
    'صافي_القيمة_الحالية': npv, 'معدل_العائد_الداخلي': irr,
}
