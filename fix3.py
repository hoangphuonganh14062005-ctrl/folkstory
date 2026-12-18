import re,subprocess,sys
NEW_READ = r"""(function(){
var btn=document.getElementById('read'),s=window.speechSynthesis;
if(!btn)return;
if(!s||!window.SpeechSynthesisUtterance){btn.style.display='none';return}
var vi=btn.querySelector('.vi'),en=btn.querySelector('.en'),lab=[vi.textContent,en.textContent];
var NAMES={'Tết':'Tet','Tí':'Tee','Hồng':'Hohng','Na':'Nah','Minh':'Ming','Vũ Môn':'Voo Mohn'};
var enV=null,run=0;
function rank(v){var r=0;if(/^en[-_]GB/i.test(v.lang))r+=4;if(/natural|neural|online|premium|enhanced/i.test(v.name))r+=3;if(/google uk|daniel|serena|kate|libby|sonia|arthur/i.test(v.name))r+=2;return r}
function pick(){var vs=s.getVoices().filter(function(v){return /^en([-_]|$)/i.test(v.lang)});vs.sort(function(a,b){return rank(b)-rank(a)});enV=vs[0]||null}
pick();if(s.addEventListener)s.addEventListener('voiceschanged',pick);
function ui(on){btn.setAttribute('aria-pressed',on?'true':'false');vi.textContent=on?'Dừng đọc':lab[0];en.textContent=on?'Stop':lab[1]}
function stopAll(){run++;s.cancel();ui(false)}
btn.onclick=function(){
 if(s.speaking||s.pending||btn.getAttribute('aria-pressed')==='true'){stopAll();return}
 pick();
 var txt=CFG.en.replace(/Vũ Môn|[A-Za-zÀ-ỹ]+/g,function(w){return NAMES.hasOwnProperty(w)?NAMES[w]:w});
 var parts=txt.match(/[^.!?]+[.!?]+[”"’']*\s*|[^.!?]+$/g)||[txt],id=++run;
 parts.forEach(function(p,i){
  var u=new SpeechSynthesisUtterance(p.trim());
  u.lang='en-GB';u.rate=.9;u.pitch=1;if(enV)u.voice=enV;
  if(i===parts.length-1){u.onend=u.onerror=function(){if(id===run)ui(false)}}
  s.speak(u)});
 ui(true)};
window.addEventListener('pagehide',function(){s.cancel()});
})();"""
for f in ['xuan','he','thu','dong']:
    fn=f+'.html'; s=open(fn,encoding='utf-8').read()
    a=s.index("(function(){\nvar btn=document.getElementById('read')")
    end="window.addEventListener('pagehide',function(){s.cancel()});\n})();"
    b=s.index(end,a)+len(end)
    s=s[:a]+NEW_READ+s[b:]
    open(fn,'w',encoding='utf-8').write(s)
    js=re.findall(r'<script>(.*?)</script>',s,re.S)[-1]
    open('/tmp/x.js','w',encoding='utf-8').write(js)
    print(fn,'JS OK' if subprocess.run(['node','--check','/tmp/x.js']).returncode==0 else 'JS LỖI','| còn vi-VN:', 'vi-VN' in s)
