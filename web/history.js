// Every tab takes its figures and sources from the same edition.
const dateDisplay = new Intl.DateTimeFormat('en-US', {year:'numeric', month:'short', day:'numeric', timeZone:'UTC'});
function displayDate(iso) { return dateDisplay.format(new Date(iso+'T00:00:00Z')); }
function fiscal(r) { return (r.period==='FY' ? '' : r.period+' ')+'FY'+r.fy; }
function editionLabel(r) {
  if (r.basis==='sequential') return fiscal(r)+' · Ended '+displayDate(r.end);
  const type = r.release || r.announcement ? '' : 'Filed ';
  return fiscal(r)+' · '+type+displayDate(r.announcement || r.date);
}

function renderCompany(company, index=0, preserve=false) {
  const editions = company.editions || [];
  const current = editions[index];
  const sequential = current?.basis==='sequential';
  setText('priorHeading',sequential?'Prior quarter':'Prior year');
  const active = preserve && tabs.find(tab => tab.classList.contains('active'))?.dataset.tab;
  explorer.company = company;
  updateCompanyTools();
  if (current) {
    renderCuratedCompany(company, editionProfile(company,current));
    const comparison = current.end+' vs. '+current.prior[1];
    setText('comparisonHeading',current.period==='FY'?'Annual comparison':'Quarter comparison');
    setText('comparisonPeriod',comparison);
    setText('financialPeriod',comparison);
    setText('periodEnd',(current.period==='FY'?'Year':'Quarter')+' ended '+displayDate(current.end));
    setText('sourceBasis',current.nineMonths?'Calculated from 10-K and 10-Q':current.release?'Company results':current.kind+' · SEC');
    setText('marketsSubtitle','Operating measures and industry context for the selected period.');
    setText('financialSubtitle',(current.nineMonths?'Calculated':'Reported')+' amounts in '+current.currency+'. '+
      (sequential?'Changes compare consecutive quarters in the recast statements.':'Changes compare the same quarter one year earlier.')+
      (current.facts.eps?' EPS is per share.':''));
    setText('insightsSubtitle',fiscal(current)+' · '+(sequential?'Compared with the preceding quarter':'Compared with the same quarter last year'));
    setText('deepSubtitle',fiscal(current)+' · Proposals based on the selected quarter. Outcomes depend on a pilot.');
  } else {
    renderArchive(company);
    if (company.profile) {
      setText('overviewSub',byId('overviewSub').textContent.replace(/^Latest reported quarter/i,'Archived quarter'));
    }
  }
  const picker=byId('earningsPicker');
  const labels=editions.map(editionLabel);
  if (company.archiveLabel) labels.push(company.archiveLabel);
  picker.innerHTML=labels.map((s,i)=>`<option value="${i}">${escapeHtml(s)}${i===0?' · Latest report':''}</option>`).join('');
  picker.value=String(index);
  picker.hidden=!editions.length;
  byId('periodMain').hidden=!!editions.length;
  if (editions.length) setText('periodLabel','Earnings report');
  if (active) activateTab(active);
}

const measureNames = {revenue:'Revenue', income:'Net income', operating:'Operating income', gross:'Gross profit',
  eps:'Diluted EPS', marketing:'Selling, general and administrative expense', rd:'Research and development',
  provision:'Provision for credit losses', fees:'Noninterest income', netInterest:'Net interest income', interest:'Interest expense'};

