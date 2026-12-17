(()=>{
 const link=document.getElementById('repeatFix')
 for(const [id,index] of Object.entries({known:0,combine:1,novel:2,repeatFix:3})){
  document.getElementById(id).onclick=()=>choose(index)
 }
 document.addEventListener('library-change',()=>{
  link.textContent=released?'Try the newly released repair →':'See what happens next time →'
 })
})()
