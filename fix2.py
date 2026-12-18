import re, json, sys

def sub1(s, old, new, fn, expect=None):
    n = s.count(old)
    if n == 0 or (expect and n != expect):
        print(f"!! {fn}: gặp {n} lần (cần {expect}): {old[:70]}"); sys.exit(1)
    return s.replace(old, new)

NEW_READ = r"""(function(){
var btn=document.getElementById('read'),s=window.speechSynthesis;
if(!btn)return;
if(!s||!window.SpeechSynthesisUtterance){btn.style.display='none';return}
var vi=btn.querySelector('.vi'),en=btn.querySelector('.en'),lab=[vi.textContent,en.textContent];
var NAMES={'Tết':'Tet','Tí':'Tee','Hồng':'Hong','Na':'Nah','Minh':'Ming'};
var enV=null,viV=null,run=0;
function rank(v){var r=0;if(/^en[-_]GB/i.test(v.lang))r+=4;if(/natural|neural|online|premium|enhanced/i.test(v.name))r+=3;if(/google uk|daniel|serena|kate|libby|sonia|arthur|linh|an\b/i.test(v.name))r+=2;return r}
function best(re){var vs=s.getVoices().filter(function(v){return re.test(v.lang)});vs.sort(function(a,b){return rank(b)-rank(a)});return vs[0]||null}
function pick(){enV=best(/^en([-_]|$)/i);viV=best(/^vi([-_]|$)/i)}
pick();if(s.addEventListener)s.addEventListener('voiceschanged',pick);
function ui(on){btn.setAttribute('aria-pressed',on?'true':'false');vi.textContent=on?'Dừng đọc':lab[0];en.textContent=on?'Stop':lab[1]}
function stopAll(){run++;s.cancel();ui(false)}
function seg(t){var out=[],last=0,re=/[A-Za-zÀ-ỹ]+/g,m,x;
 function add(str){if(/[A-Za-z]/.test(str))out.push([str,0])}
 while((m=re.exec(t))){if(NAMES.hasOwnProperty(m[0])){add(t.slice(last,m.index));out.push([m[0],1]);last=m.index+m[0].length}}
 add(t.slice(last));return out}
btn.onclick=function(){
 if(s.speaking||s.pending||btn.getAttribute('aria-pressed')==='true'){stopAll();return}
 pick();
 var parts=CFG.en.match(/[^.!?]+[.!?]+[”"’']*\s*|[^.!?]+$/g)||[CFG.en],list=[];
 parts.forEach(function(p){seg(p.trim()).forEach(function(x){list.push(x)})});
 var id=++run;
 list.forEach(function(x,i){
  var isName=x[1],u;
  if(isName&&viV){u=new SpeechSynthesisUtterance(x[0]);u.lang='vi-VN';u.voice=viV;u.rate=.85}
  else{u=new SpeechSynthesisUtterance(isName?NAMES[x[0]]:x[0].trim());u.lang='en-GB';u.rate=.9;if(enV)u.voice=enV}
  u.pitch=1;
  if(i===list.length-1){u.onend=u.onerror=function(){if(id===run)ui(false)}}
  s.speak(u)});
 ui(true)};
window.addEventListener('pagehide',function(){s.cancel()});
})();"""

for f in ['xuan','he','thu','dong']:
    fn=f+'.html'
    s=open(fn,encoding='utf-8').read()
    # 1. thay khối đọc cũ
    a=s.index("(function(){\nvar btn=document.getElementById('read')")
    endmark="window.addEventListener('pagehide',function(){s.cancel()});\n})();"
    b=s.index(endmark,a)+len(endmark)
    s=s[:a]+NEW_READ+s[b:]
    # 2. CFG.en: trả tên riêng về dạng gốc (code mới tự xử lý cách đọc)
    m=re.search(r'"en": "((?:[^"\\]|\\.)*)"',s)
    en=json.loads('"'+m.group(1)+'"')
    for bad,good in [('Tee','Tí'),('Ming','Minh'),('Nah','Na'),('Hong','Hồng')]:
        en=re.sub(r'\b'+bad+r'\b',good,en)
    s=s[:m.start(1)]+json.dumps(en,ensure_ascii=False)[1:-1]+s[m.end(1):]
    if f=='he':
        s=sub1(s,"như tờ giấy dó","như tờ giấy",fn,1)
        s=sub1(s,"as still as a sheet of handmade dó paper","as still as a sheet of paper",fn,1)
        s=sub1(s,"as still as a sheet of handmade paper","as still as a sheet of paper",fn,1)
        s=sub1(s,"Red River embankment","Hồng River embankment",fn,2)
        # nhạc nhẹ hơn
        s=sub1(s,'"sc": "A4:1 C5:1 D5:2 R:.5 C5:.5 D5:.5 F5:1.5 D5:1 C5:3 R:.5 D5:1 C5:1 A4:2 G4:1 A4:5", "B": 0.9',
                 '"sc": "A4:2 C5:2 D5:3 R:1 C5:2 A4:2 G4:3 R:1 A4:2 C5:2 D5:2 F5:3 R:1 D5:2 C5:2 A4:4", "B": 0.6',fn,1)
        for old,new in [
         ("g2.gain.value=.12;","g2.gain.value=.05;"),
         ("l.frequency.value=5.2;lg.gain.setValueAtTime(0,t);lg.gain.linearRampToValueAtTime(f*.006,t+d*.7)","l.frequency.value=4.4;lg.gain.setValueAtTime(0,t);lg.gain.linearRampToValueAtTime(f*.004,t+d*.8)"),
         ("g.gain.linearRampToValueAtTime(.28,t+.18);g.gain.setTargetAtTime(.22,t+.2,.2);g.gain.setTargetAtTime(0,t+d*.92,.05);","g.gain.linearRampToValueAtTime(.15,t+.4);g.gain.setTargetAtTime(.11,t+.45,.35);g.gain.setTargetAtTime(0,t+d*.88,.18);"),
         ("bg.gain.linearRampToValueAtTime(.022,t+.08);bg.gain.setTargetAtTime(.005,t+.2,.15);bg.gain.setTargetAtTime(0,t+d*.92,.05);","bg.gain.linearRampToValueAtTime(.008,t+.1);bg.gain.setTargetAtTime(.002,t+.3,.2);bg.gain.setTargetAtTime(0,t+d*.88,.18);"),
         ("x.stop(t+d+.4)","x.stop(t+d+1)"),
         ("pt+=B*2)","pt+=B*4)"),
         ("pg.gain.linearRampToValueAtTime(.1,pt+.01);pg.gain.exponentialRampToValueAtTime(.001,pt+1.6);","pg.gain.linearRampToValueAtTime(.04,pt+.06);pg.gain.exponentialRampToValueAtTime(.001,pt+2.4);"),
         ("po.stop(pt+1.7)","po.stop(pt+2.5)")]:
            s=sub1(s,old,new,fn,1)
    open(fn,'w',encoding='utf-8').write(s)
    print(fn,'xong')
