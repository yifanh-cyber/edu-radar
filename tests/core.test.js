const {test} = require('node:test');
const assert = require('node:assert/strict');
const C = require('../src/core');
const formal = {date:'2027-01-11', dateValid:'1', official:'1', status:'官方來源有日期', url:'https://example.edu.tw/notice', title:'資優鑑定｜初選報名截止'};
test('Taiwan date changes at UTC 16:00, independent of host timezone', () => {
  assert.equal(C.taipeiDate(new Date('2026-12-31T15:59:59Z')), '2026-12-31');
  assert.equal(C.taipeiDate(new Date('2026-12-31T16:00:00Z')), '2027-01-01');
});
test('visible Taiwan clock and daily quote rotate at Taiwan midnight',()=>{
  assert.equal(C.taipeiTime(new Date('2026-12-31T15:59:59Z')),'23:59:59');
  assert.equal(C.taipeiTime(new Date('2026-12-31T16:00:00Z')),'00:00:00');
  const entries=require('../src/daily.json').quotes;
  assert.equal(C.dailyIndex('2026-12-31',entries),0);
  assert.equal(C.dailyIndex('2027-01-01',entries),1);
  assert.equal(C.dailyIndex('2027-01-12',entries),12);
  assert.equal(C.dailyIndex('2027-12-31',entries),365);
  assert.equal(C.dailyIndex('2028-01-01',entries),-1);
  assert.equal(C.dailyIndex('2026-12-30',entries),-1);
  const seen=new Set();
  for (let day=0;day<366;day++) {
    const date=new Date(Date.UTC(2026,11,31+day)).toISOString().slice(0,10);
    const index=C.dailyIndex(date,entries);
    assert.equal(index,day);
    assert.ok(!seen.has(entries[index].text));
    seen.add(entries[index].text);
  }
});
test('every displayed date carries its weekday, across separators, ranges and leap years', () => {
  assert.equal(C.weekday('2027-01-01'),'五');
  assert.equal(C.weekday('2027-01-03'),'日');
  assert.equal(C.weekday('2028-02-29'),'二');
  for (const bad of ['2027-02-29','2027-13-01','','2027/01/01',null,undefined]) assert.equal(C.weekday(bad),'');
  assert.equal(C.withWeekday('2027-01-11'),'2027-01-11（一）');
  assert.equal(C.withWeekday('2027-01-22 ～ 2027-01-24'),'2027-01-22（五） ～ 2027-01-24（日）');
  assert.equal(C.withWeekday('2026/11/14 學藝活動（非錄取依據）；正式登記待查'),'2026/11/14（六） 學藝活動（非錄取依據）；正式登記待查');
  // An impossible date must never be dressed up with a weekday it cannot have.
  assert.equal(C.withWeekday('2027-02-29 測驗'),'2027-02-29 測驗');
  assert.equal(C.withWeekday('年度簡章尚未公告'),'年度簡章尚未公告');
  assert.equal(C.withWeekday(''),'');
});
test('reject impossible and non-exact dates, accept leap day', () => {
  for (const d of ['2027-02-29','2027-13-01','2027-01','2027/01/11','']) assert.equal(C.validDate(d),false);
  assert.equal(C.validDate('2028-02-29'),true);
});
test('countdowns never elevate unverified, undated or sourceless records', () => {
  assert.equal(C.isFormal({...formal,status:'官方已查證'}),true);
  assert.equal(C.countdown(formal, '2026-12-31'),'還有 11 天');
  assert.equal(C.countdown(formal, '2027-01-11'),'今日');
  assert.equal(C.countdown(formal, '2027-01-12'),'開始日已過');
  for (const patch of [{official:'0'}, {status:'日期待複核'}, {dateValid:'0'}, {url:''}, {url:'javascript:alert(1)'}, {date:'2027-02-30'},
                       {status:'已截止',date:'',dateValid:'0'}, {status:'尚未公告',date:'',dateValid:'0'}, {status:'簡章草案',date:'',dateValid:'0'}]) {
    assert.equal(C.isFormal({...formal,...patch}),false);
    assert.equal(C.countdown({...formal,...patch},'2026-12-31'),'');
  }
});
test('report registration deadlines without confusing results and exams', () => {
  assert.equal(C.isDeadline(formal),true);
  assert.equal(C.isExam(formal),false);
  assert.equal(C.isExam({...formal,title:'學測｜正式測驗'}),true);
  assert.equal(C.isExam({...formal,title:'學測｜成績公布'}),false);
  assert.equal(C.isDeadline({...formal,title:'科展｜資料繳交截止'}),false);
});
test('calendar handles year rollover, leap years and complete weeks', () => {
  const dec = C.monthCells(2026,11);
  assert.equal(dec.length % 7,0);
  assert.equal(dec.filter(d=>d.inMonth).length,31);
  assert.equal(dec.at(-1).date,'2027-01-02');
  assert.equal(C.monthCells(2028,1).filter(d=>d.inMonth).length,29);
  assert.equal(C.daysBetween('2027-01-01','2026-12-31'),1);
});
