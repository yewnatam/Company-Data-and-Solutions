// Match reviewed operating evidence only to its own dated release.
// These are proposed experiments. No internal company KPI values are assumed.
const pilots = {
  63908: ['Bring U.S. guests back while protecting restaurant profit',
    'Send a return offer to a test group of loyalty members inactive for 30 days.',
    'Offer a value bundle during quieter hours at participating restaurants.',
    'Test bonus points for a second visit within seven days.',
    'Visits per guest|Seven-day return rate|Average check|Restaurant profit',
    'More repeat visits could improve sales if added orders cover rewards and food costs.'],
  320187: ['Protect full-price sales while rebuilding Greater China wholesale demand',
    'Let retailers with excess stock shift to smaller, more frequent replenishment orders.',
    'Move slow-selling sizes to stores where those sizes sell through at full price.',
    'Limit markdowns to older products in test stores before funding a broader campaign.',
    'Wholesale reorders|Full-price sell-through|Weeks of inventory|Gross margin',
    'Better stock placement could improve reorders without sacrificing margin.'],
  1045810: ['Secure Data Center demand before expanding fixed commitments',
    'Tie additional capacity reservations to confirmed deployment milestones.',
    'Offer phased deliveries to customers waiting for power or cooling capacity.',
    'Pilot shared infrastructure packages with smaller enterprise buyers.',
    'Data Center sales mix|Order conversion|Gross margin|Revenue outside Data Center',
    'Phased deliveries could reduce unused capacity if a large buyer delays installation.'],
  320193: ['Test service adoption beyond the iPhone upgrade cycle',
    'Offer a service trial to eligible owners of older devices.',
    'Give new subscribers a guided setup during device activation.',
    'Offer a smaller plan to trial users who do not convert at full price.',
    'Paid conversions|Service revenue per user|Renewal rate|Service gross margin',
    'More paid renewals could make sales less dependent on device launches.'],
  1018724: ['Expand cloud usage where committed demand covers capacity costs',
    'Reserve new capacity for workloads with signed commitments.',
    'Offer migration support in regions with unused capacity.',
    'Pilot off-peak pricing for flexible compute jobs.',
    'AWS operating margin|Capacity utilization|Revenue per compute hour',
    'Higher utilization could support cloud profit if discounts stay below the savings.'],
  1652044: ['Convert Cloud growth into profitable infrastructure use',
    'Stage accelerator purchases against contracted usage.',
    'Bundle deployment support with minimum usage commitments.',
    'Offer flexible scheduling on clusters with spare capacity.',
    'Cloud operating income|Utilization|Cost per workload',
    'Shorter idle periods could improve returns on infrastructure spending.'],
  789019: ['Convert Azure adoption into sustained usage',
    'Offer onboarding sessions for customers with unused capacity.',
    'Bundle consumption alerts with new enterprise deployments.',
    'Offer reserved plans to accounts with stable recurring usage.',
    'Azure consumption|Paid workload retention|Cloud gross margin',
    'More consistent use could improve renewals while limiting unexpected customer costs.'],
  1046179: ['Phase advanced capacity around customer commitments',
    'Reserve pilot production slots for qualified 2 nm designs.',
    'Retain sufficient 3 nm capacity for confirmed orders.',
    'Offer phased transitions to customers qualifying both processes.',
    'Yield per wafer|Capacity utilization|Wafer revenue mix|Gross margin',
    'A staged transition could avoid idle lines and delivery delays.'],
  1181412: ['Protect Connectivity earnings during expansion',
    'Add service capacity first in cells with sustained paid demand.',
    'Pilot hardware subsidies tied to a minimum service term.',
    'Stage new infrastructure spending against recurring service cash flow.',
    'Connectivity operating margin|Subscriber churn|Hardware payback|Free cash flow',
    'A faster return on hardware spending could preserve cash for other segments.'],
  1326801: ['Protect advertiser returns as ad prices rise',
    'Offer conversion optimization to advertisers facing higher acquisition costs.',
    'Pilot new ad placements with a cap on frequency.',
    'Expand compute budgets only for tests that increase incremental conversions.',
    'Cost per conversion|Advertiser retention|Operating margin|User engagement',
    'Better conversion rates could support ad prices without increasing ad load.']
};

