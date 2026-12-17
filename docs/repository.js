(()=>{
 const by=id=>document.getElementById(id)
 const catalog=[
 ['Identity','CRM Unlock','From history · v2.0.0','Verify the account owner, unlock CRM and check sign-in status.','Automatic after verification','reuse'],
 ['Application','Cache Recovery','From history · v2.0.0','Restore the cache service and check its health.','Approval per ticket','cache'],
 ['Access','Finance access','Composed · policy v2.0.0','Check the employee profile, policy and current permissions before granting access.','Approval per ticket','compose'],
 ['Engineering','Build a repair','Offline agent','Try alternative repairs on copied reports. Reject drafts that lose sales or hide conflicting records.','Release approval','build'],
 ['Data','Report Repair','Agent workflow','Remove identical copies and reconcile every row against the ledger. Stop on conflicting records.','Missing','build'],
 ['Prevention','Recurring lockouts','Historical analysis','Compare recurring issues and effort across time periods. A service owner investigates the cause.','Advisory only','history'],
 ['Integration','Failed delivery','Browser sandbox · v1','Retry a failed message only if its ID is absent from the receipt log.','Simulation only','retry'],
 ['Infrastructure','Disk capacity','Browser sandbox · v1','Check available space against a 10% threshold and escalate low capacity without deleting files.','Simulation only','disk']
 ]
 const history=by('repoHistory')
 let selected=0,ready=false,gate='Missing',running=false
 const record=(name,status)=>{
  const item=document.createElement('li')
  item.textContent=new Date().toLocaleTimeString()+'  ·  '+name+' — '+status
  history.prepend(item)
  if(history.children.length>12)history.lastChild.remove()
 }
 function render(){
  by('repoCount').textContent=ready?'3':'2'
  by('repoStatus').textContent=gate
  catalog[4][4]=gate
  catalog[4][2]=ready?'Agent workflow · v1.0.0':'Agent workflow'
  const [area,title,version,detail,status,key]=catalog[selected]
  by('repoArea').textContent=area+' · '+version
  by('repoTitle').textContent=title
  by('repoInfo').textContent=detail
  by('repoBadge').textContent=status
  by('repoAction').textContent=({cache:'Open cache simulation',history:'Explore ticket history',retry:'Retry sample message',disk:'Check sample disk',build:running?'Continue at support desk':'Watch the agent build'})[key]||'Try in support desk'
  if(guided&&selected===4&&gate!=='Missing')by('repoAction').textContent='Return to guided demo'
  by('repoAction').textContent+=' →'
  by('repoResult').textContent=''
  by('repoDisk').hidden=key!=='disk'
  ;[...by('repoList').children].forEach((b,i)=>b.setAttribute('aria-pressed',i===selected))
 }
 catalog.forEach(([area,title],i)=>{
  const b=document.createElement('button')
  b.textContent=area
  b.title=title
  b.onclick=()=>{selected=i;render()}
  by('repoList').append(b)
 })
 const receipts=new Set()
 by('repoAction').onclick=()=>{
  if(guided&&selected===4&&gate!=='Missing'){location.hash='walkthrough';return}
  const key=catalog[selected][5]
  let result
  if(key==='retry'){
   const id='MSG-101',seen=receipts.has(id)
   if(!seen)receipts.add(id)
   result=seen?'Receipt found for MSG-101. Duplicate delivery prevented.':'MSG-101 delivered once. Receipt recorded. Try again to test duplicate protection.'
  }else if(key==='disk'){
   const free=Number(by('repoFree').value)
   result=free+'% free · '+(free<10?'Escalated for capacity review. No files changed.':'Healthy. No action required.')
  }else if(key==='cache'){
   by('scenario').value='7';by('scenario').dispatchEvent(new Event('change'));location.hash='demo'
  }else if(key==='history')location.hash='intelligence'
  else{
   if(!(key==='build'&&running))document.dispatchEvent(new CustomEvent('repoStart',{detail:key}))
   location.hash='contact'
  }
  if(result){by('repoResult').textContent=result;record(catalog[selected][1],result)}
 }
 let guided=false
 document.addEventListener('walkStage',({detail:{i,held}})=>{
  guided=true
  ready=i>=5
  gate=ready?(i===6?'Reused · v1.0.0':'Approved · v1.0.0'):held?'On hold':i===4?'Awaiting release approval':i>=2?'Building offline':'Missing'
  selected=i>=2?4:0
  render()
 })
 document.addEventListener('deskChange',({detail:{row,scenario,state}})=>{
  if(guided&&row){ready=running=false;gate="Missing"}
  guided=false
  if(!row){
   if(ready)record('Desk reset','Session repair removed')
   ready=running=false;gate='Missing'
  }else{
   if(row.guide||row.review||['Engineering signed','Released','Release rejected','Agent stopped'].includes(row.state)){
    running=true
    ready=ready||row.state==='Released'
    gate=ready?'Approved · v1.0.0':row.state==='Agent stopped'?'Stopped':state
    selected=4
   }
   if(row.verified&&row.release_digest)gate='Reused · v1.0.0'
   if(row.ticket||row.review||running)record(row.ticket?'INC-'+row.ticket.slice(0,8):scenario,row.state+(row.verified?' · verified':''))
  }
  render()
 })
 render()
})()

;(async()=>{
 const get=id=>document.getElementById('seed'+id)
 const buttons=[...document.querySelectorAll('.seedSteps button')]
 try{
  const evidence=await fetch(window.genesisLive?'desk/initial':'evidence/initial.json').then(r=>{
   if(!r.ok)throw Error('Unavailable')
   return r.json()
  })
  const {unlock,recover}=evidence.workflows
  const pages=[
   [(window.genesisLive?'Live build':'Recorded build')+' · 0 workflows',evidence.tickets+' tickets reviewed',
    'CRM lockouts · '+unlock.passed+' manual unlocks',
    'Cache incidents · '+recover.passed+' manual restarts',
    'The agent looks for at least two matching manual resolutions. It excludes failed and reopened cases, and only considers issues it can map to permitted tools.'],
   ['2 candidates · 0 approved','Can the agent reproduce each fix?',
    'CRM Unlock · '+unlock.passed+' of '+unlock.passed+' checks passed',
    'Cache Recovery · '+recover.passed+' of '+recover.passed+' checks passed',
    'The agent selects a permitted action and tests it on synthetic data for each qualifying case. It checks that the intended change worked and unrelated records stayed intact.'],
   ['2 agents ready · v'+evidence.version,'Ready for incoming tickets',
    'CRM Unlock · Automatic after verification',
    'Cache Recovery · Approval on every ticket',
    'The demo simulates reviewer approval. The engine loads only the exact build listed in its policy. New automations require approval after testing.']
  ]
  function show(i){
   buttons.forEach((b,j)=>b.setAttribute('aria-pressed',i===j))
   ;['Count','Title','CRM','Cache','Summary'].forEach((id,j)=>get(id).textContent=pages[i][j])
   get('Next').textContent=['See the tests →','View approval →','Open repository →'][i]
   get('Next').onclick=()=>{if(i===2)location.hash='repository';else show(i+1)}
  }
  buttons.forEach((b,i)=>b.onclick=()=>show(i))
  show(0)
  get('Next').disabled=false
 }catch{get('Title').textContent='Build evidence unavailable. Refresh to retry.'}
})()
