// Offline concatenative TTS. Nothing in this module can visit or read a provider page.
'use strict';
const voiceDesk=(()=>{
 const rate=16000;
 let clips, run, trial, consoleState, verified, source, objectUrl, busy=false, frozen=false, finding=false;
 const log=()=>consoleState?.events||[];
 function stamp(x){if(!consoleState)return;consoleState.events.push({...x,at:new Date().toISOString()});changed=true}
 const get=id=>document.getElementById(id);
 function tell(x){if(get('vnote'))get('vnote').textContent=x}
 function lineKeys(p){
   if(!p)return ['test'];
   check(/^[1-9][0-9]{5}$/.test(p.id)&&['Intuitive','Analyze'].includes(p.mode),'Invalid code or instruction.');
   const a=['prefix',...p.id,p.mode,'end'];
   const text=a.map(x=>spokenBank[x].text).join(' ').replaceAll('.','');
   check(text===p.prompt.replaceAll('.','')&&p.prompt===trialPrompt(p.id,p.mode),'The exact prompt is not in this voice bank.');
   return a
 }
 async function decode(){
  const ctx=new OfflineAudioContext(1,1,rate),map={};
  for(const [name,entry] of Object.entries(spokenBank)){
   const buf=await ctx.decodeAudioData(unpack64(entry.mp3).buffer),s=buf.getChannelData(0);
   let i=0,j=s.length;
   while(i<j&&Math.abs(s[i])<.005)i++;
   while(j>i&&Math.abs(s[j-1])<.005)j--;
   check(j-i>rate*.13,'One of the local voice clips could not be decoded.');
   map[name]=s.slice(Math.max(0,i-350),Math.min(s.length,j+540))
  }
  return map
 }
 async function samples(p){
   const keys=lineKeys(p), bank=await (clips||=decode());
   const gaps=keys.map((k,i)=>i===keys.length-1?3200:(i===6||i===7)?3300:i===0?2100:990);
   const out=new Int16Array(2400+keys.reduce((n,k,i)=>n+bank[k].length+gaps[i],0));
   let j=2400;
   for(let i=0;i<keys.length;i++){
     const a=bank[keys[i]];
     for(let v=0;v<a.length;v++)out[j++]=Math.round(Math.max(-1,Math.min(1,a[v]))*31000);
     j+=gaps[i]
   }
   return out
 }
 function wav(s){
   const ab=new ArrayBuffer(44+s.length*2),v=new DataView(ab);
   function word(i,t){[...t].forEach((c,j)=>v.setUint8(i+j,c.charCodeAt(0)))}
   word(0,'RIFF');v.setUint32(4,36+s.byteLength,true);word(8,'WAVEfmt ');v.setUint32(16,16,true);
   v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,rate,true);v.setUint32(28,rate*2,true);
   v.setUint16(32,2,true);v.setUint16(34,16,true);word(36,'data');v.setUint32(40,s.byteLength,true);
   for(let i=0;i<s.length;i++)v.setInt16(44+2*i,s[i],true);
   return new Blob([ab],{type:'audio/wav'})
 }
 function available(){return navigator.mediaDevices?.enumerateDevices&&typeof Audio.prototype.setSinkId==='function'}
 function used(){return trial&&log().some(e=>e.seq===trial.seq&&e.event==='started')}
 function update(){
  if(!get('speakOne'))return;
  const can=trial&&consoleState&&!frozen&&!busy&&!finding&&!used()&&get('state')?.value==='unrun';
  get('speakOne').disabled=!(can&&verified&&get('armed').checked);
  get('exportOne').disabled=!can;
  get('armLabel').textContent=trial?'I verified '+trial.persona+' in a fresh free session with camera off.':'Load an operator file to begin.';
  get('armed').disabled=!can;
  get('vlog').disabled=!log().length||busy;
  get('stopSpeech').disabled=!busy;
  get('listAudio').disabled=busy||finding||!available();
  get('tryVoice').disabled=busy||finding||!get('outDevice').value||!get('inDevice').value;
  for(const k of ['outDevice','inDevice'])get(k).disabled=busy||finding;
  if(trial)get('vtitle').textContent=trial.persona+'   /   '+trial.mode+'   /   '+trial.seq+' of 400';
  get('trialVoice').hidden=!trial;
  get('voiceState').textContent=verified?'Route tested':'Route unverified';
  get('vstatus').textContent=trial&&!consoleState?'Manual logging only. This checkpoint has no playback history. Reconcile it with your records before continuing.':used()?'Playback started or may have started. Check the call record. Do not replay.':'';
 }
 function clearVerification(){
  verified=null;
  if(get('armed'))get('armed').checked=false;
  update()
 }
 const paths=d=>!['default','communications',''].includes(d.deviceId)&&!!d.label&&/cable|blackhole|blind.?study|blind.?lab|virtual.?mic|loopback/i.test(d.label);
 async function enumerate(){
  check(!busy&&!finding,'Audio selection is busy.');
  finding=true;clearVerification();
  let s;
  try{
   s=await navigator.mediaDevices.getUserMedia({audio:true,video:false});
   const devices=await navigator.mediaDevices.enumerateDevices();
   for(const [key,kind] of [['outDevice','audiooutput'],['inDevice','audioinput']]){
    const found=devices.filter(d=>d.kind===kind&&paths(d));
    get(key).innerHTML=opt('','Choose a virtual device')+found.map(d=>opt(d.deviceId,d.label)).join('');
    if(found.length===1)get(key).value=found[0].deviceId
   }
   tell(get('outDevice').value&&get('inDevice').value?'Verify the selected pair and run the audio check before opening a call.':'Select the endpoints of the same virtual cable. If either is missing, install or start the loopback device, then refresh.')
  }finally{s?.getTracks().forEach(t=>t.stop());finding=false;update()}
 }
 async function play(raw,route,aborted,onStart){
  const {input,output:sink}=route;
  const devices=await navigator.mediaDevices.enumerateDevices();
  const present=(kind,id)=>devices.some(d=>d.kind===kind&&paths(d)&&d.deviceId===id);
  check(present('audiooutput',sink)&&present('audioinput',input),'A virtual endpoint is missing. Check both devices.');
  const audio=new Audio();source=audio;
  await audio.setSinkId(sink);
  check(audio.sinkId===sink,'Output selection failed.');
  objectUrl=URL.createObjectURL(wav(raw));audio.src=objectUrl;
  check(!aborted.aborted&&get('inDevice').value===input&&get('outDevice').value===sink&&
   (!onStart||verified===route),'Playback canceled or route changed.');
  return new Promise((resolve,reject)=>{
   // A playing event is evidence of local playback only. Stop or timeout
   // while play() is pending leaves delivery uncertain, so prevent replay.
   let started=false,done=false;
   const mark=()=>{if(!done&&!started){started=true;onStart?.()}};
   const stop=()=>finish('Playback stopped.');
   const finish=(error,uncertain=true)=>{
    if(done)return;
    if(uncertain)mark();
    done=true;clearTimeout(timer);aborted.removeEventListener('abort',stop);
    audio.onplaying=audio.onended=audio.onerror=null;
    if(error)reject(Error(error));else resolve()
   };
   const timer=setTimeout(()=>finish('Playback timed out.'),(raw.length/rate+8)*1000);
   audio.onplaying=mark;audio.onended=()=>finish();
   audio.onerror=()=>finish('Error playing the local voice.');
   aborted.addEventListener('abort',stop,{once:true});
   try{
    audio.play().then(mark,err=>finish(err.message||'Playback failed.',
     !['NotAllowedError','NotSupportedError'].includes(err.name)))
   }catch(err){finish(err.message||'Playback could not start.',false)}
  })
 }
 // Route-only prefix. No tones are added to a trial or the exported voice WAV.
 const probeHz=[620,1170,830];
 function probe(speech){
  const length=rate*.24,spacing=rate*.32,start=rate*.12;
  const out=new Int16Array(start+spacing*probeHz.length+speech.length);
  probeHz.forEach((hz,i)=>{
   for(let j=0;j<length;j++){
    const fade=Math.min(1,j/160,(length-1-j)/160);
    out[start+i*spacing+j]=Math.round(5000*fade*Math.sin(2*Math.PI*hz*j/rate))
   }
  });
  out.set(speech,out.length-speech.length);
  return out
 }
 // Fraction of the input frame's energy in the expected tone, independent of phase.
 function toneFraction(frame,hz,sampleRate){
  const c=2*Math.cos(2*Math.PI*hz/sampleRate);
  let a=0,b=0,energy=0;
  for(const v of frame){const w=v+c*a-b;b=a;a=w;energy+=v*v}
  return energy?2*(a*a+b*b-c*a*b)/(energy*frame.length):0
 }
 async function routeTest(signal){
  clearVerification();
  const input=get('inDevice').value,output=get('outDevice').value;
  check(input&&output,'Choose both endpoints.');
  const mic=await navigator.mediaDevices.getUserMedia({audio:{deviceId:{exact:input},echoCancellation:false,noiseSuppression:false,autoGainControl:false},video:false});
  let ctx;
  try{
   check(mic.getAudioTracks()[0]?.getSettings().deviceId===input,'Could not select the requested loopback input.');
   ctx=new AudioContext();await ctx.resume();
   const analyser=ctx.createAnalyser(),track=ctx.createMediaStreamSource(mic);
   analyser.fftSize=2048;track.connect(analyser);const x=new Float32Array(2048);
   const rms=()=>{analyser.getFloatTimeDomainData(x);let sum=0;for(const v of x)sum+=v*v;return Math.sqrt(sum/x.length)};
   const pause=n=>new Promise(ok=>setTimeout(ok,n));
   await pause(230);
   let noise=0;
   for(let i=0;i<7;i++){noise=Math.max(noise,rms());await pause(48)}
   check(noise<.013,'The cable already has audio. Stop other sources, close calls and check the selected pair.');
   const data=probe(await samples(null));let tone=0,consecutive=0,peak=0,speechFrames=0;
   const timer=setInterval(()=>{
    const value=rms();
    if(tone<probeHz.length){
     consecutive=value>.012&&toneFraction(x,probeHz[tone],ctx.sampleRate)>.7?consecutive+1:0;
     if(consecutive>=3){tone++;consecutive=0}
    }else if(value>.012&&toneFraction(x,probeHz[2],ctx.sampleRate)<.3){
     peak=Math.max(peak,value);speechFrames++
    }
   },30);
   try{await play(data,{input,output},signal)}finally{clearInterval(timer)}
   check(!signal.aborted&&tone===probeHz.length&&speechFrames>=8&&peak>.018&&peak>noise*4,
    'The microphone did not receive the three tones and speech reliably. Check both endpoints and keep the tab visible.');
   verified={input,output};
   tell('The selected virtual microphone received test audio. This verifies the local route only. Set the call browser to the same input.')
  }finally{mic.getTracks().forEach(t=>t.stop());if(ctx)await ctx.close()}
 }
 async function perform(test){
  check(!busy&&!finding,'Audio selection or playback already running.');
  if(!test)check(trial&&consoleState&&verified&&!used()&&!frozen&&get('armed').checked&&get('state').value==='unrun','Verify a new free session first.');
  const p=trial;busy=true;run=new AbortController();
  const locked=[...document.querySelectorAll('nav button,#operator,#seq,#back,#advance,#resume,#checkpoint,#freeze,#state,#text,#ref')].filter(x=>!x.disabled);
  locked.forEach(e=>e.disabled=true);update();
  try{
   if(test){
    tell('Checking three tones and speech on the virtual microphone…');await routeTest(run.signal)
   }else{
    const pcm=await samples(p);
    const digest=hex(new Uint8Array(await crypto.subtle.digest('SHA-256',pcm.buffer)));
    check(trial===p&&verified&&get('armed').checked&&!run.signal.aborted,'Selection changed.');
    tell('Speaking the prompt once. Keep this tab open.');
    await play(pcm,verified,run.signal,()=>stamp({seq:p.seq,event:'started',pcmSha256:digest,samples:pcm.length,rate}));
    stamp({seq:p.seq,event:'playback-ended'});
    tell('Playback ended. Confirm delivery independently. Save the first reply and its evidence reference.')
   }
  }catch(e){
   if(!test&&p&&used())stamp({seq:p.seq,event:'interrupted'});
   clearVerification();tell('No delivery is inferred. Check the connection and evidence.');throw e
  }finally{
   if(source){source.pause();source.removeAttribute('src');source.load();source=null}
   if(objectUrl)URL.revokeObjectURL(objectUrl);objectUrl=null;
   run=null;busy=false;locked.forEach(e=>e.disabled=false);get('armed').checked=false;update()
  }
 }
 function mount(){
  trial=null;consoleState=null;frozen=false;verified=null;
  by('voiceTool').innerHTML='<section><div class="flex between"><h2>Offline voice</h2><span class="tag" id="voiceState"></span></div>'+
  '<p class="help">Use a separate virtual cable for the microphone. Keep the call’s speaker on headphones. Run the check with no call connected. Device discovery briefly requests microphone access to list labels. Test audio stays on this computer.</p>'+
  '<div class="cols"><label>Send speech to<select id="outDevice"><option value="">Virtual playback endpoint</option></select></label><label>Receive on<select id="inDevice"><option value="">Virtual microphone</option></select></label></div>'+
  '<div class="flex"><button id="listAudio">Find devices</button><button class="soft" id="tryVoice">Test cable</button><button id="stopSpeech">Stop audio</button><button id="calSave" class="right">Test WAV</button></div>'+
  '<p id="vnote" class="help callout" role="status">Choose the cable playback endpoint here and its recording endpoint in the call browser. No website is controlled by the lab.</p>'+
  '<div id="trialVoice" hidden><small id="vtitle"></small><label class="flex"><input type="checkbox" style="margin:0;min-height:1rem;width:auto" id="armed"><span id="armLabel"></span></label>'+
  '<div class="flex"><button id="speakOne" class="primary">Speak this prompt once</button><button id="exportOne">Prompt WAV</button><button id="vlog">Private playback log</button></div><p id="vstatus" class="help"></p></div></section>';
  if(!available())tell('This browser cannot select a virtual output. Use the WAV downloads on a desktop with a virtual cable.');
  act('listAudio',enumerate);act('tryVoice',()=>perform(true));act('speakOne',()=>perform(false));
  act('stopSpeech',()=>run?.abort());act('calSave',async()=>save('Voice-check.wav',wav(await samples(null))));
  act('exportOne',async()=>{const p=trial;check(p&&consoleState&&!busy&&!frozen&&!used()&&get('state').value==='unrun');const data=await samples(p);check(trial===p&&!get('exportOne').disabled,'Trial changed.');save('Prompt-'+p.seq+'.wav',wav(data));tell('Saved a prompt file. Export does not send audio. Use it only once and retain a separate playback record.')});
  act('vlog',()=>save('Private-playback-'+consoleState.id.slice(0,8)+'.json',consoleState));
  for(const n of ['outDevice','inDevice'])get(n).onchange=clearVerification;
  get('armed').onchange=update;update()
 }
 function attach(roster,previous,resuming=false){
  check(!busy,'Wait for playback to finish.');
  if(previous!=null){
   check(previous.id===roster.id&&previous.type==='playback-only'&&Array.isArray(previous.events),'Mismatched playback log.');
   const seen=new Set();let pending=null;
   for(const e of previous.events){
    check(e&&Number.isInteger(e.seq)&&e.seq>=1&&e.seq<=roster.plan.length&&typeof e.at==='string'&&Number.isFinite(Date.parse(e.at)),'Invalid playback event.');
    if(e.event==='started'){
     check(!pending&&!seen.has(e.seq)&&e.rate===rate&&Number.isSafeInteger(e.samples)&&e.samples>0&&
      typeof e.pcmSha256==='string'&&/^[a-f0-9]{64}$/i.test(e.pcmSha256),'Invalid or repeated playback start.');
     seen.add(e.seq);pending=e.seq
    }else{
     check(pending===e.seq&&['playback-ended','interrupted'].includes(e.event),'Invalid playback sequence.');
     pending=null
    }
   }
   check(!pending,'Incomplete playback history. Reconcile the original ledger before resuming.')
  }
  // Preserve legacy checkpoints as manual-only through subsequent saves.
  consoleState=previous??(resuming?null:{id:roster.id,type:'playback-only',events:[]});frozen=false;
 }
 function deviceChange(){if(!get('voiceTool'))return;run?.abort();clearVerification();tell('Audio devices changed. Check the cable again before any call.')}
 navigator.mediaDevices?.addEventListener?.('devicechange',deviceChange);
 return {mount,attach,update,show(p){trial=p;get('armed').checked=false;update()},get journal(){return consoleState},
  freeze(){frozen=true;update()},samples,wav,lineKeys}
})();
