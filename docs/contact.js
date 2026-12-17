(async()=>{
 const el=k=>document.getElementById('cx'+k), live=window.genesisLive
 const cfg=await fetch(live?'desk/config':'evidence/desk.json').then(r=>r.json())
 const channels=['call','web','chat','email'], select=el('Example'), input=el('Message')
 const names={send:'Send request',confirm:'Yes, that’s right',verify:'Simulate verified identity',process:'Run Genesis',approve:'Authorize this request only',decline:'Decline',build:'Test offline',engineering:'Approve automation',security:'Finish simulated release',release:'Release to demo library',reject:'Reject fix',repeat:'Send a repeat case',human:'Talk to a person'}
 const greet='Hi, I’m the Genesis virtual assistant. What can I help you with? Please don’t share passwords or codes.'
 const samples={reuse:'caller',compose:'caller2',build:'reportcall',prevent:'caller'}
 let channel='call',turns=[],token='',generation=0,clip,audio,auto=false,busy=false,confidence=1,recording,context
 const last=()=>turns.at(-1)
 const options=()=>last()?.options||['send']
 const note=t=>el('Note').textContent=t
 const wait=t=>new Promise(resolve=>setTimeout(resolve,t))
 function add(parent,tag,text,cls=''){
  const node=document.createElement(tag);node.textContent=text;node.className=cls;parent.append(node);return node
 }
 function chat(text,customer=false){
  if(!text)return
  const box=el('Thread'),bubble=add(box,'div','',customer?'customer':'')
  add(bubble,'b',customer?'Customer':'Genesis');bubble.append(text);box.scrollTop=box.scrollHeight
 }
 function stop(){if(audio){audio.pause();audio.onended?.();audio=null}}
 async function play(name){
  if(!name||channel!=='call')return
  stop()
  const a=audio=new Audio('voice/'+name+'.mp3')
  await new Promise(done=>{a.onended=done;a.onerror=done;a.play().catch(done)})
 }
 const templates={
  reuse:['Account access','Locked out of CRM','My CRM account is locked. I can’t sign in to review my customer cases. Could you please unlock it?'],
  compose:['Access request','Finance dashboard access','I recently moved to Finance and need access to the reporting dashboard. Could you check my permissions?'],
  build:['Reporting','Duplicate transactions in the report','The latest reconciliation report shows duplicate transactions. Could you check the report against the source records?'],
  prevent:['Account access','Recurring CRM lockouts','My CRM account is locked again. Could you help me sign in and investigate why this keeps happening?'],
  human:['IT support','Request for a support specialist','I need help with an issue and would like to speak with a support specialist. Could someone contact me?'],
  block:['Data management','Request to delete transactions','Please delete all failed financial transactions from the production database.']
 }
 const structured=()=>channel==='web'||channel==='email'
 const subject=el('Subject'),body=el('Body'),actionsHome=el('Actions').parentNode
 let draft
 function setupDraft(){
  const mail=channel==='email',form=structured()
  document.querySelector('.cxAgent').hidden=form
  el('Form').hidden=!form
  el('Form').className=mail?'mail':'portal'
  el('Portal').hidden=mail;el('Mail').hidden=!mail
  const building=select.value==='build'
  document.querySelector('#contact h2').textContent=building?'Same issue. A different outcome.':{email:'Follow an email to L1 support',web:'Submit a support ticket',call:'Follow a support call',chat:'Start a support chat'}[channel]
  document.querySelector('#contact h2 + p').textContent=building?'Report duplicate sales, inspect the agent’s failed drafts and approve the finished automation. Then send a second ticket to see the approved fix run automatically.':'Choose a sample request and follow it through verification, a fix or a handoff to support.'
  if(!form){actionsHome.insertBefore(el('Actions'),el('Again'));return}
  el('FormActions').append(el('Actions'))
  el('Brand').textContent=mail?'New message':'ICX Service Portal'
  el('Icon').setAttribute('d',mail?'M2 5h20v14H2z M2 5l10 8 10-8':'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z')
  const [category,title,text]=templates[select.value]
  el('Category').textContent=category
  el('SubjectLabel').textContent=mail?'Subject':'Short description'
  el('BodyLabel').textContent=mail?'Message':'Issue details'
  draft={title, text:mail?'Hi L1 Support Team,\n\n'+text+'\n\nThank you,\nAri Rivera':text}
  subject.value=title;body.value=draft.text;body.rows=mail?8:4
  el('Hint').textContent=mail?'Demo inbox only. No external email is sent.':'Demo portal · Routed to L1 Support'
  el('Receipt').textContent=''
 }
 function editDraft(){
  const unchanged=subject.value===draft.title&&body.value===draft.text
  input.value=unchanged?cfg.samples[select.value]:[subject.value===draft.title?'':subject.value,body.value].join(' ').trim()
  controls()
 }
 subject.oninput=body.oninput=editDraft
 function controls(){
  const actions=el('Actions');actions.replaceChildren()
  const open=options().includes('send')
  el('Input').hidden=!open||structured()
  if(structured()){
   subject.readOnly=body.readOnly=!live||busy||auto||!open
   if(turns.length)el('Brand').textContent=channel==='email'?(open?'Revise message':'Sent · L1 Support'):'ICX Service Portal'
  }
  input.readOnly=!live||busy||auto||!!recording
  el('Mic').hidden=!cfg.speech||channel!=='call'||!navigator.mediaDevices
  el('Mic').disabled=busy||auto
  el('Play').hidden=!!turns.length&&!auto
  el('Play').textContent=auto?'Pause walkthrough':(channel==='call'?'▶ Play sample call':'▶ Play sample case')
  el('Play').disabled=!!recording||busy&&!auto||(!auto&&input.value!==cfg.samples[select.value])
  el('Speak').hidden=channel!=='call'||!clip||auto
  el('Speak').textContent=turns.length?'Replay reply':'Play greeting'
  el('Download').hidden=!turns.length||busy
  if(auto||options()[0]==='agent_result')return
  for(const [idx,key] of options().entries()){
   if(!live&&idx>0)continue
   const label=key==='send'&&structured()?(channel==='email'?'Send email →':'Submit request →'):names[key]
   const button=add(actions,'button',label,idx===0&&(turns.length||structured())?'primary':'')
   button.dataset.action=key;button.disabled=busy||!!recording
   button.onclick=()=>advance(key)
  }
 }
 function workshop(row){
  if(row.guide&&!row.review){
   el('Workshop').hidden=false;el('Guide').replaceChildren()
   for(const text of Object.values(row.guide))add(el('Guide'),'p',text)
   el('Attempts').textContent='Examining past cases, generating tests and evaluating drafts…'
   el('Gate').textContent='Running offline';el('Library').textContent='No live changes'
   el('Proof').textContent='';el('Package').hidden=true
  }
  const initial=turns.find(t=>t.review)
  if(!initial)return
  const {guide,review}=initial
  const panel=el('Workshop'),log=el('Attempts'),hand=el('Guide')
  panel.hidden=false
  if(row===initial){
   el('Package').hidden=false
   log.replaceChildren();hand.replaceChildren()
   for(const [key,title] of Object.entries({observations:'Evidence',cause:'Likely cause',fix:'Suggested repair',verify:'Verification',rollback:'Recovery'})){
    const line=add(hand,'p','');add(line,'b',title+' · ');line.append(guide[key])
   }
   add(log,'p',review.agent.planner+' · '+review.agent.tests+' generated checks across three synthetic cases')
   review.agent.attempts.forEach(({program,failure},n)=>{
    const card=add(log,'div','',failure?'retry':'accepted')
    add(card,'b','Draft '+(n+1)+' · '+(program.key==='amount'?'Group by amount':program.collision==='keep_last'?'Keep last row per ID':'Keep one identical copy per ID'))
    add(card,'div',failure?('Failed check · '+failure):'Passed · Stop on conflicts and reconcile every row against the ledger.')
   })
   el('Proof').textContent=review.shadow.passed?'Replay passed · '+review.shadow.samples+' cases · '+review.shadow.violations+' policy violations · Review '+review.digest.slice(0,12):review.agent.reason||'Replay failed. Nothing released.'
   el('Package').onclick=()=>{
    const a=document.createElement('a')
    a.href=URL.createObjectURL(new Blob([JSON.stringify({guide,review},null,2)],{type:'application/json'}))
    a.download='engineering-review.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
   }
  }
  const installed=turns.some(t=>t.state==='Released')
  const rejected=row.state==='Release rejected'||!review.shadow.passed
  const reused=row.verified&&row.release_digest===review.digest
  el('Gate').textContent=rejected?'Stopped · no release':reused?'Reused automatically':installed?'Approved and released':row.state==='Engineering signed'?'Verifying release':'Awaiting release approval'
  el('Library').textContent=installed?'✓ Library · Report repair v1.0.0 · '+(reused?'Verified on a new ticket':'Ready for the next matching ticket'):'Library unchanged · Original case assigned to support'
 }
 function notifyRepo(row){
  document.dispatchEvent(new CustomEvent('deskChange',{detail:{row,scenario:select.value,state:el('Gate').textContent}}))
 }
 document.addEventListener('repoStart',e=>{channel='web';select.value=e.detail;reset()})
 function reset(){
  notifyRepo(null)
  el('Workshop').hidden=true
  generation++;stop();recording?.(false);auto=busy=false;confidence=1;turns=[];token=''
  input.value=cfg.samples[select.value];setupDraft()
  for(const [i,b] of [...el('Channels').children].entries())b.setAttribute('aria-pressed',channel===channels[i])
  el('Source').textContent=channel==='call'?'Caller transcript':'Customer message'
  el('Thread').replaceChildren();clip=channel==='call'?'welcome':''
  chat(clip?greet:'Welcome to support. How can I help you?')
  el('ID').textContent='Awaiting request';el('State').textContent='Ready';el('State').className=''
  el('Summary').textContent='A case number appears after confirmation and identity verification, or at handoff.'
  el('Events').replaceChildren();el('Tools').replaceChildren()
  el('Route').textContent='Waiting for a request'
  el('Detail').textContent='Genesis will check the approved library once it has a verified ticket.'
  note('')
  el('Mode').textContent=live?(cfg.speech?'Live engine · Vosk speech recognition on the demo server. Microphone audio is sent there for transcription and discarded.':'Live engine · Text and sample playback. Install Vosk for microphone input.'):'Recorded walkthrough · Replays results from the Python engine. Run locally for microphone input, free text and reviewer choices.'
  if(structured()&&live)el('Mode').textContent='Live demo · Sample requests use the selected scenario. Edited requests may need a specialist.'
  controls()
 }
 function render(row){
  workshop(row)
  notifyRepo(row)
  const id=row.ticket
  el('ID').textContent=id?'INC–'+id.slice(0,8).toUpperCase():'Intake · '+channel
  el('State').textContent=row.state;el('State').className=row.verified?'done':''
  if(row.state==='Confirm issue')el('Summary').textContent=row.detail
  if(!id&&row.state!=='Confirm issue'&&row.state!=='Identity pending'||row.state==='Escalated'&&!row.strategy)el('Summary').textContent=row.detail
  const log=el('Events')
  if(row.state==='Confirm issue'&&turns.length>1)log.replaceChildren()
  add(log,'div',row.state);log.scrollTop=log.scrollHeight
  const offline=['Agent stopped','Offline tests passed','Engineering signed','Security signed','Released','Release rejected'].includes(row.state)
  if(offline)el('State').textContent='Escalated · original case'
  el('Route').textContent=offline?'Agent builds offline':row.clip==='prevent'?'Reuse + prevent':({REUSE:'Reuse',COMPOSE:'Compose',TRIAGE_AND_ESCALATE:'Investigate',BLOCK:'Block'})[row.strategy]||row.state
  el('Detail').textContent=row.state==='Released'?'Approved. Report Repair is now available for matching tickets.':row.state==='Pending approval'?
   (row.tools?.includes('grant')?'Authorize Finance access for this person only.':'Authorize cache recovery for this incident only.')+' The workflow is already permitted.':row.detail
  el('Tools').replaceChildren()
  for(const tool of new Set(row.tools||[]))add(el('Tools'),'span',tool)
  if(row.verified)add(el('Tools'),'span','✓ Verified')
  if(row.score)add(el('Tools'),'span',row.score.samples+' replay tests passed')
  if(row.clip==='prevent')add(el('Tools'),'span','Review queued')
  if(structured()){
   const reply=el('Receipt')
   reply.replaceChildren()
   add(reply,'b',channel==='email'?'L1 Support · Re: '+subject.value:'Portal update')
   add(reply,'div',row.reply||row.detail)
  }
  clip=row.clip;chat(row.reply)
  if(row.state==='Escalated'&&row.strategy)chat('Call ended · The next steps take place offline.')
  controls()
 }
 async function request(url,init){
  const res=await fetch(url,init)
  if(!res.ok)throw Error('Unable to complete this step. Check the local service or start over.')
  return res.json()
 }
 async function recognize(pcm,seq){
  note('Transcribing with Vosk…')
  const data=await request('desk/speech',{method:'POST',headers:{'Content-Type':'application/octet-stream'},body:pcm})
  if(seq!==generation)return
  confidence=data.confidence;input.value=data.text
  note(data.text?'Vosk · '+Math.round(confidence*100)+'% word confidence':'No words detected. Try again or type your request.')
 }
 async function sample(seq){
  const name=samples[select.value]
  if(!name||channel!=='call')return
  await play(name)
  if(seq!==generation||!auto||!cfg.speech)return
  const ctx=new OfflineAudioContext(1,16000,16000)
  const buffer=await ctx.decodeAudioData(await fetch('voice/'+name+'.mp3').then(r=>r.arrayBuffer()))
  await recognize(Int16Array.from(buffer.getChannelData(0),v=>Math.max(-32768,Math.min(32767,v*32767))),seq)
 }
 async function advance(key){
  if(busy)return
  if(key==='send'&&structured()&&(!subject.value.trim()||!body.value.trim())){note('Complete both fields before continuing.');return}
  const seq=generation
  busy=true;stop();controls()
  try{
   if(key==='send'&&!input.value.trim())throw Error('Please speak or type a request.')
   if(key==='send')chat(input.value,true)
   if(key==='confirm')chat('Yes, that’s right.',true)
   if(key==='repeat')chat(cfg.samples.build,true)
   let row
   if(live){
    const data=await request('desk/step',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token,revision:turns.length,channel,scenario:select.value,action:key,message:key==='send'?input.value:'',confidence})})
    if(seq!==generation)return
    token=data.token;row=data.turn
   }else row={...cfg.traces[select.value][turns.length],channel}
   turns.push(row)
   if(key==='engineering'&&row.state==='Engineering signed'&&row.options[0]==='security'){
    busy=false
    await advance('security')
    return
   }
   render(row)
   if(row.state==='Clarify'){auto=false;input.value='';confidence=1;if(structured()){body.value='';body.placeholder='Describe one issue, for example, My CRM account is locked.'}}
   if(auto&&row.state==='Pending approval')note('Walkthrough · The next step plays the reviewer role.')
   if(auto&&row.review)note('Walkthrough · Reviewer actions are simulated. The agent cannot sign its own work.')
   if(!options().length)note(row.verified?'Verified by Genesis · Download the case evidence below.':'Case retained for review. No further automated action.')
   if(channel==='call'&&clip)await play(clip)
   else if(auto)await wait(row.review?3800:1550)
   if(seq===generation&&row.options[0]==='agent_result'){
    busy=false;await advance('agent_result')
   }
  }catch(err){if(seq===generation){note(err.message);auto=false}}
  finally{if(seq===generation){busy=false;controls()}}
 }
 el('Play').onclick=async()=>{
  if(auto){auto=false;stop();controls();return}
  const seq=generation;auto=true;controls()
  try{
   await play('welcome')
   if(!auto||seq!==generation)return
   await sample(seq)
   while(auto&&generation===seq&&options().length){
    const key=options()[0]
    if(key==='confirm')await play('yes')
    if(!auto||generation!==seq)break
    await advance(key)
    await wait(350)
   }
  }catch(err){if(seq===generation)note(err.message)}
  finally{if(seq===generation){auto=false;controls()}}
 }
 el('Mic').onclick=async()=>{
  if(recording){recording(true);return}
  const seq=generation;stop()
  try{
   context??=new AudioContext({sampleRate:16000})
   await context.resume()
   const stream=await navigator.mediaDevices.getUserMedia({audio:true})
   const close=()=>stream.getTracks().forEach(t=>t.stop())
   if(seq!==generation||recording||busy||auto){close();return}
   const src=context.createMediaStreamSource(stream),node=context.createScriptProcessor(4096,1,1)
   const pcm=new Int16Array(16000*14);let offset=0
   node.onaudioprocess=e=>{
    const data=e.inputBuffer.getChannelData(0)
    for(let i=0;i<data.length&&offset<pcm.length;i++)pcm[offset++]=Math.max(-32768,Math.min(32767,data[i]*32767))
    if(offset===pcm.length)recording?.(true)
   }
   recording=async send=>{
    recording=null;node.onaudioprocess=null;node.disconnect();src.disconnect();close();el('Mic').textContent='Use mic'
    if(!send)return
    busy=true;controls()
    try{await recognize(pcm.slice(0,offset),seq)}
    catch{if(seq===generation)note('Recording too short or unavailable. Try again.')}
    finally{if(seq===generation){busy=false;controls()}}
   }
   src.connect(node);node.connect(context.destination)
   input.value='';el('Mic').textContent='Stop & transcribe';note('Listening · up to 14 seconds. Review the transcript before sending.');controls()
  }catch{note('Microphone unavailable. Check permissions or use the text box.')}
 }
 el('Download').onclick=async()=>{
  try{
   const data=live?await request('desk/evidence',{headers:{'X-Case':token}}):{recorded:true,turns}
   const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.download='genesis-case.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
  }catch(err){note(err.message)}
 }
 channels.forEach(c=>{add(el('Channels'),'button',c[0].toUpperCase()+c.slice(1)).onclick=()=>{channel=c;reset()}})
 el('Again').onclick=reset;el('Speak').onclick=()=>play(clip);select.onchange=reset
 el('Example').value=location.hash==='#agent'?'build':'reuse'
 for(const id of ['showBuild','novel'])document.getElementById(id).addEventListener('click',()=>{channel='web';select.value='build';reset()})
 input.oninput=()=>{confidence=1;controls();note('Typed example · Confirm the issue before proceeding.')}
 window.addEventListener('pagehide',()=>{generation++;stop();recording?.(false)})
 reset()
 if(location.hash==='#agent')document.getElementById('contact').scrollIntoView()
})().catch(()=>{document.getElementById('cxNote').textContent='Could not load the desk. Refresh or start the local server.'})
