(function (root) {
  'use strict';
  const DAY = 86400000;
  function validDate(value) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value || '')) return false;
    const time = Date.parse(value + 'T00:00:00Z');
    return Number.isFinite(time) && new Date(time).toISOString().slice(0, 10) === value;
  }
  function taipeiDate(now = new Date()) {
    return new Intl.DateTimeFormat('sv-SE', {timeZone: 'Asia/Taipei', year: 'numeric', month: '2-digit', day: '2-digit'}).format(now);
  }
  function daysBetween(date, today) {
    return validDate(date) && validDate(today) ? Math.round((Date.parse(date) - Date.parse(today)) / DAY) : null;
  }
  function taipeiTime(now = new Date()) {
    return new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Taipei',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'}).format(now);
  }
  function dailyIndex(today, entries) {
    // Explicit publication dates: never wrap a short bank or silently reuse last year's entry.
    return validDate(today) && Array.isArray(entries) ? entries.findIndex(q => q.date === today) : -1;
  }
  const WEEKDAYS = ['日', '一', '二', '三', '四', '五', '六'];
  function weekday(date) {
    // Calendar weekday read from the date string itself, so it never drifts with the viewer's timezone.
    return validDate(date) ? WEEKDAYS[new Date(Date.parse(date + 'T00:00:00Z')).getUTCDay()] : '';
  }
  function withWeekday(text) {
    // Presentation only: annotate every date inside a display string, keeping the original wording intact.
    return String(text === null || text === undefined ? '' : text).replace(/\d{4}[-/]\d{2}[-/]\d{2}/g, match => {
      const day = weekday(match.replaceAll('/', '-'));
      return day ? match + '（' + day + '）' : match;
    });
  }
  function safeURL(value) {
    try { const u = new URL(value); return ['https:', 'http:'].includes(u.protocol) ? u.href : ''; } catch (_) { return ''; }
  }
  function isFormal(event) {
    return event.official === '1' && event.dateValid === '1' && ['官方來源有日期', '官方已查證'].includes(event.status) && validDate(event.date) && !!safeURL(event.url);
  }
  function isDeadline(event) {
    return /報名.*截止|截止.*報名/.test(event.title);
  }
  function isExam(event) {
    const action = event.title.split('｜').slice(1).join('｜');
    return /正式測驗|正式考試|測驗日期|初選$|複選$|決選$|初賽$|決賽$|初試$|複試$|筆試$|測驗$|考試$|甄選$|檢測$/.test(action) && !/報名|成績|公布|公告|結果|准考|繳|上傳/.test(action);
  }
  function countdown(event, today) {
    if (!isFormal(event)) return '';
    const days = daysBetween(event.date, today);
    return days === 0 ? '今日' : days > 0 ? '還有 ' + days + ' 天' : '開始日已過';
  }
  function monthCells(year, month) {
    const first = new Date(Date.UTC(year, month, 1));
    const total = new Date(Date.UTC(year, month + 1, 0)).getUTCDate();
    const count = Math.ceil((first.getUTCDay() + total) / 7) * 7;
    return Array.from({length: count}, (_, i) => {
      const d = new Date(Date.UTC(year, month, i - first.getUTCDay() + 1));
      return {date: d.toISOString().slice(0, 10), inMonth: d.getUTCMonth() === month};
    });
  }
  const api = {validDate, taipeiDate, taipeiTime, dailyIndex, daysBetween, weekday, withWeekday, safeURL, isFormal, isDeadline, isExam, countdown, monthCells};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.RadarCore = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
