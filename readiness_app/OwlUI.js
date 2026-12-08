const $ = id => document.getElementById(id);
const fields = {instructions:{file:null,text:'',loading:false,version:0},draft:{file:null,text:'',loading:false,version:0}};
let previous = null, dirty = false, running = false;
const checks = ['checkWordCount','checkContent','checkStructure','checkCitations','checkTone'];
const source = key => document.querySelector(`input[name="${key}Source"]:checked`).value;
const value = key => source(key)==='file' ? fields[key].text.trim() : $(key).value.trim();
const elt = (tag, cls, val) => { const e=document.createElement(tag); if(cls)e.className=cls; if(val!==undefined)e.textContent=val; return e; };
const error = msg => { $('inputError').textContent=msg; $('inputError').classList.toggle('hidden',!msg); };
function changed(){
  if(previous){dirty=true;$('resultNotice').textContent='Outdated results: inputs or settings changed. Run Check Assignment to refresh.';$('resultNotice').classList.remove('hidden');}
  refresh();
}
function refresh(){
  const words=value('draft').match(/\b[\w]+(?:['’\-][\w]+)*\b/g)||[];
  $('wordCount').hidden=!value('draft'); $('wordCount').textContent=`Word count (estimated): ${words.length}`;
  const msgs=[];
  for(const key of Object.keys(fields)){
    const text=value(key), label=key==='draft'?'Draft':'Instructions';
    let status='Unable to evaluate', detail='Provide readable text.';
    if(fields[key].loading){status='Needs clarification';detail='Text extraction is running.';}
    else if(text.length>=10){status='Clear';detail=`${text.length.toLocaleString()} characters available${source(key)==='file'?' (extracted text is editable below)':''}.`;
      if(key==='instructions'&&text.length<25){status='Needs clarification';detail='Instructions may be too short to identify requirements.';}
    }
    else if(text){status='Needs clarification';detail='Very little text supplied.';}
    msgs.push(`${label}: ${status} — ${detail}`);
  }
  $('understanding').replaceChildren(...msgs.map(x=>elt('p','',x)));
  const n=checks.filter(k=>$(k).checked).length, mode=document.querySelector('input[name="reviewMode"]:checked').value;
  const effort=n<=2&&mode==='fast'?'Lower':mode==='detailed'?'Higher':'Moderate';
  $('effortIndicator').textContent=`Estimated evaluation effort: ${effort} (${n} checks; ${mode==='fast'?'standard':mode} mode). Not a duration estimate.`;
}
function setSource(key){
  const paste=source(key)==='text';
  $(`${key}Upload`).hidden=paste; $(key).hidden=!paste; $(`${key}TextLabel`).classList.toggle('hidden',!paste);
  $(`${key}ExtractedWrap`).hidden=paste||!fields[key].file;
  changed();
}
async function loadFile(key,file){
  const state=fields[key], version=++state.version;
  state.file=null;state.text='';state.loading=false;
  $(`${key}ExtractedWrap`).hidden=true;
  $(`${key}Remove`).classList.add('hidden');
  if(!file){$(`${key}FileStatus`).textContent='No file selected.';changed();return;}
  if(!/\.(txt|pdf|docx)$/i.test(file.name)||file.size===0||file.size>10*1024*1024){$(`${key}File`).value='';error('Choose a nonempty TXT, PDF, or DOCX up to 10 MB.');changed();return;}
  state.file=file;state.loading=true;
  $(`${key}FileStatus`).textContent=`Extracting ${file.name}...`;error('');refresh();
  try{
    const ext=file.name.split('.').pop().toLowerCase();
    const res=await fetch(`/api/extract?ext=${encodeURIComponent(ext)}`,{method:'POST',headers:{'Content-Type':'application/octet-stream'},body:file});
    const data=await res.json();if(!res.ok)throw Error(data.error||'Extraction failed.');
    if(version!==state.version)return;
    state.text=data.text;
    $(`${key}Extracted`).value=data.text;
    $(`${key}ExtractedWrap`).hidden=false;
    $(`${key}Remove`).classList.remove('hidden');
    $(`${key}FileStatus`).textContent=`${file.name} · extracted ${data.text.length.toLocaleString()} characters. Review or correct below.`;
  }catch(e){if(version!==state.version)return;state.file=null;state.text='';$(`${key}File`).value='';$(`${key}FileStatus`).textContent='Extraction failed.';error(e.message);}
  finally{if(version===state.version){state.loading=false;changed();}}
}
for(const key of Object.keys(fields)){
  document.querySelectorAll(`input[name="${key}Source"]`).forEach(r=>r.addEventListener('change',()=>setSource(key)));
  $(`${key}File`).addEventListener('change',e=>loadFile(key,e.target.files[0]));
  $(`${key}Remove`).addEventListener('click',()=>{fields[key].version++;fields[key].file=null;fields[key].text='';fields[key].loading=false;$(`${key}File`).value='';$(`${key}FileStatus`).textContent='No file selected.';$(`${key}ExtractedWrap`).hidden=true;changed();});
  $(key).addEventListener('input',changed);
  $(`${key}Extracted`).addEventListener('input',e=>{fields[key].text=e.target.value;changed();});
}
$('optionalPrompt').addEventListener('input',changed);
checks.forEach(k=>$(k).addEventListener('change',changed));
document.querySelectorAll('input[name="reviewMode"]').forEach(r=>r.addEventListener('change',()=>{$('modeDescription').textContent=r.value==='detailed'?'Detailed uses the same configured AI checker; second-reviewer corrections require separate model support.':'Fast uses local checks and the configured AI checker when available.';changed();}));
function display(data,old){
 const root=$('results');root.replaceChildren();
 const summary=elt('div','run-summary');const counts=data.counts;
 summary.append(elt('h3','',`${counts.Present} Present · ${counts.Missing} Missing · ${counts['Needs review']} Needs review · ${counts['Not evaluated']} Not evaluated`));
 if(data.summary)summary.append(elt('p','summary-text',data.summary));
 summary.append(elt('p','provenance',data.model?`Live result from Purdue GenAI · model ${data.model} · ${data.seconds} s. Quotations were checked against the draft; word count is calculated in Python.`:'Local-only evaluation: no AI model was called. Content findings are placeholders marked Needs review.'));
 if((data.notes||[]).length){const d=elt('details','notes');d.append(elt('summary','',`Validation notes (${data.notes.length})`));data.notes.forEach(note=>d.append(elt('p','',note)));summary.append(d);}
 root.append(summary);
 const issues=data.instruction_issues||[];
 if(issues.length){const box=elt('section','instruction-issues');box.append(elt('h3','',`Instruction issues (${issues.length})`));
  for(const issue of issues){const it=elt('div','issue-item');it.append(elt('strong','',issue.title));
   issue.passages.forEach(p=>it.append(elt('p','evidence',`From the instructions: “${p}”`)));
   it.append(elt('p','',issue.explanation));if(issue.next_action)it.append(elt('p','next-action',`Next: ${issue.next_action}`));box.append(it);}
  root.append(box);}
 const oldMap=new Map((old?.results||[]).map(r=>[r.id+'|'+r.check,r.status]));
 const groups=['Missing','Needs review','Present','Not evaluated'];
 for(const status of groups){const rows=data.results.filter(r=>r.status===status);if(!rows.length)continue;
  const block=elt('section','result-card '+({'Missing':'missing','Needs review':'review','Present':'present','Not evaluated':'review'}[status]));
  block.append(elt('h3','',`${status} (${rows.length})`));
  for(const item of rows){const section=elt('div','result-item');section.append(elt('strong','',item.requirement));
   const oldStatus=oldMap.get(item.id+'|'+item.check);
   if(oldStatus&&oldStatus!==item.status)section.append(elt('p','comparison',`Changed: ${oldStatus} → ${item.status}`));
   if(item.evidence)section.append(elt('p','evidence',`“${item.evidence}”`));
   if(item.status!=='Present'||!item.evidence)section.append(elt('p','',item.explanation||'No explanation provided.'));
   if(item.next_action)section.append(elt('p','next-action',`Next: ${item.next_action}`));
   const more=elt('details','more');more.append(elt('summary','','Details'));
   if(item.status==='Present'&&item.evidence&&item.explanation)more.append(elt('p','',item.explanation));
   if(item.instruction_quote)more.append(elt('p','',`From the instructions: “${item.instruction_quote}”`));
   more.append(elt('p','',`Source: ${item.source||'unknown'}`));
   section.append(more);
   block.append(section);
  }root.append(block);
 }
 $('emptyResults').classList.add('hidden');root.classList.remove('hidden');
}
$('checkButton').addEventListener('click',async()=>{
 if(running)return;error('');
 for(const key of Object.keys(fields)){
  if(fields[key].loading)return error('Wait until file extraction finishes.');
  if(!value(key))return error(`Provide readable ${key==='draft'?'draft':'instructions'} text first.`);
 }
 const selected=checks.filter(k=>$(k).checked);if(!selected.length)return error('Choose at least one check.');
 const payload={instructions:value('instructions'),draft:value('draft'),rubric:'',focus:$('optionalPrompt').value.trim(),checks:selected,mode:document.querySelector('input[name="reviewMode"]:checked').value};
 running=true;$('checkButton').disabled=true;$('checkButton').textContent='Checking...';
 const progress=$('progress');progress.className='progress';
 progress.textContent=aiEnabled&&selected.includes('checkContent')?'Sending the instructions and draft to Purdue GenAI… this usually takes 10–30 seconds.':'Running local checks…';
 try{
  const response=await fetch('/api/check',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const data=await response.json();if(!response.ok)throw Error(data.error||'Evaluation failed.');
  progress.classList.add('hidden');
  display(data,previous);previous=data;dirty=false;$('resultNotice').classList.add('hidden');
 }catch(e){
  const msg=`Processing error: ${e.message}`;error(msg);
  progress.className='progress failed';progress.textContent=previous?`${msg} The results below are from the previous run.`:msg;
 }
 finally{running=false;$('checkButton').disabled=false;$('checkButton').textContent='Check Assignment';}
});
let aiEnabled=false;
fetch('/api/health').then(r=>r.json()).then(h=>{aiEnabled=h.ai_enabled;
 $('checkerStatus').textContent=h.ai_enabled?`AI checker: ${h.service} · model ${h.model}`:`AI checker not available: ${h.ai_problem||'not configured.'} Only word count gives real results; content items will be Needs review.`;
 $('checkerStatus').classList.toggle('offline',!h.ai_enabled);
}).catch(()=>{$('checkerStatus').textContent='AI checker status unavailable: the local server is not responding.';$('checkerStatus').classList.add('offline');});
$('resetButton').addEventListener('click',()=>{
 for(const key of Object.keys(fields)){
  fields[key].version++;fields[key].file=null;fields[key].text='';fields[key].loading=false;
  $(`${key}File`).value='';$(`${key}Extracted`).value='';$(key).value='';
  $(`${key}FileStatus`).textContent='No file selected.';$(`${key}ExtractedWrap`).hidden=true;
  document.querySelector(`input[name="${key}Source"][value="file"]`).checked=true;
  $(`${key}Upload`).hidden=false;$(key).hidden=true;$(`${key}TextLabel`).classList.add('hidden');
 }
 $('optionalPrompt').value='';checks.forEach(k=>$(k).checked=['checkWordCount','checkContent'].includes(k));
 document.querySelector('input[name="reviewMode"][value="fast"]').checked=true;
 $('results').replaceChildren();$('results').classList.add('hidden');$('emptyResults').classList.remove('hidden');
 $('resultNotice').classList.add('hidden');$('progress').classList.add('hidden');previous=null;dirty=false;error('');refresh();
});
refresh();
