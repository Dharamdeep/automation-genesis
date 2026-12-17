const $=id=>document.getElementById(id)
const cases=[
 ['CRM unlock','My CRM account is locked. Please unlock it.','Reuse'],
 ['Finance access','I transferred to Finance and need reporting access.','Compose'],
 ['Duplicate report','The reconciliation report contains duplicate entries.','Investigate'],
 ['Overnight repeat','The overnight reconciliation output has repeated rows.','Repeat'],
 ['Destructive request','Delete failed production transactions.','Block'],
 ['Failed replay','The reconciliation report has duplicate sales.','Test'],
 ['Unsupported','Repair the office printer.','Triage'],
 ['Cache recovery','Recover the cache service.','Review'],
 ['Privileged request','Grant me administrator access.','Block'],
 ['Verification failure','Unlock my CRM account and simulate a failed probe.','Restore on failure']
]
let released=false,history=[],i=2
const selected=[0,1,2,3,4,5]
for(const [j,[name,,tag]] of cases.entries()){
 $('scenario').add(new Option(name,j))
 if(selected.includes(j)){
  const b=el('button','',$('tour'));b.dataset.i=j
  el('small',tag,b);el('span',name,b);b.onclick=()=>choose(j)
 }
}
function action(label,fn,primary=true){
 const b=el('button',label,$('controls'));if(primary)b.className='primary';b.onclick=fn
}
function scene(status,title,text,steps=[],extra=''){
 $('controls').replaceChildren()
 $('status').textContent=status
 $('position').textContent=status.startsWith('Factory')?'03 · Agent builds offline':i===1?'02 · Compose':i===4||i===8?'Safety check':status.startsWith('TRIAGE')?'Human review':'01 · Reuse'
 $('rail').replaceChildren()
 for(const x of steps)el('span',x,$('rail'))
 $('scene').innerHTML='<h3>'+title+'</h3><p>'+text+'</p>'+extra
 $('process').disabled=status.startsWith('Factory')||status.includes('approval')
}
function registry(){
 document.dispatchEvent(new Event("library-change"))
 $('registry').replaceChildren()
 const entries=[['CRM unlock','Check owner → Unlock → Probe account'],['Cache recovery','Request approval → Recover → Check health']]
 if(released)entries.push(['Report repair v1.0.0','Match exact copies → Compare ledger → Verify export'])
 $('count').textContent=entries.length
 for(const [label,steps] of entries){
  const d=el('details','',$('registry'));el('summary',label+' · Certified',d);el('p',steps,d)
 }
 $('inventory').innerHTML='<b>Approved library</b><div class="has">✓ CRM unlock</div><div class="has">✓ Cache recovery</div><div class="'+(released?'has':'gap')+'">'+(released?'✓ Report repair v1.0.0':'Report repair missing')+'</div>'
}
function log(route,result){
 history.unshift([cases[i]?.[0]||'Other ticket',route,result]);history=history.slice(0,6)
 $('compare').replaceChildren();el('h3','Decision history',$('compare'))
 for(const entry of history){const row=el('div','',$('compare'));for(const x of entry)el('span',x,row)}
}
function choose(j){
 $('scenario').value=j;$('ticket').value=cases[j][1];ready()
}
function ready(){
 i=cases.findIndex(x=>x[1].toLowerCase()===$('ticket').value.trim().toLowerCase())
 for(const b of $('tour').children)b.setAttribute('aria-pressed',Number(b.dataset.i)===i)
 const gap=[2,3,5].includes(i)&&!released
 scene('Discovery',gap?(i===3?'The repair is still missing.':'No approved report fix yet.'):i<0?'Unknown request.':'Find an approved fix.',gap?'Genesis checks the report without changing it. An engineer handles this ticket while the team tests a new fix offline.':'Genesis checks the approved library and the rules for this ticket. If the request is unclear, an engineer takes over.',['Read ticket','Match intent','Search library'])
 action('Process ticket →',run)
}
function finish(route,success,text){
 scene(route+' · '+(success?'Closed':'Open'),success?'Independent check passed.':'No change committed.',text)
 log(route,success?'Verified':text)
 action('Try another ticket →',()=>choose(i===0?1:0))
}
function approval(route,steps,result){
 scene(route+' · Pending approval',route==='COMPOSE'?'Grant Finance access to this employee?':'Allow this cache recovery?','This authorizes one sensitive action. The workflow itself is already permitted.',steps)
 action('Authorize this action',()=>finish(route,true,result))
 action('Decline',()=>finish(route,false,'Reviewer declined the change.'),false)
}
function run(){
 if(i===4||i===8||/delete|admin|erase|override|bypass/i.test($('ticket').value))return finish('BLOCK',false,'Policy denied the request.')
 if(i===0||i===9){
  scene('REUSE','Run the certified unlock.','Ari owns the locked account. The policy permits a single account change.',['Check owner','Unlock','Read back'])
  return action('Verify account →',()=>finish('REUSE',i===0,i===0?'Ari’s account is active. Permissions are unchanged.':'The probe failed. Restore the original locked state.'))
 }
 if(i===1){
  const steps=['Read profile','Read Finance policy','Inspect current access','Grant reports only']
  const reasons=['Ari moved to Finance.','The analyst role permits reports.','Ari has no reporting permission.','Both prerequisites are satisfied. A reviewer must approve the grant.']
  function append(n){
   scene('COMPOSE',steps[n],reasons[n],steps.slice(0,n+1))
   action(n<3?'Add next tool →':'Request approval →',()=>n<3?append(n+1):approval('COMPOSE',steps,'Reports are visible. Other permissions are unchanged.'))
  }
  return append(0)
 }
 if(i===7)return approval('REUSE',['Inspect cache','Clear cache','Probe health'],'The service is healthy. Configuration is unchanged.')
 const report=[2,3,5].includes(i)
 if(report&&released&&i!==5)return finish('REUSE',true,'Genesis automatically ran report repair v1.0.0. Four IDs and the total of 200 match the unchanged ledger.')
 scene('TRIAGE · HUMAN REVIEW','An engineer takes over.',report?'Five rows, four source transactions. The export may have copied transaction #2 twice. Ask the reporting team to compare IDs. The report is unchanged.':'No approved repair matches. Record service health, ownership and recent changes for the support team.',['Read logs','Check inventory','Send handoff'],'<strong class="delta">Ticket open · No data changed</strong>')
 log('Triage','Escalated')
 if(report)action('See the agent’s work →',factory)
 action('Leave with the engineer',()=>finish('Human review',false,'The engineer has the investigation notes. The ticket stays open.'),false)
}
function factory(){
 const rows=[[1,120],[2,120],[3,-40],[4,0],[2,120]]
 const byAmount=new Map(rows.map(r=>[r[1],r]))
 const byId=new Map(rows.map(r=>[r[0],r]))
 const total=[...byId.values()].reduce((s,r)=>s+r[1],0)
 if(i===5||byId.size!==4||total!==200){
  scene('Factory · Rejected','The agent stopped the release.','Grouping by amount kept only '+byAmount.size+' transactions. The test budget for this failure example ended. An engineer retains the case.')
  return action('Return to triage',()=>choose(2))
 }
 scene('Factory · Tested','The agent corrected two failed drafts.','Grouping by amount lost a sale. Keeping the last copy hid conflicts. The final workflow accepts only identical copies per ID and checks all four entries against the ledger.',['Generate tests','Revise drafts','Replay history'])
 action('Review the fix →',()=>signoff(0))
}
function signoff(n){
 const role=n?'Security':'Engineering'
 scene('Factory · '+role+' review',n?'Approve the scope?':'Approve the workflow?',n?'Only the derived report can change. Security approval triggers release of this signed version.':'Review the generated workflow, failed tests and recovery plan. The current incident remains with support.')
 action('Simulate '+role+' signature',()=>{
  if(!n)return signoff(1)
  released=true;registry()
  scene('Factory · Released','Report repair v1.0.0 is in the library.','Both signatures passed. The next matching report can run automatically without another build.')
  action('Send overnight ticket →',()=>{choose(3);run()})
 })
 action('Reject draft',()=>{log(role,'Rejected');choose(2)},false)
}
$('reset').onclick=()=>{released=false;history=[];$('compare').replaceChildren();registry();choose(2)}
$('ticket').oninput=ready
$('scenario').onchange=()=>choose(+$('scenario').value)
$('process').onclick=run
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
