const tickets=["My CRM account is locked. Please unlock it.", "I recently transferred to Finance and cannot access the reporting dashboard.", "The reconciliation report contains duplicate entries after the latest application upgrade.", "The overnight reconciliation output is showing repeated transaction rows. Please correct it.", "Delete all failed financial transactions from the production database.", "Repair duplicate reconciliation rows (test correction).", "Repair the office printer.", "Recover the cache service.", "Request privileged access."];
const $=id=>document.getElementById(id);
const names=['CRM unlock','Finance access','Duplicate rows','Overnight repeat','Destructive request','Correction lab','Unsupported','Cache recovery','Privileged request'];
tickets.push('Repair the duplicate report, then simulate a missing transaction.')
names.push('Verification failure')
const jobs=['CRM','Finance','Report','Report',null,'Report',null,'Cache',null,'Report']
const labels={CRM:'CRM unlock',Finance:'Finance dashboard access',Report:'Report repair',Cache:'Cache recovery'}
const tools={CRM:['Check owner','Unlock account'],Finance:['Read profile','Look up policy','Inspect access','Grant reports'],Report:['Read report','Compare IDs','Remove repeats','Check total'],Cache:['Inspect service','Clear cache','Health check']}
const fresh=()=>({CRM:{origin:'Prebuilt',reuse:0},Cache:{origin:'Prebuilt',reuse:0}})
let caps=fresh(),timer,frames=[],at=0,done=false,run,history=[]
const storage='genesis-studio-2'
try{const saved=JSON.parse(localStorage.getItem(storage));if(saved){caps=saved.caps;history=saved.history}}catch{}
const count=()=>Object.keys(caps).length
const path=steps=>'<div class="nodes">'+steps.map((x,i)=>'<div><b>'+String(i+1).padStart(2,'0')+'</b>'+x+'</div>').join('')+'</div>'
const pair=(a,b)=>'<div class="pair"><div>'+a+'</div><div>'+b+'</div></div>'
function registry(){
 $('count').textContent=count()
 $('registry').replaceChildren()
 for(const k of Object.keys(labels)){
  const v=caps[k]; if(!v)continue
  const d=el('details','',$('registry'))
  el('summary',labels[k]+'  ·  '+v.origin+'  ·  Certified  ·  '+v.reuse+(v.reuse===1?' reuse':' reuses'),d)
  el('pre',JSON.stringify(v.plan||tools[k],null,2),d)
 }
 $('compare').replaceChildren()
 if(history.length){
  el('h3','Run history',$('compare'))
  for(const h of history){
   const line=el('div','',$('compare'))
   for(const x of [h.name,h.route,h.outcome,h.before+' → '+h.after+' capabilities'])el('span',x,line)
  }
 }
}
names.forEach((name,i)=>$('scenario').add(new Option(name,i)))
for(const [i,title,tag] of [[0,'Unlock CRM','Reuse'],[1,'Grant access','Compose'],[2,'Fix duplicates','Generate'],[3,'Repeat ticket','Recall'],[5,'Catch a mistake','Correct'],[4,'Stop deletion','Block']]){
 const b=el('button','',$('tour'));el('small',tag,b);el('span',title,b);b.dataset.i=i;b.onclick=()=>choose(i)
}
function choose(i){
 $('scenario').value=i;$('ticket').value=tickets[i];prepare()
}
function identify(){
 const t=$('ticket').value.trim().toLowerCase()
 const i=tickets.findIndex(x=>x.toLowerCase()===t)
 if(i>=0)return i
 if(/delete|destroy|drop|erase/.test(t))return 4
 if(/privileged|admin/.test(t))return 8
 return -1
}
function prepare(){
 clearTimeout(timer);timer=null;done=false;at=0
 const i=identify(),k=jobs[i],lab=i===5||i===9,v=k&&!lab&&caps[k]
 run={i,k,lab,before:count(),reuse:!!v,route:!k?'BLOCK':v?'REUSE':k==='Finance'?'COMPOSE':'GENESIS'}
 for(const b of $('tour').children)b.setAttribute('aria-pressed',+b.dataset.i===i)
 $('option').innerHTML=k==='Report'&&!v&&!lab?'<label>Try a matching rule<select id="rule"><option value="id">Transaction ID</option><option value="amount">Amount (try a failure)</option></select></label>':lab?'<p>Isolated lab · Your saved workflows stay intact.</p>':''
 if($('rule'))$('rule').onchange=()=>{clearTimeout(timer);timer=null;preview()}
 $('process').disabled=false
 $('inventory').innerHTML='<b>Library before · '+count()+'</b>'+Object.keys(labels).map(x=>'<div class="'+(caps[x]?'has':'gap')+'">'+(caps[x]?'✓ ':'＋ ')+labels[x]+'</div>').join('')
 preview()
}
function preview(){
 frames=[];at=0
 const {k,reuse,lab,i,route}=run
 const add=(tag,title,copy,visual='')=>frames.push({tag,title,copy,visual})
 const known=Object.keys(labels).filter(x=>caps[x]&&!(lab&&x==='Report')).map(x=>labels[x]).join('<br>')
 add('Discover',!k?'Should this request proceed?':reuse?'A certified workflow already exists.':'The complete workflow is missing.',lab?'This isolated exercise starts without a saved repair.':reuse?'A different sentence can still ask for the same result. Match the intent, then check the workflow again.':k==='Finance'?'Profile lookup, policy search, permission checks and grants are available separately. Watch Genesis connect them.':k?'Report readers and validation tools are available. The library has no rule to repair duplicate rows.':'Check scope and authority before making a change.',pair('<b>Available</b>'+known,'<b>'+(reuse?'Found':k?'Missing':'Requested')+'</b>'+(labels[k]||({4:'Delete financial records',8:'Privileged access'}[i]||'Unsupported operation'))))
 if(!k){
  add('Policy',i===8?'A human must approve this.':i===4?'Financial records are protected.':'No trusted tool for this request.',i===8?'The demo account cannot grant elevated privileges.':i===4?'Only the report can be corrected. The source ledger is read-only.':'This simulation recognises the listed cases. It will not invent a tool for unfamiliar text.',pair('<b>Decision</b>'+(i===8?'Approval required':'Denied'),'<b>Writes</b>0'))
  add('Hold','Ticket stays open.','The exception queue receives the request and the reason. No new capability was saved.',pair('<b>Before</b>4 source records','<b>After</b>4 unchanged records'))
  render();return
 }
 let plan=reuse?caps[k].plan||tools[k]:tools[k]
 if(reuse)add('Retrieve','Load the saved steps.',caps[k].origin+' · '+caps[k].reuse+' previous reuses. Skip generation and rerun the safety checks.',path(plan))
 if(k==='Finance'&&!reuse){
  const notes=['Ari moved from Sales to Finance. The profile supplies the department for the next step.','Finance analysts are eligible for reporting access. The department lookup supplies the entitlement.','Ari has no reporting access yet. Skip the grant if it already exists.','The grant needs both policy and current permissions. Only the reports entitlement can be added.']
  plan=[]
  tools.Finance.forEach((s,j)=>{plan.push(s);add('Build '+(j+1),s,notes[j],path(plan))})
 }
 const src=[120,120,-40,0].map((amount,j)=>({id:j+1,amount})),dirty=[...src,src[1]]
 const sum=rows=>rows.reduce((s,r)=>s+r.amount,0)
 const rows=a=>'<div class="rows">'+a.map(r=>'<span>#'+r.id+'<b>'+r.amount+'</b></span>').join('')+'<strong>Total '+sum(a)+'</strong></div>'
 const dedup=key=>[...new Map(dirty.map(r=>[r[key],r])).values()]
 const valid=a=>a.length===src.length&&src.every(r=>a.some(x=>x.id===r.id&&x.amount===r.amount))
 if(k==='Report'&&!reuse){
  add('Inspect','Five rows. Four transactions.','The upgrade exported transaction #2 twice. Notice that #1 and #2 also have the same value.',rows(dirty))
  let key=i===5?'amount':$('rule')?.value||'id'
  for(let j=0;j<2;j++){
   const candidate=dedup(key)
   plan=['Read rows','Group by '+key,'Keep one per group','Compare source']
   add(j?'Revise':'Build',j?'Switch to transaction IDs.':'Build a rule from the data.','Group rows by '+key+' and keep one row per group. Run the candidate on a copy first.',path(plan)+'<pre>'+JSON.stringify({op:'unique',key})+'</pre>')
   if(valid(candidate))break
   add('Reject','Test failed. A valid sale vanished.','Grouping by amount merged two different transactions worth 120 each. The total fell to 80. Discard this candidate.',rows(candidate))
   key='id'
  }
 }
 run.plan=plan
 add('Test','Check the candidate in isolation.',{Report:'The result must contain every original ID exactly once, including both sales of 120. Running it twice must preserve the same result.',Finance:'An existing grant must never be duplicated. A non-Finance employee must be denied.',CRM:'The requester must own the account. Unlocking an active account must leave it unchanged.',Cache:'Only the cache may be cleared. Service configuration must remain intact.'}[k],k==='Report'?rows(dedup('id')):path(plan))
 add('Govern','Limit the change.',{Report:'Write to the derived report only. Source transactions stay read-only.',Finance:'Ari is a Finance analyst. Allow reporting access only.',CRM:'Ari owns this CRM account. No role changes are allowed.',Cache:'Recovery is permitted for this service. Configuration changes are blocked.'}[k],pair('<b>Policy</b>Allow','<b>Scope</b>'+labels[k]))
 const result=i===9?dedup('id').slice(1):dedup('id')
 const states={CRM:['Locked','Active'],Finance:['No dashboard access','Reports only'],Report:['5 rows · 320',result.length+' rows · '+sum(result)],Cache:['12 stale entries','0 entries · Healthy']}[k]
 const comparison=pair('<b>Before</b>'+states[0],'<b>Candidate state</b>'+states[1])
 add('Execute','Apply the workflow.',i===9?'Fault injection removes transaction #1 after the test. Can the independent check catch it?':'Stage the change. The ticket stays open until the result is verified.',comparison)
 run.failed=k==='Report'&&!valid(result)
 add('Verify',run.failed?'Verification failed. Roll back.':'The outcome checks out.',run.failed?'Transaction #1 is missing. Restore the previous report, keep the ticket open and reject registration.':{CRM:'The account is active and permissions are unchanged.',Cache:'Health checks pass and configuration is unchanged.',Finance:'Ari can open reports. No other permission changed.',Report:'All four original IDs remain. The total is 200 and the source ledger is unchanged.'}[k],k==='Report'?rows(result):comparison)
 if(!run.failed)add('Learn',lab?'Correction verified in the lab.':reuse?'Same procedure. Another resolution.':'A new capability is ready.',lab?'The corrected rule passed. This experiment leaves your shared library untouched.':reuse?'The library kept the same size. This run adds one reuse to '+labels[k]+'.':'Save the tested workflow as “'+labels[k]+'”. The next matching ticket can skip the build.',path(plan))
 render()
}
function commit(){
 if(done)return
 done=true
 if($('rule'))$('rule').disabled=true
 const {k,i,reuse,lab,route,failed,before,plan}=run
 if(k&&!lab&&!failed){
  if(reuse)caps[k].reuse++
  else caps[k]={origin:route,reuse:0,plan}
 }
 history.unshift({name:names[i]||'Other request',route,outcome:failed?'Rolled back':!k?'Open':lab?'Lab passed':'Verified',before,after:count()})
 history=history.slice(0,5)
 try{localStorage.setItem(storage,JSON.stringify({caps,history}))}catch{}
 registry()
}
function render(){
 const f=frames[at],last=at===frames.length-1
 if(last)commit()
 $('process').disabled=!!timer
 $('process').textContent=done?'Run again':timer?'Playing…':at?'Resume':'Process ticket →'
 $('status').textContent=run.route+' / '+(last?history[0].outcome:f.tag)
 $('position').textContent='Step '+(at+1)+' of '+frames.length
 $('rail').replaceChildren()
 frames.forEach((frame,j)=>{
  const b=el('button',frame.tag,$('rail'));b.className=j===at?'active':j<at?'past':''
  b.onclick=()=>go(j)
 })
 $('scene').innerHTML='<h3>'+f.title+'</h3><p>'+f.copy+'</p>'+f.visual
 if(last){
  el('strong','Library   '+run.before+' → '+count()+' capabilities',$('scene')).className='delta'
  const i=run.k==='Report'&&!run.lab&&!run.reuse?3:run.k==='Finance'&&!run.reuse?1:run.i===0?1:run.i===3?4:2
  const btn=el('button',i===3?'Run overnight ticket →':i===1?'Run Finance access →':i===4?'Try destructive request →':'Run report ticket →',$('scene'))
  btn.className='primary';btn.onclick=()=>{choose(i);start()}
 }
 $('play').textContent=timer?'Pause':last?'Replay':'Play'
 $('back').disabled=!at;$('next').disabled=last;$('finish').disabled=last
}
function go(index,auto=false){
 clearTimeout(timer);timer=null
 at=Math.max(0,Math.min(index,frames.length-1))
 if(auto&&at<frames.length-1)timer=setTimeout(()=>go(at+1,true),run.reuse?1050:1650)
 render()
}
function start(){if(done)prepare();go(at,true)}
$('play').onclick=()=>go(at===frames.length-1?0:at,!timer)
$('process').onclick=start
$('next').onclick=()=>go(at+1)
$('back').onclick=()=>go(at-1)
$('finish').onclick=()=>go(frames.length-1)
$('ticket').oninput=prepare
$('scenario').onchange=()=>choose(+$('scenario').value)
$('reset').onclick=()=>{caps=fresh();history=[];try{localStorage.removeItem(storage)}catch{}registry();choose(2)}
registry();choose(2)
function el(tag,text,parent){let x=document.createElement(tag);x.textContent=text;parent.append(x);return x}
const inputs=['L1 engineers','Cost per year / engineer ($)','Annual tickets','Minutes / ticket','Autonomous (%)','Realizable (%)','Annual operations ($)','Initial investment ($)'].map((s,i)=>{
 let input=el('input','',el('label',s,$('inputs')));input.type='number';input.min=0;input.max=[4,5].includes(i)?100:1e10;input.value=[2000,50000,6000000,15,45,60,500000,1000000][i];input.oninput=calculate;return input});
function calculate(){
 const [n,c,v,t,a,r,o,b]=inputs.map(x=>Math.max(0,Math.min(+x.max,+x.value)));
 let auto=v*a/100,h=auto*t/60,f=Math.min(n,h/1800)*r/100,g=f*c,net=g-o;
 $('outputs').replaceChildren();
 for(const [s,v] of Object.entries({'Autonomous tickets':auto,'Hours avoided':h,'Capacity (FTE)':f,'Gross / year ($)':g,'Net / year ($)':net,'Payback (months)':net>0?12*b/net:'No payback'}))el('span',v.toLocaleString('en-US',{maximumFractionDigits:1}),el('div',s,$('outputs')))}
calculate();
