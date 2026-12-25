// تلوين شيفرة يسير
const KW = 'إذا|اذا|وإلا|والا|نهاية|كرر|مرات|طالما|لكل|في|دالة|أرجع|ارجع|اطبع|و|أو|او|ليس';
const CONST = 'صح|خطأ';
const LIB = 'اسأل|عدد|نص|طول|أضف|مدى|أزل_التشكيل|وحد_الحروف|كلمات|استبدل|قسم|يحتوي|قاموس|مفاتيح|بصمة_ملف|بصمة|مفتاح_جديد|شفر|فك_التشفير|اقرأ';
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
