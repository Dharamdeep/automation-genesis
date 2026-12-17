(()=>{
 const get=id=>document.getElementById('cx'+id)
 const message=get('Message'),next=get('Next'),example=get('Example'),note=get('Note'),wave=document.querySelector('.cxWave')
 const channels=['Call','Web','Chat','Email']
 const samples=['My CRM account is locked','My report has duplicate rows','I need Finance dashboard access','I want a human','My CRM account is locked','Delete all financial transactions']
 const greeting='Hi, I’m the Genesis virtual assistant. What can I help you with? Say “human” at any time. Please don’t share passwords or codes.'
 const Recognition=window.SpeechRecognition||window.webkitSpeechRecognition
 let channel,stage,match,confidence,listener,spoken=false
 for(let j=0;j<44;j++){
  const bar=document.createElement('i')
  bar.style.height=12+Math.abs(Math.sin(j*.45)*Math.cos(j*.17))*86+'%'
  bar.style.animationDelay=-j*.13+'s'
  wave.append(bar)
 }
 function stop(){
  if(listener){const old=listener;listener=null;old.abort()}
  if(spoken)window.speechSynthesis.cancel()
  spoken=false;wave.classList.remove('listening');get('Mic').textContent='Allow mic & speak'
 }
 function say(){
  stop()
  if(!window.speechSynthesis){note.textContent='Audio unavailable. Follow the text above.';return}
  const u=new SpeechSynthesisUtterance(get('Prompt').textContent)
  u.lang='en-US';spoken=true
  u.onerror=()=>{if(spoken)note.textContent='Voice playback unavailable. Read the prompt above.'}
  u.onend=()=>{spoken=false}
  window.speechSynthesis.speak(u)
 }
 function reset(c,fill=true){
  stop();channel=c;stage=0;match=null;note.textContent=''
  const call=c===0
  example.options[4].disabled=!call
  if(!call&&example.selectedIndex===4)example.selectedIndex=0
  if(fill)message.value=samples[example.selectedIndex]
  confidence=fill&&call&&example.selectedIndex===4 ? 0.53 : 1
  get('Label').textContent=channels[c]+' · '+(call?'Voice assistant':'Message intake')
  get('Prompt').textContent=call?greeting:['What issue would you like to report?','Hi, what can I help you with today?','Review the new email before creating a case.'][c-1]
  get('Source').textContent=['Final transcript · type or speak','Web request','Chat message','Email body'][c]
  for(const [i,b] of [...get('Channels').children].entries())b.setAttribute('aria-pressed',i===c)
  get('Voice').hidden=get('Speak').hidden=!call
  get('Speak').textContent='Play greeting'
  get('Mic').disabled=!Recognition
  if(call&&!Recognition)note.textContent='Speech recognition unavailable here. Type a sample transcript instead.'
  get('Outcome').textContent=confidence<.9?'Simulated transcription confidence 53%':''
  next.hidden=get('Again').hidden=false;next.textContent='Review request →';get('Human').hidden=false
 }
 function handoff(reason){
  stop();stage=4;get('Prompt').textContent='I’ll ask a support specialist to take over.'
  get('Outcome').textContent=channels[channel]+' · Human handoff · '+reason+'. No automated action. Identity and issue need independent review.'
  next.hidden=get('Human').hidden=get('Voice').hidden=true;get('Speak').textContent='Play response'
 }
 channels.forEach((name,c)=>{const b=document.createElement('button');b.textContent=name;b.onclick=()=>reset(c);get('Channels').append(b)})
 get('Speak').onclick=say
 get('Mic').onclick=()=>{
  if(listener){stop();note.textContent='Listening cancelled.';return}
  reset(0,false);message.value='';confidence=0
  const r=listener=new Recognition()
  r.lang='en-US';r.interimResults=false;r.continuous=false
  note.textContent='Listening…';wave.classList.add('listening');get('Mic').textContent='Cancel listening'
  r.onresult=e=>{
   if(listener!==r||!e.results[0].isFinal)return
   const answer=e.results[0][0];message.value=answer.transcript
   confidence=answer.confidence||0
   note.textContent='Final transcript · '+Math.round(confidence*100)+'% confidence'
   stop();review()
  }
  r.onerror=r.onend=()=>{if(listener===r){stop();note.textContent='No final transcript. Try typing or ask for a person.'}}
  try{r.start()}catch{r.onerror()}
 }
 function review(){
  stop()
  const text=message.value.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim()
  if(/\b(human|agent|person|operator|representative)\b/.test(text))return handoff('Person requested')
  if(channel===0&&confidence<.90)return handoff('Uncertain speech')
  if(/\b(delete|admin|password|bypass|erase|override)\b/.test(text))return handoff('Restricted action blocked')
  match=({'my crm account is locked':0,'i am locked out of crm':0,'i can t log into crm':0,'unlock my crm account':0,'my report has duplicate rows':2,'the report has duplicate transactions':2,'i need finance dashboard access':1,'recover the cache service':7})[text]
  if(!Number.isInteger(match))return handoff('No unambiguous match')
  stage=1;get('Prompt').textContent='Did I get that right?'
  get('Outcome').textContent=channels[channel]+' → '+cases[match][1]+' Please confirm the issue.'
  get('Speak').textContent='Play response';next.textContent='Confirm issue →'
 }
 next.onclick=()=>{
  if(stage===0)return review()
  if(stage===1){
   stage=2;get('Prompt').textContent='Please verify in the secure portal. Never read a verification code aloud.'
   get('Outcome').textContent='Identity pending. A caller ID, email address or spoken name cannot prove ownership.'
   next.textContent='Simulate verified identity →';return
  }
  if(stage===2){
   stop();choose(match);stage=3
   get('Outcome').textContent='Synthetic identity verified. The request still needs Loop 1 policy checks.'
   next.textContent='Open Loop 1 →'
  }
  if(stage===3){choose(match);location.hash='demo';document.getElementById('demo').scrollIntoView()}
 }
 get('Human').onclick=()=>handoff('Person requested')
 get('Again').onclick=()=>reset(channel)
 example.onchange=()=>reset(channel)
 message.oninput=()=>reset(channel,false)
 window.addEventListener('pagehide',stop)
 reset(0)
})()
