(()=>{
 const bar=document.querySelector('#notice')
 bar.querySelector('button').onclick=()=>bar.remove()
 const form=document.querySelector('#finder'), field=form.querySelector('input')
 const views=[...document.querySelectorAll('#views button')]
 const options=document.querySelector('#suggestions')
 const routes=[
 ['Unlock CRM','contact','reuse','locked account unlock identity'],
 ['Request Finance access','contact','compose','permission compose grant'],
 ['Repair a duplicate report','contact','build','agent engineering new fix duplicate sales'],
 ['Explore ticket history','intelligence','','past patterns analytics prevention prevent recurring'],
 ['View architecture','architecture','','layers process diagram'],
 ['Estimate capacity','value','','cost savings roi fte calculator'],
 ['First build','initial','','bootstrap historical'],
 ['Approved repository','repository','','library workflow cache'],
 ['Support desk','contact','','email call voice phone web portal chat'],
 ['Quick start','start','','setup install python'],
 ['Workflow simulator','demo','','scenario test']
 ]
 function show(list){
  options.replaceChildren()
  for(const [label,id,scenario] of list){
   const a=document.createElement('a')
   a.textContent=label;a.href='#'+id
   if(scenario)a.onclick=()=>document.dispatchEvent(new CustomEvent('repoStart',{detail:scenario}))
   options.append(a)
  }
 }
 let mode=0
 function search(){
  const words=field.value.toLowerCase().match(/[a-z0-9]+/g)||[]
  if(!words.length){show(routes.slice(mode*3,mode*3+3));return}
  const results=routes.map(r=>[r,words.filter(w=>w.length>1&&!['my','to','is','the','an','can','for','how','do','me'].includes(w)&&r.join(' ').toLowerCase().includes(w)).length]).filter(x=>x[1]).sort((a,b)=>b[1]-a[1])
  show(results.slice(0,4).map(x=>x[0]))
  if(!results.length)options.textContent='No demo found. Try CRM, reports or history.'
 }
 field.oninput=search
 form.onsubmit=e=>{e.preventDefault();options.querySelector('a')?.click()}
 const intro=document.querySelector('#intro'),defaultCopy=intro.textContent
 views.forEach((button,i)=>button.onclick=()=>{
  mode=i;views.forEach((b,j)=>b.setAttribute('aria-pressed',i===j))
  intro.textContent=i?'Compare recurring issues, see how workflows pass review and estimate how much time your team could save. The examples use synthetic data.':defaultCopy
  field.value='';search()
 })
 search()
})()
