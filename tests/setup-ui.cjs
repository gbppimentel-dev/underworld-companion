// Exact-size browser checks using a local Chrome DevTools endpoint and assets server.
const fs=require('fs'),path=require('path'),assert=require('assert');
(async()=>{
 const [debug='9222',http='8000']=process.argv.slice(2);
 const page=(await(await fetch(`http://127.0.0.1:${debug}/json/list`)).json()).find(x=>x.type==='page');
 const ws=new WebSocket(page.webSocketDebuggerUrl),pending=new Map();let seq=0;
 ws.onmessage=e=>{const j=JSON.parse(e.data);if(j.id){const p=pending.get(j.id);if(p){pending.delete(j.id);j.error?p.reject(j.error):p.resolve(j.result)}}};
 await new Promise(r=>ws.onopen=r);
 const call=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}))});
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value};
 await call('Page.enable');await call('Emulation.setDeviceMetricsOverride',{width:538,height:468,deviceScaleFactor:1,mobile:false});
 await call('Page.navigate',{url:`http://127.0.0.1:${http}/setup.html`});await new Promise(r=>setTimeout(r,800));
 await evaluate(`(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(x=>x.decode()));globalThis.testCalls=[];globalThis.Thor={setupAction:x=>testCalls.push(x),openCompanion:()=>testCalls.push('open'),closeSetup:()=>testCalls.push('close')};})()`);
 const dir=path.resolve(__dirname,'../build/review/setup');fs.mkdirSync(dir,{recursive:true});
 const states=[['needs-setup','Hades was found. Set Up Link installs the local live-data connection and backs up the original game files.',false],['ready','Hades is linked. Choose Underworld Companion as its companion in Cocoon.',true],['close-game','Close Hades in GameNative, then return here to set up the link.',false],['unsupported','This Hades executable differs from the supported Windows x64 build. No game files were changed.',false],['repair','The game link needs repair. Close Hades before choosing Repair Link.',true],['removed','The original game files are restored. Your saves and companion plans were kept.',false]];
 for(const [state,message,managed]of states){
  await evaluate(`setupState(${JSON.stringify({state,message,managed})});document.querySelector('main').scrollTop=0;`);
  const m=await evaluate(`({horizontal:document.documentElement.scrollWidth>innerWidth,vertical:document.documentElement.scrollHeight>innerHeight,broken:[...document.images].filter(x=>!x.naturalWidth).length,buttons:[...document.querySelectorAll('#actions button')].map(x=>({text:x.textContent,bottom:x.getBoundingClientRect().bottom,right:x.getBoundingClientRect().right})),mainBottom:document.querySelector('main').getBoundingClientRect().bottom,footer:document.querySelector('footer').scrollWidth>document.querySelector('footer').clientWidth})`);
  assert(!m.horizontal&&!m.vertical&&!m.broken&&!m.footer,JSON.stringify({state,m}));assert(m.buttons.every(x=>x.bottom<=m.mainBottom&&x.right<=538));
  if(state==='needs-setup')assert.deepEqual(m.buttons.map(x=>x.text),['Set Up Link','Check Again']);
  if(state==='ready')assert.equal(m.buttons[0].text,'Open Companion');
  const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});fs.writeFileSync(path.join(dir,`setup-${state}.png`),Buffer.from(shot.data,'base64'));
 }
 await evaluate(`setupState({state:'ready',message:'Ready',managed:true});document.querySelector('#maintenance').open=false;moveSelection(-1);`);assert.equal(await evaluate('document.activeElement.tagName'),'SUMMARY');assert(!await evaluate("controls().some(x=>x.dataset.action==='remove')"));await evaluate('activateSelected()');assert(await evaluate("document.querySelector('#maintenance').open"));assert.deepEqual(await evaluate('testCalls'),[]);
 await evaluate(`setupState({state:'needs-setup',message:'<script>unsafe()</script>',managed:false});moveSelection(1);activateSelected();`);assert.deepEqual(await evaluate('testCalls'),['install']);assert.equal(await evaluate('document.querySelector("#message script")!==null'),false);
 await evaluate(`setupState({state:'ready',message:'Ready',managed:true});backToRun();setupState({state:'unsupported',message:'Unsupported'});backToRun()`);assert.deepEqual(await evaluate('testCalls'),['install','open','close']);
 console.log('PASS: six setup states fit538x468, bundled logo/fonts load, actions remain visible, physical selection/Back route correctly and status text stays escaped');ws.close();
})().catch(e=>{console.error(e);process.exit(1)});
