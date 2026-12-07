(function(){
  var stage=document.getElementById('rb-stage');
  var panel=document.getElementById('room-builder');
  if(!stage||!panel) return;

  var STEPS=[
    {id:'empty',num:'01',title:'Empty room',blurb:'Set the size and how many people sit here.'},
    {id:'cabling',num:'02',title:'Cabling',blurb:'The hidden routes that everything else sits on.'},
    {id:'connectivity',num:'03',title:'Connectivity',blurb:'The network, rack and Wi-Fi that keep the room online.'},
    {id:'av',num:'04',title:'Screens & camera',blurb:'Displays, sound and the camera for the call.'}
  ];
  var SCREEN=['55"','65"','2 \u00d7 75"','2 \u00d7 86"'];
  var MIC=['3 m','4.5 m','6 m','8 m'];
  var WIFI=['Desk zone','Meeting zone','Whole room'];
  var SIZE=['Huddle','Meeting room','Boardroom'];

  var state={
    step:0,size:1,seats:8,
    camera:true,mount:true,ceilingAudio:true,booking:false,
    screen:2,mic:2,wifi:2,
    displays:true,audio:true,cameras:true,networking:true,hubs:false
  };
  var history=[];

  function snapshot(){ return JSON.stringify(state); }
  function restore(s){ var n=JSON.parse(s); Object.keys(state).forEach(function(k){ if(k in n) state[k]=n[k]; }); }
  function pushHist(){ history.push(snapshot()); if(history.length>40) history.shift(); }

  function dims(){
    var seats=state.seats;
    if(state.size===0) return {W:7.2,D:6.2,H:3.15,tL:Math.min(4.4,Math.max(2.6,seats*0.48)),tW:1.25};
    if(state.size===1) return {W:10.2,D:8.0,H:3.35,tL:Math.min(7.2,Math.max(4.4,seats*0.52)),tW:1.45};
    return {W:13.0,D:10.0,H:3.5,tL:Math.min(9.4,Math.max(6.2,seats*0.55)),tW:1.65};
  }

  function P(x,y,z,d){
    var fit=11.2/Math.max(d.W,d.D);
    var s=34*fit;
    var ox=d.W/2, oy=d.D/2;
    var cx=500, cy=255;
    return [cx+(x-ox-(y-oy))*s, cy+(x-ox+(y-oy))*s*0.5 - z*s*0.86];
  }
  function pt(a){ return a[0].toFixed(1)+','+a[1].toFixed(1); }
  function pstr(pts){ return pts.map(pt).join(' '); }
  function poly(pts, fill, stroke, sw, extra){
    return '<polygon points="'+pstr(pts)+'" fill="'+(fill||'none')+'" stroke="'+(stroke||'#7EB6FF')+'" stroke-width="'+(sw||1.6)+'" stroke-linejoin="round" stroke-linecap="round" '+(extra||'')+'/>';
  }
  function path(d, fill, stroke, sw, extra){
    return '<path d="'+d+'" fill="'+(fill||'none')+'" stroke="'+(stroke||'#7EB6FF')+'" stroke-width="'+(sw||1.6)+'" stroke-linejoin="round" stroke-linecap="round" '+(extra||'')+'/>';
  }
  function line(a,b, stroke, sw, extra){
    return '<line x1="'+a[0].toFixed(1)+'" y1="'+a[1].toFixed(1)+'" x2="'+b[0].toFixed(1)+'" y2="'+b[1].toFixed(1)+'" stroke="'+(stroke||'#5EC0FF')+'" stroke-width="'+(sw||1.6)+'" stroke-linecap="round" '+(extra||'')+'/>';
  }
  function circ(c,r, fill, stroke, sw){
    return '<circle cx="'+c[0].toFixed(1)+'" cy="'+c[1].toFixed(1)+'" r="'+r+'" fill="'+(fill||'none')+'" stroke="'+(stroke||'#7EB6FF')+'" stroke-width="'+(sw||1.6)+'"/>';
  }
  function text(p, s, extra){
    return '<text x="'+p[0].toFixed(1)+'" y="'+p[1].toFixed(1)+'" '+(extra||'fill="#D6E6FF" font-size="11" font-weight="650" font-family="Inter,system-ui,sans-serif"')+'>'+s+'</text>';
  }
  function label(anchor, title, dx, dy){
    var x=anchor[0]+(dx||18), y=anchor[1]+(dy||-18);
    var w=Math.max(96, title.length*7.1+20);
    return line(anchor,[x,y],'#8FB9FF',1,'stroke-dasharray="2 3" opacity=".8"')+
      '<g class="rb-tag"><rect x="'+(x+2)+'" y="'+(y-13)+'" width="'+w+'" height="22" rx="11" fill="#0E1A36" stroke="#4C7CFF" stroke-width="1.2"/>'+
      text([x+10,y+3], title, 'fill="#E8F1FF" font-size="12" font-weight="650" font-family="Inter,system-ui,sans-serif"')+'</g>';
  }
  function layer(id, on, html){
    return '<g class="rb-layer'+(on?' is-on':'')+'" data-layer="'+id+'" '+(on?'':'opacity="0"')+'>'+html+'</g>';
  }

  function box3(x,y,z,w,dpth,h,d, fill, stroke){
    var A=P(x,y,z,d), B=P(x+w,y,z,d), C=P(x+w,y+dpth,z,d), D=P(x,y+dpth,z,d);
    var A2=P(x,y,z+h,d), B2=P(x+w,y,z+h,d), C2=P(x+w,y+dpth,z+h,d), D2=P(x,y+dpth,z+h,d);
    return poly([A,B,C,D], 'rgba(20,40,80,.35)', stroke,1.2)+
      poly([B,C,C2,B2], fill||'rgba(76,156,255,.16)', stroke,1.4)+
      poly([A,B,B2,A2], fill||'rgba(76,156,255,.10)', stroke,1.4)+
      poly([A2,B2,C2,D2], fill||'rgba(94,192,255,.20)', stroke,1.6);
  }

  function chair(cx,cy,rot,d){
    // rot 0 faces +y, 2 faces -y, 1 faces +x, 3 faces -x
    var fx=0,fy=0;
    if(rot===0) fy=1; else if(rot===2) fy=-1; else if(rot===1) fx=1; else fx=-1;
    var sx=fy, sy=-fx;
    var seat=0.42, back=0.46, h=0.52, z=0.08;
    function Q(lx,ly,lz){ return P(cx+lx*sx+ly*fx, cy+lx*sy+ly*fy, lz, d); }
    var s1=Q(-seat/2,-0.18,z+h*0.45), s2=Q(seat/2,-0.18,z+h*0.45), s3=Q(seat/2,0.2,z+h*0.45), s4=Q(-seat/2,0.2,z+h*0.45);
    var b1=Q(-back/2,-0.18,z+h*0.45), b2=Q(back/2,-0.18,z+h*0.45), b3=Q(back/2,-0.18,z+h), b4=Q(-back/2,-0.18,z+h);
    return poly([s1,s2,s3,s4],'rgba(94,192,255,.18)','#8FD0FF',1.4)+
      poly([b1,b2,b3,b4],'rgba(76,156,255,.28)','#8FD0FF',1.4)+
      line(Q(0,0,0),Q(0,0,z+h*0.45),'#6AA8E8',1.2);
  }

  function drawRoom(d){
    var html='', i,j;
    // floor tiles
    var tiles='';
    for(i=0;i<d.W;i++){
      for(j=0;j<d.D;j++){
        var a=P(i,j,0,d), b=P(i+1,j,0,d), c=P(i+1,j+1,0,d), e=P(i,j+1,0,d);
        var alt=(i+j)%2===0;
        tiles+=poly([a,b,c,e], alt?'rgba(76,124,255,.07)':'rgba(40,70,130,.10)', 'rgba(94,192,255,.28)', 0.8);
      }
    }
    var f0=P(0,0,0,d), f1=P(d.W,0,0,d), f2=P(d.W,d.D,0,d), f3=P(0,d.D,0,d);
    var w0=P(0,0,d.H,d), w1=P(d.W,0,d.H,d), w2=P(d.W,d.D,d.H,d), w3=P(0,d.D,d.H,d);
    // right wall (y=0)
    var right=poly([f0,f1,w1,w0],'rgba(18,34,70,.92)','#5B8CFF',1.8);
    // left wall (x=0)
    var left=poly([f0,f3,w3,w0],'rgba(14,28,58,.96)','#5B8CFF',1.8);
    // windows on left wall
    var wins='';
    for(j=1;j<d.D-1;j+=2.1){
      var a=P(0,j,1.0,d), b=P(0,j+1.4,1.0,d), c=P(0,j+1.4,2.5,d), e=P(0,j,2.5,d);
      wins+=poly([a,b,c,e],'rgba(160,200,255,.12)','#9DD0FF',1.3);
    }
    // door on right wall
    var door=poly([P(d.W-0.2,0,0,d),P(d.W-1.2,0,0,d),P(d.W-1.2,0,2.2,d),P(d.W-0.2,0,2.2,d)],'rgba(20,40,80,.5)','#7EB6FF',1.4);
    // ceiling hint
    var ceil=poly([w0,w1,w2,w3],'rgba(30,55,110,.18)','#3D6CCC',1);
    html+=ceil+right+left+tiles+poly([f0,f1,f2,f3],'none','#8FD0FF',2)+wins+door;
    // table
    var tx=(d.W-d.tL)/2, ty=(d.D-d.tW)/2, tz=0.74;
    html+=box3(tx,ty,tz,d.tL,d.tW,0.08,d,'rgba(120,190,255,.22)','#B7E1FF');
    // chairs
    var longSides=Math.floor(state.seats/2);
    var leftover=state.seats-longSides*2;
    var startX=tx+0.45, span=d.tL-0.9;
    for(i=0;i<longSides;i++){
      var t=(longSides===1)?0.5:i/(longSides-1);
      var x=startX+t*span;
      html+=chair(x, ty-0.55, 0, d);
      html+=chair(x, ty+d.tW+0.55, 2, d);
    }
    if(leftover>0) html+=chair(tx-0.55, ty+d.tW/2, 1, d);
    if(leftover>1) html+=chair(tx+d.tL+0.55, ty+d.tW/2, 3, d);
    return html;
  }

  function drawCabling(d){
    var html='', dash='stroke-dasharray="6 5" class="rb-dash"';
    var tx=(d.W-d.tL)/2, ty=(d.D-d.tW)/2;
    var box=P(d.W/2, d.D/2, 0.02, d);
    // floor box under table
    html+=box3(d.W/2-0.22, d.D/2-0.22, 0.01, 0.44, 0.44, 0.06, d, 'rgba(94,192,255,.45)', '#9DD0FF');
    html+=label(box,'Table connection', 24, 28);
    // runs to rack corner and walls
    var rack=P(d.W-0.7, 0.7, 0, d);
    var wallLeft=P(0.05, d.D/2, 0.05, d);
    var wallBack=P(d.W/2, 0.05, 0.05, d);
    html+=line(P(d.W/2,d.D/2,0.04,d), P(d.W/2,0.15,0.04,d),'#5EC0FF',2,dash);
    html+=line(P(d.W/2,0.15,0.04,d), P(d.W-0.7,0.15,0.04,d),'#5EC0FF',2,dash);
    html+=line(P(d.W-0.7,0.15,0.04,d), P(d.W-0.7,0.7,0.04,d),'#5EC0FF',2,dash);
    html+=line(P(d.W/2,d.D/2,0.04,d), P(0.15,d.D/2,0.04,d),'#4C9FFF',1.8,dash);
    html+=line(P(0.15,d.D/2,0.04,d), P(0.15,0.15,0.04,d),'#4C9FFF',1.8,dash);
    // trunking along y=0 skirting
    html+=box3(0.2, 0.02, 0.12, d.W-0.4, 0.1, 0.1, d, 'rgba(76,156,255,.25)', '#6AA8E8');
    html+=label(P(d.W*0.28,0.15,0.3,d),'Cabling run', -20, -26);
    // ceiling tray
    html+=line(P(0.3,0.15,d.H-0.15,d), P(d.W-0.3,0.15,d.H-0.15,d),'#7EB6FF',2,'stroke-dasharray="4 4"');
    html+=line(P(0.15,0.3,d.H-0.15,d), P(0.15,d.D-0.3,d.H-0.15,d),'#7EB6FF',2,'stroke-dasharray="4 4"');
    return html;
  }

  function drawConnectivity(d){
    var html='';
    // rack
    html+=box3(d.W-1.15, 0.25, 0, 0.85, 0.7, 2.1, d, 'rgba(60,120,220,.3)', '#8FD0FF');
    for(var i=0;i<5;i++){
      html+=line(P(d.W-1.12,0.28,0.25+i*0.35,d), P(d.W-1.12,0.9,0.25+i*0.35,d),'#B7E1FF',1.2);
    }
    html+=label(P(d.W-0.7,0.6,2.15,d),'Network rack', 16, -10);
    if(state.networking){
      // AP hanging from ceiling
      var ap=P(d.W/2, d.D/2, d.H-0.15, d);
      html+=circ(ap, 7, 'rgba(94,192,255,.9)', '#E8F1FF', 1.5);
      var wifiR=[0.35,0.7,1].map(function(v){ return 0.9+state.wifi*0.85+v; });
      wifiR.forEach(function(r,idx){
        var a=P(d.W/2-r, d.D/2, 1.6, d), b=P(d.W/2, d.D/2-r, 1.6, d), c=P(d.W/2+r, d.D/2, 1.6, d), e=P(d.W/2, d.D/2+r, 1.6, d);
        html+=path('M'+pt(a)+' Q'+pt(b)+' '+pt(c)+' Q'+pt(e)+' '+pt(a),'none','#5EC0FF',1.2+(idx===2?0.6:0),'opacity="'+(0.28+idx*0.18)+'"');
      });
      html+=label(ap,'Wi-Fi access point', 22, -16);
    }
    // glowing floor box
    html+=circ(P(d.W/2,d.D/2,0.1,d), 6, 'rgba(120,220,255,.8)', '#fff', 1);
    return html;
  }

  function drawAV(d){
    var html='';
    var two=state.screen>=2;
    var span= two ? (state.screen===3?3.6:3.1) : (state.screen===1?2.2:1.8);
    var h= two?1.15:1.0;
    var z0=1.15;
    var screens=[];
    if(state.displays){
      if(two){
        var gap=0.18;
        var each=(span-gap)/2;
        var x0=(d.W-span)/2;
        screens=[[x0,each],[x0+each+gap,each]];
      } else {
        screens=[[(d.W-span)/2, span]];
      }
      screens.forEach(function(s){
        var x=s[0], w=s[1], y=0.06;
        var mountZ=state.mount?z0:0.7;
        html+=box3(x, y, mountZ, w, 0.08, h, d, 'rgba(30,60,140,.85)', '#C8E4FF');
        html+=poly([P(x+0.08,y+0.04,mountZ+0.08,d),P(x+w-0.08,y+0.04,mountZ+0.08,d),P(x+w-0.08,y+0.04,mountZ+h-0.08,d),P(x+0.08,y+0.04,mountZ+h-0.08,d)],'rgba(20,40,90,.9)','#9DD0FF',1);
        // people silhouettes on the call
        var mid=P(x+w/2, y+0.05, mountZ+h*0.45, d);
        html+=circ([mid[0], mid[1]-6], 4, 'rgba(180,210,255,.45)', 'none', 0);
      });
      html+=label(P(d.W/2, 0.1, z0+h, d),'Displays', 20, -12);
      // video bar under the screens
      var barW=Math.min(span, 2.4), bx=(d.W-barW)/2;
      html+=box3(bx, 0.05, z0-0.18, barW, 0.1, 0.12, d, 'rgba(94,192,255,.55)', '#E8F1FF');
    }
    if(state.cameras && state.camera && state.displays){
      var camX=d.W/2-0.16;
      var camZ=(state.mount?z0:0.7)+h+0.02;
      html+=box3(camX, 0.04, camZ, 0.32, 0.16, 0.16, d, 'rgba(200,230,255,.7)', '#fff');
      html+=label(P(d.W/2, 0.12, camZ+0.2, d),'Conference camera', 28, -8);
    }
    if(state.audio && state.ceilingAudio){
      var n=state.mic+1;
      for(var i=0;i<n;i++){
        var t=n===1?0.5:i/(n-1);
        var mx=d.W*0.28+t*d.W*0.44;
        var my=d.D*0.35+(i%2===0?0.15:-0.15);
        html+=circ(P(mx,my,d.H-0.08,d), 5, 'rgba(94,192,255,.85)', '#E8F1FF', 1.3);
        if(i===0) html+=label(P(mx,my,d.H,d),'Ceiling mic', -90, -10);
        if(i===Math.min(1,n-1) && n>1) html+=label(P(d.W*0.7,d.D*0.3,d.H,d),'Ceiling speaker', 16, -14);
      }
      // speakers slightly larger at corners of table
      html+=circ(P(d.W*0.3,d.D*0.22,d.H-0.08,d), 6, 'rgba(76,156,255,.35)', '#8FD0FF', 1.2);
      html+=circ(P(d.W*0.7,d.D*0.22,d.H-0.08,d), 6, 'rgba(76,156,255,.35)', '#8FD0FF', 1.2);
    }
    if(state.hubs || state.booking){
      html+=box3(0.04, d.D-1.15, 1.15, 0.08, 0.35, 0.5, d, 'rgba(94,192,255,.6)', '#E8F1FF');
      html+=label(P(0.1, d.D-1, 1.7, d),'Booking panel', -110, -8);
    }
    if(state.hubs){
      var tx=(d.W-d.tL)/2, ty=(d.D-d.tW)/2;
      html+=box3(tx+d.tL*0.42, ty+d.tW*0.32, 0.84, 0.55, 0.38, 0.04, d, 'rgba(180,220,255,.7)', '#fff');
    }
    return html;
  }

  function renderCanvas(){
    var d=dims();
    var room=drawRoom(d);
    var cab=drawCabling(d);
    var con=drawConnectivity(d);
    var av=drawAV(d);
    var svg='<svg viewBox="0 0 1000 720" preserveAspectRatio="xMidYMid meet" role="img" aria-hidden="true">'+
      '<defs><style>.rb-dash{stroke-dashoffset:0;animation:rbflow 1.6s linear infinite}@keyframes rbflow{to{stroke-dashoffset:-22}}</style></defs>'+
      layer('room', true, room)+
      layer('cabling', state.step>=1, cab)+
      layer('connectivity', state.step>=2, con)+
      layer('av', state.step>=3, av)+
      '</svg>';
    var live=stage.querySelector('.rb-svg');
    if(!live){
      live=document.createElement('div');
      live.className='rb-svg';
      stage.querySelector('.rb-svg-host').appendChild(live);
    }
    live.innerHTML=svg;
    var cap=stage.querySelector('.rb-live-cap');
    if(cap) cap.textContent=caption();
  }

  function caption(){
    return SIZE[state.size]+' for '+state.seats+' seats. '+STEPS[state.step].title+'. '+summaryChips().join(', ')+'.';
  }

  function summaryChips(){
    var chips=[];
    chips.push(SIZE[state.size]);
    chips.push(state.seats+' seats');
    if(state.step>=1) chips.push('Structured cabling');
    if(state.step>=2 && state.networking){ chips.push('Network rack'); chips.push(WIFI[state.wifi]+' Wi-Fi'); }
    if(state.step>=3){
      if(state.displays) chips.push(SCREEN[state.screen]+' displays');
      if(state.cameras && state.camera) chips.push('Conference camera');
      if(state.audio && state.ceilingAudio) chips.push('Ceiling audio \u00b7 '+MIC[state.mic]);
      if(state.booking || state.hubs) chips.push('Booking panel');
    }
    return chips;
  }

  function quoteMessage(){
    return 'Room Builder quote request. '+caption();
  }

  function syncPanel(){
    document.querySelectorAll('.rb-step[data-step]').forEach(function(b){
      var n=parseInt(b.getAttribute('data-step'),10);
      b.classList.toggle('is-on', n===state.step);
      b.setAttribute('aria-current', n===state.step?'step':'false');
    });
    var back=document.getElementById('rb-back');
    var next=document.getElementById('rb-next');
    if(back){ back.disabled=state.step===0; back.setAttribute('aria-disabled', state.step===0?'true':'false'); }
    if(next){
      next.disabled=false;
      next.textContent=state.step===3?'Review setup':'Next';
    }
    var blurb=panel.querySelector('[data-rb-blurb]');
    if(blurb) blurb.textContent=STEPS[state.step].blurb;
    var sizeOut=panel.querySelector('[data-out="size"]');
    var seatsOut=panel.querySelector('[data-out="seats"]');
    var screenOut=panel.querySelector('[data-out="screen"]');
    var micOut=panel.querySelector('[data-out="mic"]');
    var wifiOut=panel.querySelector('[data-out="wifi"]');
    if(sizeOut) sizeOut.textContent=SIZE[state.size];
    if(seatsOut) seatsOut.textContent=String(state.seats);
    if(screenOut) screenOut.textContent=SCREEN[state.screen];
    if(micOut) micOut.textContent=MIC[state.mic];
    if(wifiOut) wifiOut.textContent=WIFI[state.wifi];
    var sizeEl=panel.querySelector('input[name="rb-size"]');
    var seatsEl=panel.querySelector('input[name="rb-seats"]');
    var screenEl=panel.querySelector('input[name="screen"]');
    var micEl=panel.querySelector('input[name="mic"]');
    var wifiEl=panel.querySelector('input[name="wifi"]');
    if(sizeEl) sizeEl.value=state.size;
    if(seatsEl) seatsEl.value=state.seats;
    if(screenEl) screenEl.value=state.screen;
    if(micEl) micEl.value=state.mic;
    if(wifiEl) wifiEl.value=state.wifi;
    panel.querySelectorAll('.cats button').forEach(function(b){
      var key=b.getAttribute('data-cat-key');
      b.classList.toggle('is-on', !!state[key]);
      b.setAttribute('aria-pressed', state[key]?'true':'false');
    });
    var map={
      'add-camera':'camera',
      'mount-displays':'mount',
      'ceiling-audio':'ceilingAudio',
      'booking-panel':'booking'
    };
    Object.keys(map).forEach(function(name){
      var el=panel.querySelector('input[name="'+name+'"]');
      if(el) el.checked=state[map[name]];
    });
    var box=document.getElementById('rb-setup');
    if(box) box.innerHTML=summaryChips().map(function(c){ return '<span class="chip">'+c+'</span>'; }).join('');
    var q=document.getElementById('rb-quote');
    if(q) q.href='/contact/?setup='+encodeURIComponent(quoteMessage())+'#contact-form';
    // progressive disclosure of later controls
    panel.querySelectorAll('[data-when]').forEach(function(el){
      var need=parseInt(el.getAttribute('data-when'),10);
      el.hidden=state.step<need;
    });
  }

  function render(){ syncPanel(); renderCanvas(); }

  function setStep(n, record){
    n=Math.max(0, Math.min(3, n));
    if(n===state.step) { render(); return; }
    if(record) pushHist();
    state.step=n;
    render();
    var on=panel.querySelector('.rb-step.is-on, [data-step].is-on');
    if(on && document.activeElement && document.activeElement.hasAttribute('data-step')) on.focus();
  }

  // events
  document.querySelectorAll('[data-rb-step], [data-step].rb-step, .rb-steps [data-step]').forEach(function(b){
    b.addEventListener('click', function(){ setStep(parseInt(b.getAttribute('data-step'),10), true); });
  });
  var back=document.getElementById('rb-back');
  var next=document.getElementById('rb-next');
  back&&back.addEventListener('click', function(){ setStep(state.step-1, true); });
  next&&next.addEventListener('click', function(){
    if(state.step<3) setStep(state.step+1, true);
    else {
      var q=document.getElementById('rb-quote');
      if(q) q.focus();
    }
  });

  panel.querySelectorAll('.cats button').forEach(function(b){
    b.addEventListener('click', function(){
      var key=b.getAttribute('data-cat-key');
      if(!key) return;
      pushHist();
      state[key]=!state[key];
      if(state[key] && key==='displays' && state.step<3) state.step=3;
      if(state[key] && (key==='audio'||key==='cameras'||key==='hubs') && state.step<3) state.step=3;
      if(state[key] && key==='networking' && state.step<2) state.step=2;
      render();
    });
  });
  panel.querySelectorAll('.toggles input').forEach(function(el){
    el.addEventListener('change', function(){
      pushHist();
      var map={'add-camera':'camera','mount-displays':'mount','ceiling-audio':'ceilingAudio','booking-panel':'booking'};
      if(map[el.name]) state[map[el.name]]=el.checked;
      if((el.name==='add-camera'||el.name==='mount-displays'||el.name==='ceiling-audio'||el.name==='booking-panel') && state.step<3) state.step=3;
      if(el.name==='booking-panel' && el.checked) state.hubs=true;
      render();
    });
  });
  panel.querySelectorAll('.slider input').forEach(function(el){
    el.addEventListener('input', function(){
      pushHist();
      var v=parseInt(el.value,10);
      if(el.name==='rb-size') state.size=v;
      else if(el.name==='rb-seats') state.seats=v;
      else if(el.name==='screen'){ state.screen=v; if(state.step<3) state.step=3; }
      else if(el.name==='mic'){ state.mic=v; if(state.step<3) state.step=3; }
      else if(el.name==='wifi'){ state.wifi=v; if(state.step<2) state.step=2; }
      render();
    });
  });
  var reset=panel.querySelector('[data-rb="reset"]');
  reset&&reset.addEventListener('click', function(){
    pushHist();
    state.step=0; state.size=1; state.seats=8;
    state.camera=true; state.mount=true; state.ceilingAudio=true; state.booking=false;
    state.screen=2; state.mic=2; state.wifi=2;
    state.displays=true; state.audio=true; state.cameras=true; state.networking=true; state.hubs=false;
    render();
  });
  var undo=panel.querySelector('[data-rb="undo"]');
  undo&&undo.addEventListener('click', function(){
    if(!history.length) return;
    restore(history.pop());
    render();
  });

  document.addEventListener('keydown', function(e){
    if(!stage.closest('.rb-page')) return;
    var tag=(e.target&&e.target.tagName||'').toLowerCase();
    if(tag==='input'||tag==='textarea'||tag==='select') return;
    if(e.key==='ArrowRight'){ e.preventDefault(); setStep(state.step+1, true); }
    if(e.key==='ArrowLeft'){ e.preventDefault(); setStep(state.step-1, true); }
  });

  render();
})();
