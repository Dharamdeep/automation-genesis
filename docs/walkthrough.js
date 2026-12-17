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
  const pages=[
   ['Start with history','Two fixes are ready','Genesis studied '+initial.tickets+' past tickets. It used successful manual fixes to build and test two workflows, which reviewers approved before use.','Approved library',['CRM unlock · '+initial.workflows.unlock.passed+' checks passed','Cache recovery · '+initial.workflows.recover.passed+' checks passed'],'Try a CRM lockout'],
   ['Known issue','“I’m locked out of CRM.”','Genesis verifies the requester and finds a matching workflow. It unlocks the account and checks that permissions stayed the same.','Closed automatically',[crm.detail,'No new approval needed'],'Send a new issue'],
   ['New issue','“My report counts a sale twice.”','The report has five rows for four transactions. No approved repair fits. Support gets a repair guide while an agent builds a fix offline.','Original ticket stays with support',['The agent tests copies of the report.','The source ledger stays unchanged.'],'See the test results'],
   ['New automation','Which fix is safe to reuse?','Two drafts failed. One could remove a valid sale. The other could hide conflicting records. The final draft removes only identical copies and stops on conflicts.','One release decision · two reviewers',[review.agent.tests+' checks across '+review.shadow.samples+' sample cases','Engineering checks the repair.','Security checks what it can change.'],'Simulate both approvals'],
   ['Approved release','The library grows from two to three','Engineering and Security signed the same workflow version. Genesis added the report repair to the library. The original case remains with support.','Report repair v1.0.0',['Available for matching reports','No change to source transactions'],'Send a repeat ticket'],
   ['Repeat issue','The next report is fixed automatically','A different customer reports the same issue. Genesis verifies the request, runs the approved repair and checks the result against the ledger before closing this ticket.','Closed without another approval',['5 report rows → 4 unique transactions','Ledger total unchanged','Original ticket still with support'],'Replay demo']
  ]
  let n=0
  function show(i){
   n=i
   const [type,title,text,label,proof,next]=pages[i]
   el('Step').textContent='Step '+(i+1)+' of '+pages.length
   el('Count').textContent=(base+Number(i>=4))+' approved workflows'
   for(const [key,value] of Object.entries({Type:type,Title:title,Text:text,Label:label,Next:next}))el(key).textContent=value
   el('Proof').replaceChildren(...proof.map(t=>{const li=document.createElement('li');li.textContent=t;return li}))
   el('Back').disabled=i===0
   el('Next').disabled=false
  }
  el('Next').onclick=()=>show((n+1)%pages.length)
  el('Back').onclick=()=>show(Math.max(n-1,0))
  el('Reset').onclick=()=>show(0)
  show(0)
 }catch{el('Title').textContent='Demo data unavailable. Refresh the page to retry.'}
})()