const sectorTests = {
  'Consumer Discretionary':['Pair complementary items only where the combined sale would earn more than selling the main item alone.','full-price bundles','Sell-through'],
  'Consumer Staples':['Choose stores where shoppers buy less often at the current pack price and a smaller size could preserve profit per unit.','smaller pack sizes','Unit volume'],
  'Information Technology':['Focus on accounts that paid for access but have yet to complete a key task.','guided product onboarding','Customer retention'],
  'Financials':['Target frequent service requests that require multiple contacts to resolve.','simplified account servicing','Cost per account'],
  'Industrials':['Choose a site where overlapping production runs regularly trigger overtime.','staggered production runs','On-time deliveries'],
  'Health Care':['Start with orders that staff must enter twice or correct before processing.','automated order reconciliation','Processing time'],
  'Energy':['Prioritize equipment where the cost of unplanned outages exceeds the cost of scheduled downtime.','coordinated maintenance windows','Asset uptime'],
  'Materials':['Prioritize lines with frequent changeovers and enough confirmed orders to sell a larger batch.','longer production batches','Scrap rate'],
  'Real Estate':['Focus on expiring leases where a vacancy would cost more than a renewal incentive.','early lease renewals','Occupancy'],
  'Communication Services':['Offer a smaller plan first to low-usage customers who have asked to cancel over price.','a lower-cost service tier','Retention'],
  'Utilities':['Prioritize equipment with repeat outages and high emergency repair costs.','preventive maintenance scheduling','Service interruptions']
};
// An industry suggests what to test. The selected financials set the question.
const industryTests = [
  [/Restaurants/, 'Choose restaurants with open capacity between rushes so extra visits can cover the offer without another shift.', 'a return offer during slower shifts', 'Repeat visits', 'food and reward costs'],
  [/Freight|Ground Transportation|Logistics/, 'Choose routes where two lightly loaded departures could be combined without missing delivery windows.', 'consolidating lightly loaded departures', 'On-time delivery rate', 'fuel and overtime per shipment'],
  [/Airlines/, 'Focus on routes with consistently empty seats on closely spaced off-peak flights.', 'adjusting capacity on off-peak departures', 'Load factor', 'cost per available seat mile'],
  [/Semiconductor|Communications Equipment/, 'Give production slots to confirmed orders before reserving capacity for tentative forecasts.', 'reserving production against confirmed orders', 'Order conversion', 'unused capacity costs'],
  [/Software|IT Consulting|Data Processing/, 'Start with paying customers who have yet to activate the features included in their plan.', 'guided setup for low-usage accounts', 'Renewal rate', 'support hours per account'],
  [/Retail|Footwear|Apparel|Distributors/, 'Prioritize products that repeatedly sell out at full price and can cover the extra delivery cost.', 'replenishing fast-selling items more frequently', 'Order fill rate', 'freight and inventory costs'],
  [/Banks|Consumer Finance/, 'Focus on borrowers who have requested payment reminders and still have time to avoid a late fee.', 'outreach before the first missed payment', 'On-time payment rate', 'servicing costs and credit losses'],
  [/Insurance/, 'Target policies nearing expiration where customers have yet to complete renewal paperwork.', 'earlier renewal reminders', 'Policy retention', 'servicing costs per renewal'],
  [/Transaction & Payment/, 'Start with recoverable checkout failures, such as expired payment details.', 'clearer failed-payment recovery steps', 'Payment completion rate', 'fraud losses and processing fees'],
  [/Human Resource|Employment Services/, 'Prioritize payroll errors that regularly force employers to rerun an entire pay cycle.', 'guided payroll exception handling', 'First-pass accuracy', 'support hours per payroll run'],
  [/Biotechnology|Pharmaceuticals|Life Sciences/, 'Start with materials that have one qualified supplier and a history of late deliveries.', 'earlier supplier checks on critical materials', 'On-time order rate', 'expedited shipping costs'],
  [/Hotels|Casinos/, 'Choose properties with low weekday occupancy where an offer could fill rooms that would otherwise go empty.', 'weekday return offers', 'Repeat booking rate', 'promotion costs per booking']
];
function trialFor(c,r) {
  const match=industryTests.find(([pattern])=>pattern.test(c.i));
  if (match) {
    const trial=match.slice(1);
    if (r.growth.revenue<0 && /Retail|Footwear|Apparel/.test(c.i))
      trial[0]='Replenish items with repeated stockouts first. Leave slow sellers out of the trial to limit markdown risk.';
    if (r.growth.revenue<0 && /Software|IT Consulting/.test(c.i))
      trial[0]='Reach customers with low usage before their next renewal date, while there is time to help them adopt the product.';
    return trial;
  }
  const sector=sectorTests[c.s];
  if (!sector) return null;
  const trial=[...sector,'incremental operating costs'];
  if (c.s==='Materials' && r.facts.operating && r.facts.operating[1]<r.facts.operating[2])
    trial[0]='Limit larger runs to confirmed orders. Count the cost of holding extra inventory against any savings from fewer changeovers.';
  return trial;
}
// Use only figures available in the selected report. The proposed pilot is
// conditional because company totals alone cannot identify a store or product.
function quarterPriority(r,priority,money) {
  const facts=r.facts;
  const period=fiscal(r);
  const earlier=r.basis==='sequential'?'in the preceding quarter':'a year earlier';
  const delta=k=>facts[k][1]-facts[k][2];
  const share=(k,i)=>100*facts[k][i]/facts.revenue[i];
  const points=k=>share(k,1)-share(k,2);
  const change=(name,k)=>{
    const [,now,before]=facts[k];
    return `${name} was ${money(now)} in ${period}, compared with ${money(before)} ${earlier}.`;
  };
  const margin=(name,k)=>{
    const now=share(k,1).toFixed(2), before=share(k,2).toFixed(2);
    return `${name} was ${now}% in ${period}, compared with ${before}% ${earlier}.`;
  };
  let signal;
  if (facts.provision) {
    signal=change('The provision for credit losses','provision');
  } else if (facts.netInterest && facts.fees) {
    signal=Math.abs(delta('netInterest'))>=Math.abs(delta('fees'))
      ? change('Net interest income','netInterest') : change('Noninterest income','fees');
  } else if (facts.operating && facts.income[1]<0 && facts.operating[1]>0) {
    signal=`In ${period}, operating income was ${money(facts.operating[1])} despite a net loss of ${money(-facts.income[1])}.`;
  } else if (facts.operating && delta('revenue')*delta('operating')<0) {
    const shift=k=>(delta(k)>0?'rose':'fell')+' by '+money(Math.abs(delta(k)));
    signal=`In ${period}, revenue ${shift('revenue')} ${r.basis==='sequential'?'quarter over quarter':'year over year'} while operating income ${shift('operating')}.`;
  } else if (facts.gross && (!facts.operating || Math.abs(points('gross'))>Math.abs(points('operating')))) {
    signal=margin('Gross margin','gross');
  } else if (facts.marketing && points('marketing')>1) {
    signal=margin('Selling, general and administrative expenses as a share of revenue','marketing');
  } else if (facts.operating) {
    signal=margin('Operating margin','operating');
  } else if (facts.rd) {
    signal=margin('R&D spending as a share of revenue','rd');
  } else {
    signal=margin('Income as a share of revenue','income');
  }
  return signal+' '+priority;
}

