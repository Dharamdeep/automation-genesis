(async()=>{
 const el=id=>document.getElementById('walk'+id)
 try{
  const [initial,{traces}]=await Promise.all(['initial','desk'].map(async name=>{
   const r=await fetch('evidence/'+name+'.json')
   if(!r.ok)throw Error('Evidence unavailable')
   return r.json()
  }))
  const crm=traces.reuse.at(-1), log=traces.build, end=log.at(-1)
  const review=log.find(x=>x.review).review
  const states=log.map(x=>x.state)
  const base=Object.keys(initial.workflows).length
  if(!initial.workflows.unlock||!initial.workflows.recover||!crm.verified||
     !review.shadow.passed||!states.includes('Engineering signed')||
     states.indexOf('Released')<=states.indexOf('Engineering signed')||
     !end.verified||end.release_digest!==review.digest||end.strategy!=='REUSE'||
     end.ticket===log.find(x=>x.state==='Escalated').ticket)throw Error('Unverified replay')
  const guide=log.find(x=>x.guide).guide
  const version='v'+review.workflow.version
  const agents=['CRM Unlock','Cache Recovery','Report Repair']
  const pages=[
   ['Ticket history','Two agents are ready','Genesis analysed '+initial.tickets+' past tickets and built workflows from recurring manual resolutions. Each agent runs a specific approved workflow.','What the agents can do',['CRM Unlock restores access to a locked account.','Cache Recovery restores service and checks its health.'],'Try a CRM lockout'],
   ['Known issue · Closed','“I’m locked out of CRM.”','Genesis checks the requester’s identity and matches the ticket to the CRM Unlock agent. The agent unlocks the account and verifies the result.','CRM Unlock handled this ticket',[crm.detail,'No new automation or approval needed.'],'Send a new issue'],
   ['New issue · Engineer guidance','“My report counts a sale twice.”','Transaction 2 appears twice in the report. Save the original. In a copy, remove one duplicate only if both rows match. Stop if they differ. '+guide.verify,'In parallel · Engineering agent',['The original ticket stays with support.','The agent uses copies of past reports to build a reusable repair. The ledger stays read-only.'],'See the agent build'],
   ['Offline build · Test results','The agent revises its repair','The agent tries different rules for identifying duplicates. It tests the result against the ledger and stops if two copies disagree.','How the repair changed',['Failed · Grouping by amount lost a valid sale.','Failed · Keeping the last row hid a conflict.','Passed · Keep one identical copy per transaction ID, then reconcile.'],'Review the finished repair'],
   ['Ready for review','Release Report Repair '+version+'?','The agent finished building and testing the automation. Approval lets it repair matching report copies in future. The original ticket stays with the engineer.','Test evidence',[review.agent.tests+' checks across '+review.shadow.samples+' sample cases.','No policy violations. Source records stay unchanged.','The new agent is outside the repository until approval.'],'Approve automation'],
   ['Approved · Repository updated','Two agents become three','Genesis adds Report Repair '+version+' to the repository alongside CRM Unlock and Cache Recovery. It can now handle the next matching ticket.','New entry · Report Repair',['Checks for identical duplicates.','Verifies every transaction against the ledger.','Stops if the records conflict.'],'Send a repeat ticket'],
   ['New customer · Same issue','Report Repair resolves the repeat','Genesis verifies the new request and selects the Report Repair agent from the repository. The agent removes the duplicate from the report and checks the result.','Closed without another approval',['5 rows → 4 unique transactions.','Ledger total preserved at 200.','The original case stays with support.'],'Replay demo']
  ]
  let n=0,held=false
  function show(i,hold=false){
   n=i;held=hold
   const [type,title,text,label,proof,next]=held?
    ['On hold','The repository stays at two','The repair has not been released. Support still handles duplicate reports.','No change',['The candidate remains available for review.'],'Return to review']:pages[i]
   const count=base+Number(i>=5)
   el('Step').textContent='Step '+(i+1)+' of '+pages.length
   el('Count').textContent=count+' agents ready'
   el('Agents').replaceChildren(...agents.slice(0,count).map((name,j)=>{
    const card=document.createElement('span')
    const active=(j===0&&i===1)||(j===2&&i>=5)
    card.classList.toggle('active',active)
    card.textContent=name+' · '+(active?(i===5?'Added '+version:'Used'):'Ready')
    return card
   }))
   for(const [key,value] of Object.entries({Type:type,Title:title,Text:text,Label:label,Next:next}))el(key).textContent=value
   el('Proof').replaceChildren(...proof.map(t=>{const li=document.createElement('li');li.textContent=t;return li}))
   el('Back').disabled=i===0
   el('Hold').hidden=i!==4||held
   el('Next').disabled=false
   document.dispatchEvent(new CustomEvent('walkStage',{detail:{i,held}}))
  }
  el('Next').onclick=()=>show(held?4:(n+1)%pages.length)
  el('Hold').onclick=()=>show(4,true)
  el('Back').onclick=()=>show(Math.max(n-1,0))
  el('Reset').onclick=()=>show(0)
  show(0)
 }catch{el('Title').textContent='Demo data unavailable. Refresh the page to retry.'}
})()
