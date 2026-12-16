(async()=>{
 const node=id=>document.getElementById(id)
 const labels={report:'Duplicate reports',recover:'Cache recovery',access:'Finance access',unlock:'CRM unlocks'}
 const reasons={report:'Compare the recorded repairs with the ledger. Send an ID-based fix to the offline factory for testing and independent review.',recover:'Inspect version 2.0.0 with the service owner. Check why the cache became unhealthy again before expanding rollout.',access:'Investigate the increase in access requests with Finance. Required approvals must stay in place.',unlock:'Unlocks succeeded, yet demand grew. Check for stale credentials or a sign-in change that keeps locking users out.'}
 try{
 const response=await fetch('evidence/history.json')
 if(!response.ok)throw Error()
 const {groups,totals}=await response.json()
 node('hTotals').textContent=totals.tickets+' tickets  ·  '+totals.minutes+' human minutes  ·  '+totals.clean_auto+' clean automatic resolutions'
 let metric='minutes',selected=groups[0]
 const draw=()=>{
  const sorted=[...groups].sort((a,b)=>b.current[metric]-a.current[metric])
  const peak=Math.max(1,sorted[0].current[metric])
  node('hList').replaceChildren()
  for(const row of sorted){
   const btn=document.createElement('button')
   btn.setAttribute('aria-pressed',row===selected)
   btn.textContent=labels[row.intent]
   const number=document.createElement('strong')
   number.textContent=row.current[metric]+(metric==='minutes'?' min':' tickets')
   const bar=document.createElement('i')
   bar.style.width=(row.current[metric]/peak*100)+'%'
   btn.append(number,bar)
   btn.onclick=()=>{selected=row;draw()}
   node('hList').append(btn)
  }
  const {current:c,previous:p,intent}=selected
  const added=intent==='report'&&released
  node('hType').textContent=labels[intent]+' · '+(added?'Certified in simulation':selected.coverage)
  node('hTitle').textContent=added?'Measure the next rollout':selected.action
  node('hDelta').textContent=p.tickets+' → '+c.tickets+' tickets  ·  '+c.reopened+' reopened  ·  '+c.failed+' failed'
  node('hWhy').textContent=added?'The simulated release changes coverage. Historical outcomes stay fixed until new evidence arrives.':reasons[intent]
  node('hTry').textContent=added?'Try a repeat ticket →':'Explore this incident →'
  node('hTry').onclick=()=>{choose(added?3:({report:2,access:1,recover:7,unlock:0})[intent])}
 }
 node('hMetric').onchange=e=>{metric=e.target.value;draw()}
 document.addEventListener('library-change',draw)
 draw()
 }catch{node('hTotals').textContent='Unable to load the sample. Open the site over HTTP or download the analysis below.'}
})()