function editionStrategy(c,r,findings,movement) {
  const growth=r.growth.revenue, weak=growth<0 || movement < -1 || r.facts.income[1]<0;
  const pilot=r.reading && pilots[r.issuer];
  const sector=trialFor(c,r);
  const label=weak?'High priority':movement>0?'Positive':'Medium priority';
  const result={headline:findings[0][0],summary:findings[0][1],cards:[],
    focusTitle:'What would justify expansion?',focusText:'Compare the pilot with a similar group over the same period. Expand only if the gain remains after all additional costs.'};
  if (!pilot && !sector) return {...result,focusTitle:'More operating evidence needed',focusText:'No supported strategy for this period. Review the source filing.'};
  let proposal=pilot;
  if (!pilot) {
    const [priority,experiment,kpi,cost]=sector;
    const loss=r.facts.income[1]<0;
    const target=loss?'narrow losses':growth<0?'stabilize revenue':movement<0?'recover profitability':'protect margins';
    const delta=r.facts.revenue[1]-r.facts.revenue[2];
    const money=v=>amount(v).replace('$',r.currency==='TWD'?'NT$':'$');
    const signal=delta===0?'Revenue was unchanged':'Revenue '+(delta<0?'fell':'rose')+' by '+money(Math.abs(delta));
    const measure=r.facts.operating?'operating income':r.facts.gross?'gross profit':'income';
    const amounts=r.facts.operating||r.facts.gross||r.facts.income;
    const change=amounts[1]-amounts[2];
    const basis=r.basis==='sequential'?'the previous quarter':'the year-earlier quarter';
    result.focusTitle='How should the pilot be evaluated?';
    result.focusText=`Compare ${kpi.toLowerCase()} and ${cost} with a similar group over the same period. Expand only if the improvement covers the extra cost.`;
    proposal=[`Can ${c.n} ${target}?`,
      quarterPriority(r,priority,money),
      `Test ${experiment} in one group and keep the other group unchanged.`,
      `Track ${kpi.toLowerCase()} alongside ${cost} before expanding.`,
      kpi+'|Revenue growth|Income / revenue|Incremental cost',
      `The pilot could help ${target} if the measured benefit exceeds its cost. The financial results alone cannot establish the cause.`];
    result.evidence=`${fiscal(r)} · ${signal} compared with ${basis}. ${measure[0].toUpperCase()+measure.slice(1)} ${change===0?'held steady':(change>0?'rose by ':'fell by ')+money(Math.abs(change))}. ${r.context||findings[1][1]}`;
  }
  return {...result,proposal,label,tone:weak?'high':movement>0?'positive':'medium',
    evidence:result.evidence||findings[0][1],source:r.release||r.document||r.url};
}

function strategyMarkup(a) {
  const [decision,...parts]=a.proposal;
  const list=values=>values.map(x=>'<li>'+escapeHtml(x)+'</li>').join('');
  return `<article class="deepCard planCard"><div class="deepCardTop"><div class="deepLabel">Business recommendation</div>
    <div class="deepPriority ${a.tone}">${escapeHtml(a.label)}</div></div><h4>${escapeHtml(decision)}</h4>
    <h5>Proposed strategy</h5><ol class="trialSteps">${list(parts.slice(0,3))}</ol></article>
    <article class="deepCard planCard"><div class="deepLabel">KPIs to monitor</div>
    <ul class="kpis">${list(parts[3].split('|'))}</ul><h5>Expected business impact</h5>
    <p>${escapeHtml(parts[4])}</p><h5>Supporting evidence</h5><p>${escapeHtml(a.evidence)}</p>
    <a href="${escapeHtml(a.source)}" target="_blank" rel="noopener noreferrer">View source ↗</a></article>`;
}
