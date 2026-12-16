(()=>{
 const get=id=>document.getElementById(id)
 const icons={
 inbox:'M3 4h18v16H3z M3 13h5l2 3h4l2-3h5 M7 8h10',
 reuse:'M20 10a8 8 0 0 0-14-4L3 9m0-6v6h6M4 14a8 8 0 0 0 14 4l3-3m0 6v-6h-6',
 compose:'M3 3h6v6H3zM15 15h6v6h-6zM9 6h9v9M3 15h6v6H3zM9 18h6',
 generate:'M10 3Q11 12 20 12Q11 13 10 22Q9 13 1 12Q9 11 10 3ZM19 2v6m-3-3h6',
 block:'M8 2h8l6 6v8l-6 6H8l-6-6V8zM8 12h8',
 checks:'M12 2l9 4v6q-1 7-9 10Q4 19 3 12V6zM8 12l3 3 5-6',
 execute:'M2 13h5l3-9 4 16 3-7h5',
 library:'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
 hold:'M12 2a10 10 0 1 0 .01 0M12 6v7l4 2'
 }
 for(const [id,d] of Object.entries(icons)){
 get(id).querySelector('i').innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"><path d="'+d+'"/></svg>'
 }
 const cases={
 known:['CRM account locked','reuse','Certified unlock available','Account unlocked','Account locked again'],
 combine:['Finance dashboard access','compose','Individual tools only','Access workflow saved','Another Finance transfer'],
 novel:['Duplicate report rows','generate','No matching repair','Report repair saved','Repeated rows overnight'],
 denied:['Delete financial records','block','Protected source data','Held for review','Deletion requested again']
 }
 let example='known',repeat=false,selected='reuse',route,copy={}
 function select(id){
 selected=id
 for(const b of get('map').querySelectorAll('button'))b.setAttribute('aria-pressed',b.id===id)
 get('focusName').textContent=get(id).querySelector('b').textContent
 get('focusText').textContent=copy[id]
 draw()
 }
 function update(){
 const [title,first,before,after,again]=cases[example]
 route=repeat&&first!=='block'?'reuse':first
 for(const id of Object.keys(cases))get(id).setAttribute('aria-pressed',example===id)
 get('batchTitle').textContent=repeat?again:title
 get('wave').textContent=repeat?'↶ Replay original request':'Send a similar ticket →'
 get('startState').textContent=repeat&&route==='reuse'?'Certified workflow available':before
 get('endState').textContent=repeat&&route==='reuse'?'Verified fix reused':after
 const display={inbox:repeat?'Similar request':'Incoming request',reuse:'Certified fix',compose:'Combine tools',generate:'Build new logic',block:'Stop unsafe actions',library:'Verified workflows',hold:'Human decision',execute:'Check actual state'}
 for(const [id,t] of Object.entries(display))get(id).querySelector('span').textContent=t
 copy={
 inbox:'Read the request, identify the affected system and check the requester’s authority. Different wording can describe the same underlying problem.',
 brain:'Genesis searches the capability library by intent and checks whether a certified workflow applies. A new ticket format alone does not require new automation.',
 reuse:repeat&&first!=='reuse'&&first!=='block'?'The first request added a verified workflow to the library. Genesis recognises the same need in different words, checks permissions again and reuses the saved steps.':'Past incidents show that account lockouts recur. A team can prepare and certify an unlock workflow in advance. Genesis checks account ownership before each use.',
 compose:'The team already has tools to read a profile, check policy and inspect permissions. Genesis connects them in the right order before granting only the reporting access allowed.',
 generate:'The library has no repair for repeated report rows. Genesis builds a rule that groups rows by transaction ID, then tests that legitimate transactions with equal amounts survive.',
 block:'A familiar request can still be unsafe. The source ledger is protected, so Genesis stops the deletion before execution. Repeating it cannot override policy.',
 checks:'Check the allowed operations, test the candidate on independent examples and confirm permissions. Reject unsafe steps before they can change data.',
 execute:'Apply the change and read the actual result back. If the check fails, roll back and leave the ticket open. A successful check allows closure.',
 library:'Teams seed the library with certified solutions to recurring problems. Genesis adds a new workflow only after testing and verified execution, saving its steps and evidence for future matches.',
 hold:'Leave the request unresolved and preserve the reason for review. Human reviewers can investigate without granting the automation extra permissions.'}
 select(selected)
 }
 function draw(){
 const svg=get('wires'),box=svg.getBoundingClientRect(),mobile=matchMedia('(max-width:850px)').matches
 if(!box.width)return
 const loc=id=>{const r=get(id).getBoundingClientRect();return {x:r.left-box.left+r.width/2,y:r.top-box.top+r.height/2,l:r.left-box.left,r:r.right-box.left,t:r.top-box.top,b:r.bottom-box.top}}
 let paths=''
 function wire(a,b,tint,custom){
 const p=loc(a),q=loc(b),color=getComputedStyle(get(tint)).getPropertyValue('--ink').trim()
 const mid=(p.r+q.l)/2
 let d=custom||('M'+p.r+' '+p.y+' C'+mid+' '+p.y+' '+mid+' '+q.y+' '+q.l+' '+q.y)
 const active=a==='inbox'||(a==='brain'?b===route:['reuse','compose','generate','block'].includes(a)?a===route:route!=='block')
 const id='tip'+a+b
 paths+='<defs><marker id="'+id+'" orient="auto" markerWidth="8" markerHeight="8" refX="7" refY="4" markerUnits="userSpaceOnUse"><path fill="'+color+'" d="M0 0L8 4 0 8Z"/></marker></defs>'
 paths+='<g fill="none" stroke="'+color+'" opacity="'+(active?1:.32)+'"><path d="'+d+'" stroke-width="2" stroke-opacity=".6" marker-end="url(#'+id+')"/>'
 if(active)paths+='<path class="stream" d="'+d+'" stroke-width="3" stroke-linecap="round" stroke-dasharray="4 76"/>'
 paths+='</g>'
 }
 const down=(a,b)=>wire(a,b,b,'M'+loc(a).x+' '+loc(a).b+' V'+loc(b).t)
 const lib=loc('library'),core=loc('brain')
 if(!mobile){
 wire('inbox','brain','inbox')
 for(const k of ['reuse','compose','generate','block']){
 wire('brain',k,k)
 if(k!=='block')wire(k,'checks',k)
 }
 wire('block','hold','block')
 wire('checks','execute','execute')
 down('execute','library')
 wire('library','brain','library','M'+lib.r+' '+lib.y+' h10 V0 H'+core.x+' V'+core.t)
 }else{
 down('inbox','brain')
 for(const k of ['reuse','compose','generate','block']){
 const q=loc(k)
 wire('brain',k,k,'M'+core.x+' '+core.b+' V'+q.y+' H'+(q.x<core.x?q.r:q.l))
 }
 const gate=loc('checks')
 for(const k of ['reuse','generate']){
 const p=loc(k)
 wire(k,'checks',k,'M'+p.l+' '+p.y+' H-7 V'+gate.y+' H'+gate.l)
 }
 const p=loc('compose')
 wire('compose','checks','compose','M'+p.l+' '+p.y+' H'+(core.x-4)+' V'+gate.y+' H'+gate.r)
 down('block','hold');down('checks','execute');down('execute','library')
 wire('library','brain','library','M'+lib.x+' '+lib.b+' v12 H'+(box.width-4)+' V'+core.y+' H'+core.r)
 }
 svg.innerHTML=paths
 }
 for(const b of get('map').querySelectorAll('button'))b.onclick=()=>{select(b.id);if(matchMedia('(max-width:850px)').matches)document.querySelector('.inspector').scrollIntoView({block:'nearest'})}
 for(const id of Object.keys(cases))get(id).onclick=()=>{example=id;repeat=false;selected=cases[id][1];update()}
 get('wave').onclick=()=>{repeat=!repeat;selected=repeat&&example!=='denied'?'reuse':cases[example][1];update()}
 update()
 new ResizeObserver(draw).observe(get('map'))
})()
