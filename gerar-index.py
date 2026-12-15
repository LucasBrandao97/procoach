#!/usr/bin/env python3
"""Gera o index.html do site a partir do procoach.html do build.

Uso:
  python3 gerar-index.py caminho/do/procoach.html [--rotulo "6.7 (teste 3)"]

O que faz (o jogo em si não é alterado, exceto o texto do rótulo, se --rotulo for usado):
  - cabeçalho de PWA (declaração de página, ajuste de celular, manifesto, ícones);
  - popup de notas de atualização (lê o novidades.json: aparece uma vez por 'versao');
  - faixa "Nova versão disponível" (compara o 'build' do novidades.json com o da página aberta);
  - pede armazenamento persistente ao navegador (protege os saves);
  - registro do sw.js;
  - tutorial "Como instalar" (15/12/2026): popup na 1ª visita pelo navegador (abas Android, iPhone e Levar a carreira),
    botão no menu inicial do jogo (no navegador "Como instalar o app"; no app instalado "Levar carreira (Exportar/Importar)")
    e, no iPhone, aviso único na 1ª vez que o app instalado abre (as carreiras do Safari não aparecem nele);
  - grava o 'build' (impressão digital do jogo) dentro do novidades.json.
Antes de rodar: editar o novidades.json (versao, data, titulo, itens). Não mexer no campo 'build'.
"""
import sys, json, hashlib, os

args = sys.argv[1:]
rotulo = None
if '--rotulo' in args:
    i = args.index('--rotulo')
    rotulo = args[i + 1]
    del args[i:i + 2]
if len(args) != 1:
    sys.exit(__doc__)

src = open(args[0], encoding='utf-8').read()
if rotulo:
    # 6.8 (10B): o menu escreve "Versão <GAME_VER> · uso pessoal" (o número vem do jogo); troca só o do menu (class="ver")
    import re
    achados = re.findall(r'class="ver">Versão [^<·]+ · uso pessoal', src)
    if len(achados) != 1:
        sys.exit('Rótulo do menu não encontrado (class="ver">Versão … · uso pessoal deve aparecer 1 vez; achados: %d). Ajuste o script.' % len(achados))
    src = src.replace(achados[0], 'class="ver">Versão %s · uso pessoal' % rotulo)

build = hashlib.sha1(src.encode('utf-8')).hexdigest()[:12]

aqui = os.path.dirname(os.path.abspath(__file__))
caminho_nov = os.path.join(aqui, 'novidades.json')
nov = json.load(open(caminho_nov, encoding='utf-8'))
nov['build'] = build
with open(caminho_nov, 'w', encoding='utf-8') as f:
    json.dump(nov, f, ensure_ascii=False, indent=2)
    f.write('\n')

