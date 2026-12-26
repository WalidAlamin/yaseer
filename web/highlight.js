// تلوين شيفرة يسير
const KW = 'إذا|اذا|وإلا|والا|نهاية|كرر|مرات|طالما|لكل|في|دالة|أرجع|ارجع|اطبع|و|أو|او|ليس';
const CONST = 'صح|خطأ';
const LIB = 'صافي_القيمة_الحالية|معدل_العائد_الداخلي|القيمة_المستقبلية|القيمة_الحالية|نهاية_الدالة|ضرب_مصفوفات|جمع_مصفوفات|أزل_التشكيل|طرح_مصفوفات|فائدة_بسيطة|مشتقة_ثانية|فائدة_مركبة|ثابت_أويلر|فك_التشفير|جتا_راديان|حل_معادلات|مفتاح_جديد|وحد_الحروف|جا_راديان|أنشئ_جدول|ضرب_قياسي|طول_متجه|بصمة_ملف|قسط_شهري|قوس_جتا|قوس_ظا|مفاتيح|قوس_جا|استعلم|استبدل|مشتقة|تكامل|يحتوي|قاموس|كلمات|مجموع|قاعدة|منقول|متوسط|مضروب|معكوس|اسأل|أصغر|اقرأ|رتبة|أدرج|مطلق|اختر|أكبر|احذف|محدد|بصمة|مدى|باي|حدث|شفر|جتا|قرب|أضف|طول|قسم|عدد|جذر|أس|حل|نص|لو|جا|ظا|لط';
const bare = s => s.replace(/[\u064b-\u065f\u0670\u0640]/g, '');
const exact = list => new RegExp(`^(?:${list})$`);
const TYPES = [['kw', exact(KW)], ['const', exact(CONST)], ['lib', exact(LIB)]];
const TOKEN = /(#[^\n]*)|("[^"\n]*"?|«[^»\n]*»?)|([\p{L}_][\p{L}\p{M}\p{N}_\u0640]*)|(\p{Nd}+(?:[.٫]\p{Nd}+)?)/gu;
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');

export function highlight(src) {
  let out = '', last = 0;
  for (const m of src.matchAll(TOKEN)) {
    const [t, com, str, word, num] = m;
    const cls = com ? 'com' : str ? 'str' : num ? 'num'
      : TYPES.find(([, re]) => re.test(bare(word)))?.[0];
    out += esc(src.slice(last, m.index)) + (cls ? `<span class="${cls}">${esc(t)}</span>` : esc(t));
    last = m.index + t.length;
  }
  return out + esc(src.slice(last));
}
