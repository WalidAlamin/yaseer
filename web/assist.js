// التعريب أثناء الكتابة، والإكمال التلقائي
import { KW, CONST, LIB } from './highlight.js';

const SKIP = /((?:#|\/\/)[^\n]*|\/\*[\s\S]*?(?:\*\/|$)|"[^"\n]*"?|«[^»\n]*»?)/;
const digits = s => s.replace(/[0-9]/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);

// كل تبديل حرف بحرف، فيبقى المؤشر في مكانه. النصوص والتعليقات لا تتغير
export function arabize(code) {
  return code.split(SKIP).map((part, i) => i % 2 ? part : digits(part
      .replace(/(?<=\p{Nd})\.(?=\p{Nd})/gu, '٫')
      .replace(/,/g, '،').replace(/%/g, '٪').replace(/;/g, '؛')
      .replace(/(?<= )\*(?= )/g, '×').replace(/(?<= )\/(?= )/g, '÷'))).join('');
}

const fold = s => s.replace(/[\u064b-\u065f\u0670\u0640]/g, '').replace(/[أإآ]/g, 'ا');
const WORD = /[\p{L}_][\p{L}\p{M}\p{Nd}_]*$/u;
const builtins = [...new Set([KW, CONST, LIB].join('|').split('|'))]
  .filter(w => !['اذا', 'والا', 'ارجع', 'او'].includes(w));

export function suggest(code, caret) {
  const prefix = code.slice(0, caret).match(WORD)?.[0];
  // لا اقتراحات داخل نص أو تعليق
  if (!prefix || code.slice(0, caret).split(SKIP).at(-2) && code.slice(0, caret).split(SKIP).at(-1) === '') return null;
  const clean = code.split(SKIP).filter((_, i) => i % 2 === 0).join(' ');
  const own = clean.match(/[\p{L}_][\p{L}\p{M}\p{Nd}_]*/gu) ?? [];
  own.splice(own.indexOf(prefix), own.includes(prefix) ? 1 : 0);
  const key = fold(prefix);
  const words = [...new Set([...own, ...builtins])]
    .filter(w => fold(w).startsWith(key) && w !== prefix).slice(0, 6);
  return words.length ? { prefix, words } : null;
}