function editionProfile(company,r) {
  const sequential = r.basis==='sequential';
  const original = snapshot.curated[company.profile];
  const label = k => {
    const tag = r.facts[k][0];
    if (tag==='NetIncomeLossAvailableToCommonStockholdersBasic') return 'Income available to common shareholders';
    if (tag==='ProfitLoss') return 'Consolidated profit (loss)';
    if (tag.startsWith('RevenueFromContract')) return 'Contract revenue';
    if (tag==='RevenuesNetOfInterestExpense'||tag.startsWith('Net interest +')) return 'Net revenue';
    return measureNames[k];
  };
  const money = (v,full=false) => (full ? fullAmount(v) : amount(v)).replace('$',r.currency==='TWD'?'NT$':'$');
  const keys = Object.keys(measureNames).filter(k=>r.facts[k]);
  const value = k=>r.facts[k][1], prior=k=>r.facts[k][2];
  const growth = k=>r.growth[k]===null ? money(value(k)-prior(k))+' absolute' : signed(r.growth[k],'%');
  const ratio = 100*value('income')/value('revenue');
  const base = 100*prior('income')/prior('revenue');
  const movement=ratio-base;
  const charts=keys.filter(k=>k!=='eps').map(k=>({name:label(k),current:value(k)/1e9,prior:prior(k)/1e9,
     currentLabel:money(value(k)), priorLabel:money(prior(k))}));
  const metrics=['revenue','income',...['operating','gross','eps'].filter(k=>r.facts[k])].slice(0,3)
    .map(k=>({label:label(k),value:money(value(k)),delta:growth(k)+(sequential?' QoQ':' YoY'),tone:value(k)>=prior(k)?'pos':'neg'}));
  metrics.push({label:'Income / revenue',value:ratio.toFixed(1)+'%',delta:signed(movement,' pts'),tone:movement<0?'neg':'pos'});
  if(metrics.length===3)metrics.push({label:'Revenue change',value:money(value('revenue')-prior('revenue')),delta:sequential?'Quarter over quarter':'Year over year',tone:'neutral'});
  const sources=[{title:(original?.name || company.n)+' · '+fiscal(r),meta:r.kind+' · '+displayDate(r.date)+' · '+r.start+' to '+r.end,
    url:r.document || r.url,type:r.kind.includes('esults')?'Company results':'SEC filing'}];
  if (r.nineMonths) sources.push({title:'Q3 filing · First nine months',type:'SEC 10-Q',url:r.nineMonths,
    meta:'CDS calculated Q4 by subtracting nine-month amounts from annual totals in both years. Rounding and restatements can affect the difference.'});
  if (r.release && r.release!==r.url) sources.push({title:'Earnings release',meta:displayDate(r.announcement),url:r.release,type:'Company results'});
  if (r.event && !r.release) sources.push({title:'Results announcement · Item 2.02',meta:displayDate(r.announcement),url:r.event,type:'SEC 8-K'});
  if (r.earlier) sources.push({title:'Prior-year results',meta:r.prior.join(' to '),url:r.earlier,type:'Company results'});
  const findings = editionInsights({r,company,keys,label,money,value,prior,growth,ratio,base,movement});
  const [title,text] = findings[0];
  const deepAnalysis = {headline:title,summary:text,cards:[],
    focusTitle:'Source period',focusText:r.start+' to '+r.end};
  const method = r.nineMonths ? 'CDS calculated both fourth quarters from annual totals less the first nine months. ' :
    sequential ? 'The company recast these quarters after changing its fiscal calendar. ' : '';
  return {sequential,name:original?.name||company.n,ticker:original?.ticker||company.t.join(' / '),logo:original?.logo||company.n[0],
    period:fiscal(r)+' · '+r.end, overviewSub:fiscal(r)+' · Compared with the period ended '+displayDate(r.prior[1]),
    metrics, chart:charts.slice(0,3),financialChart:charts, sources, insights:findings, deepAnalysis,
    health:[{label:'Revenue growth',value:growth('revenue'),tone:'neutral'},
      {label:'Income growth',value:growth('income'),tone:'neutral'},
      {label:'Income / revenue change',value:signed(movement,' pts'),tone:movement<0?'neg':'pos'}],
    overviewExplainTitle:title,overviewExplainText:text,
    financial:keys.map(k=>[label(k),money(value(k),true),money(prior(k),true),growth(k)]),
    financialExplainTitle:'How to read this comparison',
    financialExplainText:method+`${r.start} to ${r.end} compared with ${r.prior.join(' to ')}. Where the comparison value was zero or negative, CDS shows the absolute change. Income / revenue uses the two measures named in this table.`,
    marketContext:fiscal(r),
    markets:Object.entries(r.markets||{'Industry':company.i,'Reporting currency':r.currency,
      ...Object.fromEntries(keys.filter(k=>!['revenue','income','eps'].includes(k)).map(k=>[label(k),money(value(k))+' · '+growth(k)])),
      'Income / revenue':ratio.toFixed(2)+'%'}).map(([label,value])=>({label,value})),
    marketExplainTitle:r.markets?'Operating drivers':title,marketExplainText:r.reading||text};
}

function editionInsights({r, money, value, prior}) {
  return [[fiscal(r), money(value('revenue'))+' in revenue compared with '+money(prior('revenue'))+'.']];
}
