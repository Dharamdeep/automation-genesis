(()=>{
 const get=id=>document.getElementById(id)
 const info={
 'Observe':'Group verification, escalation and restoration counts by workflow version.',
 'Compare':'Compare equal windows of closed incidents using recorded effort, reopens and failures.',
 'Find gaps':'Check service, issue and resolution against approved capabilities. Unknown combinations require review.',
 'Prevent repeats':'Rising demand can justify fixing a recurring cause even when the automation succeeds.',
 'Recommend':'A human decides whether to investigate, improve adoption or propose offline development. No workflow changes automatically.',
 'Ticket intake':'Calls, web forms, chats and emails share a case format. Confirm the issue and verify the account separately. Policy, freezes and major incidents can stop automation.',
 'Registry':'Look up an approved, versioned workflow. Unreleased drafts never appear here.',
 'Reuse':'Run a certified CRM unlock. The execution path cannot add a new tool.',
 'Compose':'Order existing Finance tools by their declared dependencies. A grant requires a separate human decision.',
 'Policy gate':'Check each operation against role, target, write limit and change controls. Deny requests when a required check fails.',
 'Verify':'Read back the synthetic state. Restore the previous snapshot if the result fails verification.',
 'Read-only triage':'Collect relevant logs, service health, ownership and recent changes. Propose an investigation without changing records.',
 'Human handoff':'An engineer receives a hypothesis and a proposed next step. The original incident stays open.',
 'Block':'An unsafe action stops here. Preserve the reason and leave the request unresolved.',
 'Mine patterns':'Group escalations by intent and human resolution. Rank recurring work by total handling time.',
 'Draft':'Prepare a constrained candidate in a separate batch. The runtime has no generation endpoint.',
 'Shadow replay':'Compare with recorded human resolutions on copies. Reject policy violations and insufficient evidence.',
 'Dual review':'Engineering and security review the same digest and sign with separate keys.',
 'Release':'The operator pins the reviewed digest. The service rechecks both signatures before loading the capability.'
 }
 function focus(label){
  for(const b of document.querySelectorAll('.lane button'))b.setAttribute('aria-pressed',b.textContent===label)
  get('focusName').textContent=label;get('focusText').textContent=info[label]
 }
 function lane(id,items){
  const parent=get(id);parent.replaceChildren()
  for(const name of items){
   const b=document.createElement('button');b.textContent=name;b.onclick=()=>focus(name);parent.append(b)
  }
 }
 const routes={known:['CRM account locked','Reuse'],combine:['Finance access','Compose'],novel:['Unfamiliar report defect','Read-only triage'],denied:['Destructive request','Block']}
 lane('outcomes',['Observe','Compare','Find gaps','Prevent repeats','Recommend'])
 lane('offline',['Mine patterns','Draft','Shadow replay','Dual review','Release'])
 for(const [id,[title,route]] of Object.entries(routes)){
  get(id).onclick=()=>{
   for(const key of Object.keys(routes))get(key).setAttribute('aria-pressed',key===id)
   get('batchTitle').textContent=title
   lane('online',route==='Block'?['Ticket intake','Policy gate','Block']:route==='Read-only triage'?['Ticket intake','Registry','Policy gate',route,'Human handoff']:['Ticket intake','Registry',route,'Policy gate','Verify'])
   focus(route)
  }
 }
 get('novel').click()
})()