HEAD = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0A1628">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="ProCoach">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="procoach-build" content="__BUILD__">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="icon" type="image/png" href="icon-192.png">
'''.replace('__BUILD__', build)

TAIL = r'''
<script>
(function(){
  var CHAVE='procoach-nota-vista';
  function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
  function el(tag,css,txt){var e=document.createElement(tag);if(css)e.style.cssText=css;if(txt!=null)e.textContent=txt;return e}
  function buscar(){return fetch('novidades.json',{cache:'no-store'}).then(function(r){return r.ok?r.json():null}).catch(function(){return null})}

  // C: pedir armazenamento persistente (protege os saves)
  try{if(navigator.storage&&navigator.storage.persist){navigator.storage.persist().catch(function(){})}}catch(e){}

  // A: popup de notas de atualização (uma vez por versão)
  function popup(nov){
    if(!nov||!nov.versao||ls(CHAVE)===nov.versao)return;
    var fundo=el('div','position:fixed;inset:0;z-index:99998;background:rgba(5,10,18,.72);display:flex;align-items:center;justify-content:center;padding:16px;padding-top:max(16px,env(safe-area-inset-top));padding-bottom:max(16px,env(safe-area-inset-bottom));font-family:Barlow,system-ui,sans-serif');
    fundo.setAttribute('role','dialog');fundo.setAttribute('aria-modal','true');
    // 6.8 (10B): caixa em coluna; só a lista rola e o "Entendi" fica sempre à vista (no celular, com 10 itens, ele só aparecia rolando)
    var cx=el('div','max-width:420px;width:100%;max-height:85vh;max-height:85dvh;display:flex;flex-direction:column;background:#0E1A2B;color:#E6EDF7;border:1px solid #2A4366;border-radius:14px;padding:20px 18px 14px;box-shadow:0 12px 40px rgba(0,0,0,.5)');
    cx.appendChild(el('div','flex:none;font-family:\'Barlow Condensed\',Barlow,system-ui,sans-serif;font-size:22px;font-weight:700;color:#F2C230;margin-bottom:4px',nov.titulo||'Novidades'));
    if(nov.data)cx.appendChild(el('div','flex:none;font-size:12px;color:#8FA3BF;margin-bottom:12px','Atualização de '+nov.data));
    var ul=el('ul','flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;margin:0;padding:0 6px 0 20px;font-size:15px;line-height:1.45');
    (nov.itens||[]).forEach(function(t){var li=el('li','margin-bottom:8px',t);ul.appendChild(li)});
    cx.appendChild(ul);
    var b=el('button','flex:none;display:block;width:100%;min-height:46px;margin-top:12px;border:0;border-radius:10px;background:#F2C230;color:#14201A;font-size:16px;font-weight:700;cursor:pointer','Entendi');
    // 6.9 (S5): foco no "Entendi" ao abrir e Esc fecha (como o Entendi)
    function fechar(){ls(CHAVE,nov.versao);document.removeEventListener('keydown',tecla,true);fundo.remove()}
    function tecla(ev){if(ev.key==='Escape'||ev.key==='Esc'){ev.preventDefault();ev.stopPropagation();fechar()}}
    b.onclick=fechar;
    fundo.setAttribute('aria-label',nov.titulo||'Novidades');
    cx.appendChild(b);fundo.appendChild(cx);document.body.appendChild(fundo);
    document.addEventListener('keydown',tecla,true);
    try{b.focus({preventScroll:true})}catch(e){b.focus()}
  }

  // B: faixa "Nova versão disponível"
  var meu=(document.querySelector('meta[name="procoach-build"]')||{}).content;
  var faixa=null;
  function mostrarFaixa(){
    if(faixa)return;
    faixa=el('div','position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom));z-index:99997;display:flex;align-items:center;gap:8px;background:#F2C230;color:#14201A;border-radius:12px;padding:10px 12px;box-shadow:0 6px 24px rgba(0,0,0,.45);font-family:Barlow,system-ui,sans-serif;font-size:15px;font-weight:600');
    faixa.setAttribute('role','status');
    faixa.appendChild(el('span','flex:1','Nova versão disponível.'));
    var a=el('button','min-height:40px;border:0;border-radius:8px;background:#14201A;color:#F2C230;font-weight:700;padding:0 14px;cursor:pointer','Atualizar');
    // 6.9 (S1): com partida em andamento, pede confirmação; depois grava a carreira e espera a gravação terminar (até 5 s) antes de recarregar
    var conf=false;
    a.onclick=function(){
      var emp=false;try{emp=!!(window.procoachEmPartida&&window.procoachEmPartida())}catch(e){}
      if(emp&&!conf){conf=true;faixa.firstChild.textContent='Há uma partida em andamento: atualizar agora recomeça a data. Atualizar mesmo?';a.textContent='Sim, atualizar';return}
      a.disabled=true;a.textContent='Salvando…';
      var g=null;try{g=window.procoachSalvar?window.procoachSalvar():null}catch(e){}
      Promise.race([Promise.resolve(g).catch(function(){}),new Promise(function(r){setTimeout(r,5000)})]).then(function(){location.reload()});
    };
    var d=el('button','min-height:40px;border:0;border-radius:8px;background:transparent;color:#14201A;font-weight:600;padding:0 8px;cursor:pointer','Depois');
    d.onclick=function(){faixa.remove();faixa=null;conf=false;adiado=Date.now()};
    faixa.appendChild(a);faixa.appendChild(d);document.body.appendChild(faixa);
  }
  var adiado=0;
  function conferir(){
    if(!meu||Date.now()-adiado<600000)return;
    buscar().then(function(n){if(n&&n.build&&n.build!==meu)mostrarFaixa()});
  }

  // D (15/12/2026): tutorial "Como instalar" e "Levar a carreira" (Exportar/Importar)
  var CH_INST='procoach-instalar-visto',CH_APP='procoach-app-dica-vista';
  var ehApp=false;try{ehApp=(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true}catch(e){}
  var ua=navigator.userAgent||'';
  var ehIOS=/iPhone|iPad|iPod/.test(ua)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
  var ehAndroid=/Android/.test(ua);
  var pedido=null;
  window.addEventListener('beforeinstallprompt',function(ev){ev.preventDefault();pedido=ev;var b=document.getElementById('pc-inst-agora');if(b)b.style.display='block'});
  window.addEventListener('appinstalled',function(){pedido=null;ls(CH_INST,'1');var b=document.getElementById('pc-inst-agora');if(b)b.style.display='none'});
  var TUT={
    android:{t:'Android',passos:[
      'Abra o link no <b>Chrome</b>.',
      'Se aparecer o botão <b>Instalar agora</b> aqui embaixo, toque nele e confirme. Pronto!',
      'Se não aparecer: toque no menu <b>⋮</b> (três pontinhos, no canto de cima) e escolha <b>Instalar app</b> (ou <b>Adicionar à tela inicial</b>) e confirme.',
      'O ícone do ProCoach aparece na tela inicial. Abra por ele: o jogo ocupa a tela toda e funciona mesmo sem internet depois da 1ª vez.'],
      nota:'No Android, o app e o Chrome usam as <b>mesmas carreiras</b>: não precisa levar nada.'},
    iphone:{t:'iPhone',passos:[
      'Abra o link no <b>Safari</b> (em outros navegadores o caminho muda).',
      'Toque em <b>Compartilhar</b> (o quadrado com a setinha para cima, na barra de baixo; no iPad, em cima).',
      'Role a lista e toque em <b>Adicionar à Tela de Início</b>.',
      'Toque em <b>Adicionar</b>. O ícone do ProCoach aparece na Tela de Início: abra o jogo sempre por ele.'],
      nota:'⚠️ No iPhone, o app instalado guarda as carreiras <b>separadas</b> das do Safari. Se você já tem uma carreira no Safari, veja a aba <b>Levar a carreira</b>.'},
    levar:{t:'Levar a carreira',passos:[
      '<b>No Safari</b> (onde a carreira está): no menu inicial, toque em <b>Carregar jogo</b> e em <b>Exportar</b> na carreira (ou <b>Exportar todas</b>). Com a carreira aberta, também dá em <b>Configurações › Exportar carreira</b>.',
      'Toque em <b>Baixar arquivo</b>. O iPhone guarda o arquivo no app <b>Arquivos</b>, na pasta <b>Downloads</b>. Se o arquivo não aparecer, use <b>Copiar texto</b>.',
      '<b>Abra o ProCoach pelo ícone</b> da Tela de Início, toque em <b>Carregar jogo › Importar carreira de arquivo</b> e escolha o arquivo em <b>Arquivos › Downloads</b>. Se você copiou o texto, cole no campo de texto da mesma tela e toque em <b>Importar texto</b>.',
      'A carreira entra como uma carreira nova na lista. A do Safari continua lá (pode apagar depois, em Carregar jogo).'],
      nota:'Dica: exporte de vez em quando também como cópia de segurança. Se o histórico do navegador for apagado, as carreiras guardadas nele somem.'}
  };
  function tutorial(aba,depois){
    if(document.getElementById('pc-inst'))return;
    var fundo=el('div','position:fixed;inset:0;z-index:99998;background:rgba(5,10,18,.72);display:flex;align-items:center;justify-content:center;padding:16px;padding-top:max(16px,env(safe-area-inset-top));padding-bottom:max(16px,env(safe-area-inset-bottom));font-family:Barlow,system-ui,sans-serif');
    fundo.id='pc-inst';fundo.setAttribute('role','dialog');fundo.setAttribute('aria-modal','true');fundo.setAttribute('aria-label','Como instalar o ProCoach');
    var cx=el('div','max-width:440px;width:100%;max-height:88vh;max-height:88dvh;display:flex;flex-direction:column;background:#0E1A2B;color:#E6EDF7;border:1px solid #2A4366;border-radius:14px;padding:18px 16px 12px;box-shadow:0 12px 40px rgba(0,0,0,.5)');
    cx.appendChild(el('div','flex:none;font-family:\'Barlow Condensed\',Barlow,system-ui,sans-serif;font-size:22px;font-weight:700;color:#F2C230;margin-bottom:2px','Instale o ProCoach no celular'));
    cx.appendChild(el('div','flex:none;font-size:13px;color:#8FA3BF;margin-bottom:10px','Vira um app na tela inicial: abre em tela cheia e joga até sem internet.'));
    var abas=el('div','flex:none;display:flex;gap:6px;margin-bottom:10px');
    var corpo=el('div','flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;font-size:15px;line-height:1.45;padding-right:4px');
    var btns={};
    function mostra(k){
      Object.keys(btns).forEach(function(x){var on=x===k;btns[x].style.background=on?'#F2C230':'transparent';btns[x].style.color=on?'#14201A':'#E6EDF7';btns[x].setAttribute('aria-selected',on?'true':'false')});
      var d=TUT[k];corpo.innerHTML='';var ol=el('ol','margin:0;padding:0 0 0 22px');
      d.passos.forEach(function(p){var li=el('li','margin-bottom:9px');li.innerHTML=p;ol.appendChild(li)});corpo.appendChild(ol);
      if(k==='android'){var bi=el('button','display:'+(pedido?'block':'none')+';width:100%;min-height:44px;margin:4px 0 10px;border:0;border-radius:10px;background:#2E9E5B;color:#fff;font-size:16px;font-weight:700;cursor:pointer','Instalar agora');
        bi.id='pc-inst-agora';bi.onclick=function(){if(!pedido)return;pedido.prompt();var p=pedido;pedido=null;bi.style.display='none';try{p.userChoice.then(function(r){if(r&&r.outcome==='accepted')ls(CH_INST,'1')}).catch(function(){})}catch(e){}};corpo.appendChild(bi)}
      var n=el('div','margin-top:6px;padding:10px 12px;border-radius:10px;background:#13243A;font-size:14px;color:#CFDAEA');n.innerHTML=d.nota;corpo.appendChild(n);
      if(k!=='levar')corpo.appendChild(el('div','margin-top:10px;font-size:13px;color:#8FA3BF','No computador (Chrome ou Edge): use o ícone de instalar na barra de endereço.'));
    }
    ['android','iphone','levar'].forEach(function(k){var b=el('button','flex:1;min-height:38px;border:1px solid #2A4366;border-radius:9px;background:transparent;color:#E6EDF7;font-size:14px;font-weight:700;cursor:pointer',TUT[k].t);
      b.setAttribute('role','tab');b.onclick=function(){mostra(k)};btns[k]=b;abas.appendChild(b)});
    cx.appendChild(abas);cx.appendChild(corpo);
    var ok=el('button','flex:none;display:block;width:100%;min-height:46px;margin-top:12px;border:0;border-radius:10px;background:#F2C230;color:#14201A;font-size:16px;font-weight:700;cursor:pointer','Entendi');
    function fechar(){ls(CH_INST,'1');document.removeEventListener('keydown',tecla,true);fundo.remove();if(depois)depois()}
    function tecla(ev){if(ev.key==='Escape'||ev.key==='Esc'){ev.preventDefault();ev.stopPropagation();fechar()}}
    ok.onclick=fechar;cx.appendChild(ok);fundo.appendChild(cx);document.body.appendChild(fundo);
    document.addEventListener('keydown',tecla,true);
    mostra(aba||(ehIOS?'iphone':'android'));
    try{ok.focus({preventScroll:true})}catch(e){ok.focus()}
  }
  window.procoachComoInstalar=tutorial;
  // botão no menu inicial do jogo (o menu é redesenhado pelo jogo: o observador põe o botão de volta)
  function botaoMenu(){
    var m=document.querySelector('.menu-btns');if(!m||m.querySelector('#pc-inst-menu'))return;
    var b=document.createElement('button');b.className='mbtn';b.id='pc-inst-menu';b.type='button';
    b.textContent=ehApp?'Levar carreira':'Como instalar o app';
    b.onclick=function(ev){ev.stopPropagation();tutorial(ehApp?'levar':null)};
    m.appendChild(b);
  }
  var agendado=false;
  function observar(){try{new MutationObserver(function(){if(agendado)return;agendado=true;requestAnimationFrame(function(){agendado=false;botaoMenu()})}).observe(document.body,{childList:true,subtree:true})}catch(e){}botaoMenu()}

  window.addEventListener('load',function(){
    observar();
    setTimeout(function(){
      buscar().then(function(n){
        if(n&&n.build&&meu&&n.build!==meu){mostrarFaixa();return}
        if(!ehApp&&!ls(CH_INST)){
          // 1ª visita pelo navegador: o tutorial primeiro; quem nunca viu nota de versão não recebe a nota (é novo); quem já viu, recebe depois
          var novo=!ls(CHAVE);if(novo&&n&&n.versao)ls(CHAVE,n.versao);
          tutorial(null,novo?null:function(){popup(n)});return;
        }
        if(ehApp&&ehIOS&&!ls(CH_APP)){ls(CH_APP,'1');tutorial('levar',function(){popup(n)});return}
        popup(n);
      });
    },800);
    document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible')conferir()});
    window.addEventListener('online',conferir);
    setInterval(conferir,300000);
    if('serviceWorker' in navigator && location.protocol!=='file:'){navigator.serviceWorker.register('sw.js').catch(function(){})}
  });
})();
</script>
</body>
</html>
'''

open(os.path.join(aqui, 'index.html'), 'w', encoding='utf-8').write(HEAD + src + TAIL)
print('index.html gerado (build %s, %d bytes). novidades.json atualizado.' % (build, len(HEAD + src + TAIL)))
