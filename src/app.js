(() => {
  'use strict';
  const C = RadarCore;
  const $ = id => document.getElementById(id);
  const all = selector => [...document.querySelectorAll(selector)];
  const dailyData=JSON.parse($('daily-data').textContent);
  let dailyRenderedDate='';
  const filterState = {category:'全部', city:'全部', period:'全部'};
  let deadlineWindow = 30, libraryOrder = 'category';
  let today = C.taipeiDate();
  let month = Number(today.slice(5, 7)) - 1, year = Number(today.slice(0, 4));
  let selectedDate = today, timelineLimit = 15, examLimit = 6;
  let saved = new Set();
  try {
    const value = JSON.parse(localStorage.getItem('edu-radar-follow-v1') || '[]');
    if (Array.isArray(value)) saved = new Set(value.filter(id => typeof id === 'string'));
  } catch (_) { $('storage-message').textContent = '目前無法讀取本機追蹤；其餘功能仍可使用。'; }

  // Public cards are a one-to-one projection of the immutable baseline with audited official corrections.
  const events = all('#rows > article').map((node, index) => ({
    ...node.dataset,
    id: 'radar-' + String(index + 1).padStart(4, '0'), node,
    title: node.querySelector('h3')?.textContent || node.dataset.name,
    dateText: node.querySelector('.date')?.textContent || '',
    url: C.safeURL(node.querySelector('a')?.getAttribute('href')),
    details: [...node.querySelectorAll('p:not(.quality):not(.count)')].map(p => p.textContent).join(' '),
    search: node.textContent.toLocaleLowerCase('zh-TW')
  }));
  // Weekdays are added at runtime so the built HTML keeps the baseline display text untouched.
  events.forEach(e => {
    const line = e.node.querySelector('.date');
    if (line) line.textContent = C.withWeekday(e.dateText);
    e.node.querySelectorAll('p:not(.count)').forEach(p => { p.textContent = C.withWeekday(p.textContent); });
  });
  const byId = new Map(events.map(e => [e.id, e]));
  saved = new Set([...saved].filter(id => byId.has(id)));
  let filtered = events;
  const metadata = {
    today: ['今日情報', '今天，掌握下一步。', 'STAY INFORMED. STAY AHEAD.', '今天的關鍵時刻、報名截止與考試倒數，一次掌握。'],
    calendar: ['互動月曆', '把重要日期，排進生活。', 'YOUR MONTH, IN FOCUS.', '點選日期查看情報，讓每個機會都有清楚的位置。'],
    library: ['全部情報', '你的教育情報資料庫。', 'EXPLORE THE COMPLETE RADAR.', '710 筆情報完整追溯，可依分類或依日期排列，掌握官方消息。']
  };
  // Legacy bookmarks from the five-view layout still resolve to the merged views.
  const viewAliases = {timeline: 'library', reminders: 'today'};
  function node(tag, text, className) {
    const el = document.createElement(tag);
    if (text !== undefined) el.textContent = text;
    if (className) el.className = className;
    return el;
  }
  function empty(target, message) {
    target.replaceChildren(node('p', message, 'empty-state'));
  }
  function holidaysOn(date){return dailyData.holidays.filter(h=>h.date===date);}
  function renderDaily(){
    const quote=dailyData.quotes[C.dailyIndex(today,dailyData.quotes)];
    if(quote){
      $('quote-kind').textContent=quote.kind==='synopsis'?'觀點摘意 · 非逐字引言':quote.translation;
      $('quote-zh').textContent=quote.text;
      $('quote-author').textContent=quote.author;
      $('quote-role').textContent=quote.role;
      $('quote-reflection').hidden=!quote.reflection;
      $('quote-reflection').textContent=quote.reflection?'給今天的你｜'+quote.reflection:'';
      $('quote-original').textContent=quote.original||'EDU RADAR 依原演說／文章整理的中文觀點摘要，並非人物逐字說過的句子。';
      $('quote-original').lang=quote.original?'en':'zh-Hant';
      $('quote-credit').textContent=quote.sourceLabel+' · '+quote.translation;
    }else{
      $('quote-kind').textContent='內容更新中';
      $('quote-zh').textContent='這一天的信念尚未排定。';
      $('quote-author').textContent='EDU RADAR';
      $('quote-role').textContent='下一年度內容整理中';
      $('quote-reflection').hidden=true;
      $('quote-original').textContent='不循環使用過期內容，也不自動編造名人引言。';
      $('quote-credit').textContent='已排定期間：'+dailyData.quoteStart+' 至 '+dailyData.quoteEnd;
    }
    const current=holidaysOn(today);
    $('special-day-today').textContent=current.length?'今天・'+current.map(h=>h.name).join('／'):'近期重要節日';
    const upcoming=dailyData.holidays.filter(h=>h.date>=today).slice(0,3);
    const target=$('holiday-list');target.replaceChildren();
    upcoming.forEach(h=>{
      const row=node('div',undefined,'holiday-row');
      const distance=C.daysBetween(h.date,today);
      row.append(node('span',distance===0?'今天':distance===1?'明天':h.date.slice(5).replace('-',' / ')+'（'+C.weekday(h.date)+'）','holiday-when'),node('strong',h.name));
      if(h.type==='observance')row.append(node('small','節日提醒，非國定假日'));
      target.append(row);
    });
    if(!upcoming.length)target.append(node('p','目前尚無已建檔的近期節日。','muted'));
    dailyRenderedDate=today;
  }
  function isDated(e) { return e.dateValid === '1' && C.validDate(e.date); }
  function future(e) { return isDated(e) && e.date >= today; }
  function sorted(list) { return [...list].sort((a, b) => a.date.localeCompare(b.date) || a.id.localeCompare(b.id)); }
  function major(e) { return ['國中升高中', '高中升大學'].includes(e.category); }
  function exams(list) {
    return list.filter(e => future(e) && C.isFormal(e) && C.isExam(e)).sort((a, b) => Number(major(b)) - Number(major(a)) || a.date.localeCompare(b.date));
  }
  function deadlines(list, window) {
    return sorted(list.filter(e => C.isFormal(e) && C.isDeadline(e) && future(e) && C.daysBetween(e.date, today) <= window));
  }
  function renderCards(target, list, options = {}) {
    target.replaceChildren();
    if (!list.length) return empty(target, options.empty || '目前篩選範圍沒有符合的情報。');
    list.forEach(e => {
      const card = node('div', undefined, 'event-card');
      card.dataset.eventId = e.id;
      card.dataset.formal = C.isFormal(e) ? '1' : '0';
      const meta = node('div', undefined, 'event-meta');
      meta.append(node('span', e.category), node('span', '· ' + e.city));
      const verified = e.status === '官方已查證';
      const badge = node('span', verified ? '✓ 官方已查證' : C.isFormal(e) ? '官方來源 · 沿用' : e.status, 'badge' + (C.isFormal(e) ? '' : ' pending'));
      meta.append(badge);
      card.append(meta, node('h3', options.compact ? e.title.split('｜')[0] : e.title), node('p', C.withWeekday(e.dateText), 'event-date'));
      if (e.details && !options.compact) card.append(node('p', C.withWeekday(e.details)));
      if (e.verifiedAt) card.append(node('p', e.publisher + ' · 查核 ' + e.verifiedAt, 'verification-note'));
      if (C.isFormal(e) && options.countdown !== false) {
        card.append(node('strong', C.countdown(e, today), 'countdown'));
      } else if (isDated(e) && !C.isFormal(e)) {
        card.append(node('p', '日期待複核，不列入正式倒數'));
      }
      const actions = node('div', undefined, 'event-actions');
      if (e.url) {
        const link = node('a', e.verifiedAt ? '官方公告 ↗' : '官方來源 ↗');
        link.href = e.url; link.target = '_blank'; link.rel = 'noopener noreferrer';
        actions.append(link);
      } else actions.append(node('span', '官方來源待補', 'muted'));
      const follow = node('button', saved.has(e.id) ? '✓ 已追蹤' : '＋ 追蹤', 'follow');
      follow.type = 'button'; follow.dataset.follow = e.id;
      follow.setAttribute('aria-pressed', String(saved.has(e.id)));
      follow.setAttribute('aria-label', (saved.has(e.id) ? '取消追蹤 ' : '追蹤 ') + e.title + ' ' + e.dateText);
      actions.append(follow); card.append(actions); target.append(card);
    });
  }
  function renderToday() {
    const dayEvents = filtered.filter(e => isDated(e) && e.date === today);
    const soon = deadlines(filtered, 7);
    $('today-label').textContent = today.replaceAll('-', '.') + '（' + C.weekday(today) + '） 今日情報中心';
    const stats = [
      ['今日事件', dayEvents.length, '含待複核紀錄，詳見狀態', '◈'],
      ['7 天內報名截止', soon.length, '有官方來源 · 含今日', '◷'],
      ['今日及未來事件', filtered.filter(future).length, '含待複核日期 · 不含無日期', '↗'],
      ['無確切日期', filtered.filter(e => !isDated(e)).length, '保留追蹤，不列入正式倒數', '◎']
    ];
    $('stats').replaceChildren(...stats.map(([label, value, detail, icon]) => {
      const stat = node('div', undefined, 'stat');
      const number = node('strong', String(value)); number.append(node('span', '筆'));
      stat.append(node('small', label), number, node('p', detail), node('span', icon, 'stat-icon'));
      return stat;
    }));
    renderCards($('today-events'), dayEvents, {empty: '今天沒有符合篩選的事件。可到月曆查看其他日期。'});
    renderDeadlines();
    renderExams();
    renderCards($('pending-exams'), sorted(filtered.filter(e => major(e) && future(e) && C.isExam(e) && !C.isFormal(e))), {countdown: false, empty: '沒有符合篩選的待複核升學考試。'});
    renderSaved();
  }
  function renderExams() {
    const list = exams(filtered).filter(e => !major(e));
    renderCards($('exam-events'), list.slice(0, examLimit), {empty: '目前沒有符合篩選的其他檢定或競賽考試。'});
    $('more-exams').hidden = list.length <= examLimit;
  }
  function renderDeadlines() {
    renderCards($('deadline-events'), deadlines(filtered, deadlineWindow), {empty: '這個範圍沒有符合條件的報名截止。請調整天數或篩選。'});
  }
  function renderSaved() {
    renderCards($('saved-events'), sorted(filtered.filter(e => saved.has(e.id))), {empty: saved.size ? '目前篩選中沒有已追蹤情報。可清除篩選查看全部追蹤。' : '還沒有追蹤情報。點選情報卡片上的「＋ 追蹤」即可加入。'});
  }
  function renderCalendar(focusDate) {
    $('month-title').textContent = year + ' 年 ' + (month + 1) + ' 月';
    const map = new Map();
    filtered.filter(isDated).forEach(e => { if (!map.has(e.date)) map.set(e.date, []); map.get(e.date).push(e); });
    $('calendar-grid').replaceChildren(...C.monthCells(year, month).map(cell => {
      const list = map.get(cell.date) || [];
      const button = node('button', undefined, 'day' + (cell.inMonth ? '' : ' outside') + (cell.date === today ? ' today' : ''));
      button.type = 'button'; button.dataset.date = cell.date;
      button.setAttribute('aria-pressed', String(cell.date === selectedDate));
      button.setAttribute('aria-label', C.withWeekday(cell.date) + '，' + list.length + ' 筆事件' + (cell.date === today ? '，今日' : ''));
      button.append(node('span', String(Number(cell.date.slice(8))), 'day-number'));
      const holidays=holidaysOn(cell.date);
      if(holidays.length){
        button.classList.add('has-holiday');
        holidays.forEach(h=>button.append(node('span','✦ '+h.name,'calendar-holiday')));
      }
      if (list.length) {
        button.append(node('span', list.length + ' 筆', 'day-count'));
        const dots = node('span', undefined, 'day-dots'); dots.setAttribute('aria-hidden', 'true');
        if (list.some(C.isFormal)) dots.append(node('i', undefined, 'dot'));
        if (list.some(e => !C.isFormal(e))) dots.append(node('i', undefined, 'dot pending'));
        button.append(dots);
        const labels=node('span',undefined,'calendar-items');
        list.forEach(e=>{
          const label=node('span',e.title,'calendar-item'+(C.isFormal(e)?'':' pending'));
          label.title=e.title;labels.append(label);
        });
        button.append(labels);
        button.setAttribute('aria-label',C.withWeekday(cell.date)+'，'+list.length+' 筆事件：'+list.map(e=>e.title).join('；'));
      }
      if(holidays.length)button.setAttribute('aria-label',button.getAttribute('aria-label')+'；節日：'+holidays.map(h=>h.name).join('、'));
      return button;
    }));
    $('selected-date').textContent = selectedDate.replaceAll('-', ' / ') + '（' + C.weekday(selectedDate) + '）';
    renderCards($('day-events'), map.get(selectedDate) || [], {empty: '這一天沒有符合篩選的情報。沒有資料不代表沒有活動。'});
    const dayHolidays=holidaysOn(selectedDate);
    if(dayHolidays.length)$('day-events').prepend(node('div','✦ '+dayHolidays.map(h=>h.name).join('／')+'。'+dailyData.holidayScope,'calendar-holiday-detail'));
    if (focusDate) $('calendar-grid').querySelector('[data-date="' + focusDate + '"]')?.focus();
  }
  function renderLibrary() {
    const byDate = libraryOrder !== 'category';
    $('rows').hidden = byDate;
    $('timeline-events').hidden = !byDate;
    $('empty').hidden = byDate || filtered.length > 0;
    if (byDate) renderTimeline(); else $('more-timeline').hidden = true;
  }
  function renderTimeline() {
    const dated = sorted(filtered.filter(isDated));
    if (libraryOrder === 'desc') dated.reverse();
    const groups = new Map();
    dated.forEach(e => { if (!groups.has(e.date)) groups.set(e.date, []); groups.get(e.date).push(e); });
    const items = [...groups].slice(0, timelineLimit);
    const target = $('timeline-events'); target.replaceChildren();
    items.forEach(([date, list]) => {
      const group = node('section', undefined, 'timeline-group');
      const heading = node('h3', C.withWeekday(date) + (date === today ? ' · 今日' : ''));
      const cards = node('div'); renderCards(cards, list); group.append(heading, cards); target.append(group);
    });
    const more = groups.size > timelineLimit;
    $('more-timeline').hidden = !more;
    if (!more) {
      const undated = filtered.filter(e => !isDated(e));
      if (undated.length) {
        const group = node('section', undefined, 'timeline-group');
        const cards = node('div'); renderCards(cards, undated);
        group.append(node('h3', '無確切日期 · ' + undated.length + ' 筆待追蹤'), cards); target.append(group);
      }
    }
    if (!target.children.length) empty(target, '目前沒有符合篩選的情報。');
  }
  function currentView() {
    const key = location.hash.slice(1);
    if (Object.hasOwn(viewAliases, key)) return viewAliases[key];
    return Object.hasOwn(metadata, key) ? key : 'today';
  }
  function renderActive() {
    const key = currentView();
    $('daily-content').hidden=key!=='today';
    $('exam-spotlight').hidden = key !== 'today';
    if (key === 'today') renderCards($('verified-exams'), sorted(filtered.filter(e=>['radar-0090','radar-0266','radar-0337','radar-0665'].includes(e.id) && C.isFormal(e))), {compact:true,empty:'目前篩選沒有符合的全國升學考試。清除篩選可查看學測、統測、會考與分科。'});
    Object.keys(metadata).forEach(id => { $('view-' + id).hidden = id !== key; });
    all('nav a[data-view]').forEach(a => {
      const active = a.dataset.view === key;
      a.classList.toggle('active', active);
      if (active) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    const [crumb, title, kicker, description] = metadata[key];
    $('breadcrumb').textContent = crumb; $('page-title').textContent = title;
    $('page-kicker').textContent = kicker; $('page-description').textContent = description;
    if (key === 'today') renderToday();
    if (key === 'calendar') renderCalendar();
    if (key === 'library') renderLibrary();
  }
  function update() {
    const query = $('q').value.trim().toLocaleLowerCase('zh-TW');
    filtered = events.filter(e => {
      const period = !isDated(e) ? '無確切日期' : e.date < today ? '已過開始日' : '今日及未來';
      return e.search.includes(query) && (filterState.category === '全部' || filterState.category === e.category) &&
        (filterState.city === '全部' || filterState.city === e.city) &&
        (filterState.period === '全部' || filterState.period === period);
    });
    const ids = new Set(filtered.map(e => e.id));
    events.forEach(e => {
      e.node.hidden = !ids.has(e.id);
      const out = e.node.querySelector('.count');
      if (out) out.textContent = C.isFormal(e) ? C.countdown(e, today) + (e.date < today ? '（不代表活動已結束）' : ' · 以簡章時刻為準') : isDated(e) ? '日期待複核，不列入正式倒數' : '';
    });
    $('resultcount').textContent = '顯示 ' + filtered.length + ' / ' + events.length + ' 筆';
    $('empty').hidden = filtered.length > 0;
    timelineLimit = 15; examLimit = 6; renderActive();
  }
  function syncTiles() {
    all('[data-filter-key]').forEach(b=>b.setAttribute('aria-pressed',String(filterState[b.dataset.filterKey]===b.dataset.value)));
    all('[data-window]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.window)===deadlineWindow)));
    all('[data-order]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.order===libraryOrder)));
  }
  $('q').addEventListener('input',update);
  $('filters').addEventListener('click',event=>{
    const b=event.target.closest('[data-filter-key]'); if(!b)return;
    filterState[b.dataset.filterKey]=b.dataset.value;syncTiles();update();
  });
  $('reset-filters').addEventListener('click', () => {
    $('q').value=''; Object.keys(filterState).forEach(k=>filterState[k]='全部');syncTiles();update();
  });
  function shiftMonth(delta) {
    const d = new Date(Date.UTC(year, month + delta, 1)); year = d.getUTCFullYear(); month = d.getUTCMonth();
    selectedDate = d.toISOString().slice(0, 10); renderCalendar();
  }
  $('prev-month').addEventListener('click', () => shiftMonth(-1));
  $('next-month').addEventListener('click', () => shiftMonth(1));
  $('current-month').addEventListener('click', () => { year = Number(today.slice(0,4)); month = Number(today.slice(5,7))-1; selectedDate = today; renderCalendar(); });
  $('calendar-grid').addEventListener('click', event => {
    const button = event.target.closest('button[data-date]'); if (!button) return;
    selectedDate = button.dataset.date;
    year = Number(selectedDate.slice(0,4)); month = Number(selectedDate.slice(5,7))-1;
    renderCalendar(selectedDate);
  });
  $('calendar-grid').addEventListener('keydown', event => {
    const button = event.target.closest('button[data-date]');
    const delta = {ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7}[event.key];
    if (!button || delta === undefined) return;
    event.preventDefault();
    const date = new Date(button.dataset.date + 'T00:00:00Z'); date.setUTCDate(date.getUTCDate() + delta);
    selectedDate = date.toISOString().slice(0,10); year = date.getUTCFullYear(); month = date.getUTCMonth(); renderCalendar(selectedDate);
  });
  $('deadline-window').addEventListener('click',event=>{const b=event.target.closest('[data-window]');if(b){deadlineWindow=Number(b.dataset.window);syncTiles();renderDeadlines();}});
  $('library-order').addEventListener('click',event=>{const b=event.target.closest('[data-order]');if(b){libraryOrder=b.dataset.order;timelineLimit=15;syncTiles();renderLibrary();}});
  $('more-timeline').addEventListener('click', () => { timelineLimit += 15; renderTimeline(); });
  $('more-exams').addEventListener('click', () => { examLimit += 12; renderExams(); });
  document.addEventListener('click', event => {
    const button = event.target.closest('[data-follow]'); if (!button) return;
    const id = button.dataset.follow;
    if (saved.has(id)) saved.delete(id); else saved.add(id);
    try { localStorage.setItem('edu-radar-follow-v1', JSON.stringify([...saved])); $('storage-message').textContent = ''; }
    catch (_) { $('storage-message').textContent = '目前瀏覽器無法持久儲存追蹤；本次開啟期間仍可使用。'; }
    // Update duplicated card controls without losing keyboard focus.
    all('[data-follow]').filter(b => b.dataset.follow === id).forEach(b => {
      b.textContent = saved.has(id) ? '✓ 已追蹤' : '＋ 追蹤'; b.setAttribute('aria-pressed', String(saved.has(id)));
      const e = byId.get(id); b.setAttribute('aria-label', (saved.has(id) ? '取消追蹤 ' : '追蹤 ') + e.title + ' ' + e.dateText);
    });
    if (currentView() === 'today') renderSaved();
  });
  window.addEventListener('hashchange', () => { renderActive(); window.scrollTo({top:0}); });
  function tick() {
    const now=new Date();
    const next = C.taipeiDate(now);
    $('clock-time').textContent=C.taipeiTime(now);
    $('clock-time').dateTime=now.toISOString();
    $('clock-date').textContent=next.replaceAll('-','.')+' '+new Intl.DateTimeFormat('zh-TW',{timeZone:'Asia/Taipei',weekday:'long'}).format(now);
    if (next !== today) { today = next; update(); }
    if(dailyRenderedDate!==today)renderDaily();
  }
  document.addEventListener('visibilitychange', () => { if (!document.hidden) tick(); });
  window.setInterval(tick, 1000);
  syncTiles(); tick(); update();
})();
