(()=>{
 const views=[...document.querySelectorAll('#views button')]
 const options=document.querySelector('#suggestions')
 const groups=[
  [
   ['Unlock CRM','contact','reuse'],
   ['Request Finance access','contact','compose'],
   ['Repair a duplicate report','contact','build'],
   ['Support desk','contact'],
   ['Workflow simulator','demo']
  ],
  [
   ['Explore ticket history','intelligence'],
   ['View architecture','architecture'],
   ['First build','initial'],
   ['Approved repository','repository'],
   ['Quick start','start']
  ]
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
 const intro=document.querySelector('#intro'),defaultCopy=intro.textContent
 views.forEach((button,i)=>button.onclick=()=>{
  views.forEach((b,j)=>b.setAttribute('aria-pressed',i===j))
  intro.textContent=i?'Compare recurring issues and see how workflows pass review. The examples use synthetic data.':defaultCopy
  show(groups[i])
 })
 show(groups[0])
})()
