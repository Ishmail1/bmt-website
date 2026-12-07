(function(){
  var stage=document.getElementById('rb-stage');
  var panel=document.getElementById('room-builder');
  if(!stage||!panel) return;

  var reduce=false;
  try{ reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches; }catch(e){}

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
  var ADDED=[
    'An empty room, ready to plan.',
    'Added structured cabling under the floor and along the walls.',
    'Added the network rack and Wi-Fi coverage.',
    'Added displays, camera and room audio.'
  ];

  var state={
    step:0,size:1,seats:8,
    camera:true,mount:true,ceilingAudio:true,booking:false,
    screen:2,mic:2,wifi:2,
    displays:true,audio:true,cameras:true,networking:true,hubs:false
  };
  var history=[];
  var prev={};
  var view={w:1000,h:720};
  var labelItems=[];
  var statusText=ADDED[0];

  function snapshot(){ return JSON.stringify(state); }
  function restore(s){ var n=JSON.parse(s); Object.keys(state).forEach(function(k){ if(k in n) state[k]=n[k]; }); }
  function pushHist(){ history.push(snapshot()); if(history.length>40) history.shift(); }
  function cloneState(){ return JSON.parse(snapshot()); }

  function dims(){
    var seats=state.seats;
    if(state.size===0) return {W:7.2,D:6.2,H:3.15,tL:Math.min(4.4,Math.max(2.6,seats*0.48)),tW:1.25};
    if(state.size===1) return {W:10.2,D:8.0,H:3.35,tL:Math.min(7.2,Math.max(4.4,seats*0.52)),tW:1.45};
    return {W:13.0,D:10.0,H:3.5,tL:Math.min(9.4,Math.max(6.2,seats*0.55)),tW:1.65};
  }

  function measureView(){
    var host=stage.querySelector('.rb-svg-host');
    if(!host) return;
    var w=host.clientWidth||800, h=host.clientHeight||560;
    view.h=720;
    view.w=Math.max(760, Math.round(720*(w/Math.max(h,1))));
  }

  function isoRaw(x,y,z,d){
    var ox=d.W/2, oy=d.D/2;
    return [x-ox-(y-oy), (x-ox+(y-oy))*0.5 - z*0.86];
  }
  function fitCam(d){
    var pts=[],i;
    function add(x,y,z){ pts.push(isoRaw(x,y,z,d)); }
    add(0,0,0); add(d.W,0,0); add(d.W,d.D,0); add(0,d.D,0);
    add(0,0,d.H); add(d.W,0,d.H); add(d.W,d.D,d.H); add(0,d.D,d.H);
    add(-0.35,d.D/2,0.9); add(d.W+0.35,d.D/2,0.9);
    add(d.W/2,-0.25,0); add(d.W/2,d.D+0.85,0.9);
    var xs=pts.map(function(p){return p[0];}), ys=pts.map(function(p){return p[1];});
    var minX=Math.min.apply(null,xs), maxX=Math.max.apply(null,xs);
    var minY=Math.min.apply(null,ys), maxY=Math.max.apply(null,ys);
    var narrow=view.w/view.h<1.32;
    var padL=narrow?72:140, padR=narrow?72:150, padT=narrow?36:58, padB=narrow?40:64;
    var s=Math.min((view.w-padL-padR)/Math.max(0.01,maxX-minX), (view.h-padT-padB)/Math.max(0.01,maxY-minY));
    d._cam={
      s:s,
      cx:padL+(view.w-padL-padR)/2 - s*(minX+maxX)/2,
      cy:padT+(view.h-padT-padB)/2 - s*(minY+maxY)/2
    };
  }
  function P(x,y,z,d){
    if(!d._cam) fitCam(d);
    var r=isoRaw(x,y,z,d);
    return [d._cam.cx+d._cam.s*r[0], d._cam.cy+d._cam.s*r[1]];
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
  function circ(c,r, fill, stroke, sw, extra){
    return '<circle cx="'+c[0].toFixed(1)+'" cy="'+c[1].toFixed(1)+'" r="'+r+'" fill="'+(fill||'none')+'" stroke="'+(stroke||'#7EB6FF')+'" stroke-width="'+(sw||1.6)+'" '+(extra||'')+'/>';
  }
  function layer(id, on, html){
    return '<g class="rb-layer'+(on?' is-on':'')+'" data-layer="'+id+'" opacity="'+(on?'1':'0')+'">'+html+'</g>';
  }
  function lerp(a,b,t){ return [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t]; }
  function qpoint(tl,tr,br,bl,u,v){
    return lerp(lerp(tl,tr,u), lerp(bl,br,u), v);
  }

  var labelLayerOn=true;
  function addLabel(anchor, title, always){
    if(!labelLayerOn||!anchor||!title) return;
    labelItems.push({anchor:anchor, title:title, always:!!always});
  }

  function box3(x,y,z,w,dpth,h,d, fill, stroke){
    var A=P(x,y,z,d), B=P(x+w,y,z,d), C=P(x+w,y+dpth,z,d), D=P(x,y+dpth,z,d);
    var A2=P(x,y,z+h,d), B2=P(x+w,y,z+h,d), C2=P(x+w,y+dpth,z+h,d), D2=P(x,y+dpth,z+h,d);
    return poly([A,B,C,D], 'rgba(8,16,36,.45)', stroke,1.2)+
      poly([B,C,C2,B2], fill||'rgba(76,156,255,.16)', stroke,1.4)+
      poly([A,B,B2,A2], fill||'rgba(76,156,255,.10)', stroke,1.4)+
      poly([A2,B2,C2,D2], fill||'rgba(94,192,255,.22)', stroke,1.6);
  }

  function chair(cx,cy,rot,d){
    var fx=0,fy=0;
    if(rot===0) fy=1; else if(rot===2) fy=-1; else if(rot===1) fx=1; else fx=-1;
    var sx=fy, sy=-fx;
    var seat=0.42, back=0.46, h=0.52, z=0.08;
    function Q(lx,ly,lz){ return P(cx+lx*sx+ly*fx, cy+lx*sy+ly*fy, lz, d); }
    var s1=Q(-seat/2,-0.18,z+h*0.45), s2=Q(seat/2,-0.18,z+h*0.45), s3=Q(seat/2,0.2,z+h*0.45), s4=Q(-seat/2,0.2,z+h*0.45);
    var b1=Q(-back/2,-0.18,z+h*0.45), b2=Q(back/2,-0.18,z+h*0.45), b3=Q(back/2,-0.18,z+h), b4=Q(-back/2,-0.18,z+h);
    var foot=Q(0,0,0);
    return circ(foot, 3.2, 'rgba(6,12,28,.55)', 'none', 0)+
      poly([s1,s2,s3,s4],'rgba(110,180,255,.22)','#A6DBFF',1.5)+
      poly([b1,b2,b3,b4],'rgba(80,150,255,.34)','#A6DBFF',1.5)+
      line(foot,Q(0,0,z+h*0.45),'#6AA8E8',1.2);
  }

  function defs(){
    return '<defs>'+
      '<filter id="rb-glow" x="-70%" y="-70%" width="240%" height="240%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'+
      '<filter id="rb-soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>'+
      '<filter id="rb-softer" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="10"/></filter>'+
      '<linearGradient id="rb-wall-r" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#15244A"/><stop offset="100%" stop-color="#0C1733"/></linearGradient>'+
      '<linearGradient id="rb-wall-l" x1="1" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#101C3A"/><stop offset="100%" stop-color="#0A1228"/></linearGradient>'+
      '<radialGradient id="rb-vignette" cx="50%" cy="45%" r="65%"><stop offset="60%" stop-color="#0B1224" stop-opacity="0"/><stop offset="100%" stop-color="#050814" stop-opacity=".55"/></radialGradient>'+
      '<style>'+
      '@keyframes rbflow{to{stroke-dashoffset:-28}}'+
      '@keyframes rbdraw{to{stroke-dashoffset:0}}'+
      '@keyframes rbpulse{0%,100%{opacity:.22;transform:scale(1)}50%{opacity:.7;transform:scale(1.04)}}'+
      '@keyframes rbring{0%{opacity:.55}100%{opacity:.05}}'+
      '.rb-dash{stroke-dasharray:7 6}'+
      '.rb-cable{fill:none;stroke-linecap:round;stroke-linejoin:round}'+
      '.rb-cable.is-draw{animation:rbdraw 1.15s ease forwards}'+
      '.rb-wifi-ring{transform-box:fill-box;transform-origin:center;animation:rbring 2.6s ease-out infinite}'+
      '.rb-fov{animation:rbpulse 3.2s ease-in-out infinite}'+
      '.rb-screen-glow{animation:rbpulse 2.8s ease-in-out infinite}'+
      '@media (prefers-reduced-motion:reduce){'+
      '.rb-cable.is-draw,.rb-dash,.rb-wifi-ring,.rb-fov,.rb-screen-glow{animation:none!important}'+
      '.rb-cable.is-draw{stroke-dashoffset:0}'+
      '}'+
      '</style></defs>';
  }

  function drawRoom(d){
    var html='', i,j;
    var f0=P(0,0,0,d), f1=P(d.W,0,0,d), f2=P(d.W,d.D,0,d), f3=P(0,d.D,0,d);
    var w0=P(0,0,d.H,d), w1=P(d.W,0,d.H,d), w2=P(d.W,d.D,d.H,d), w3=P(0,d.D,d.H,d);
    // depth shadow under the floor
    var sh=function(p){ return [p[0]+10, p[1]+16]; };
    html+=poly([sh(f0),sh(f1),sh(f2),sh(f3)],'rgba(0,0,0,.38)','none',0,'filter="url(#rb-soft)"');
    html+=poly([w0,w1,w2,w3],'rgba(30,55,110,.16)','#3D6CCC',1);
    html+=poly([f0,f1,w1,w0],'url(#rb-wall-r)','#6AA4FF',1.7);
    html+=poly([f0,f3,w3,w0],'url(#rb-wall-l)','#6AA4FF',1.7);
    var tiles='';
    for(i=0;i<d.W;i++){
      for(j=0;j<d.D;j++){
        var a=P(i,j,0,d), b=P(i+1,j,0,d), c=P(i+1,j+1,0,d), e=P(i,j+1,0,d);
        tiles+=poly([a,b,c,e], (i+j)%2===0?'rgba(90,140,255,.09)':'rgba(30,55,110,.14)', 'rgba(130,190,255,.32)', 0.7);
      }
    }
    html+=tiles+poly([f0,f1,f2,f3],'none','#B7E7FF',2.1);
    // window light
    for(j=1;j<d.D-1;j+=2.1){
      var wa=P(0,j,1.0,d), wb=P(0,j+1.4,1.0,d), wc=P(0,j+1.4,2.5,d), we=P(0,j,2.5,d);
      html+=poly([wa,wb,wc,we],'rgba(180,215,255,.16)','#C5E4FF',1.3,'filter="url(#rb-glow)"');
      // shaft onto the floor
      var fa=P(0.15,j+0.2,0.02,d), fb=P(0.15,j+1.2,0.02,d), fc=P(2.2,j+1.2,0.02,d), fd=P(2.2,j+0.2,0.02,d);
      html+=poly([fa,fb,fc,fd],'rgba(160,200,255,.07)','none',0,'filter="url(#rb-soft)"');
    }
    html+=poly([P(d.W-0.2,0,0,d),P(d.W-1.2,0,0,d),P(d.W-1.2,0,2.2,d),P(d.W-0.2,0,2.2,d)],'rgba(14,28,58,.7)','#8FB9FF',1.5);
    // table
    var tx=(d.W-d.tL)/2, ty=(d.D-d.tW)/2, tz=0.74;
    html+=box3(tx,ty,tz,d.tL,d.tW,0.08,d,'rgba(150,200,255,.26)','#D4EEFF');
    var longSides=Math.floor(state.seats/2);
    var leftover=state.seats-longSides*2;
    var startX=tx+0.45, span=Math.max(0.2,d.tL-0.9);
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
    labelLayerOn=state.step>=1;
    var html='';
    var a=P(d.W/2, d.D/2, 0.05, d);
    var b=P(d.W/2, 0.18, 0.05, d);
    var c=P(d.W-0.7, 0.18, 0.05, d);
    var e=P(d.W-0.7, 0.7, 0.05, d);
    var f=P(0.16, d.D/2, 0.05, d);
    var g=P(0.16, 0.18, 0.05, d);
    html+=box3(d.W/2-0.22, d.D/2-0.22, 0.01, 0.44, 0.44, 0.07, d, 'rgba(120,220,255,.7)', '#E8F8FF');
    html+=path('M'+pt(a)+' L'+pt(b)+' L'+pt(c)+' L'+pt(e),'none','#7AF0FF',3.1,'class="rb-cable" data-cable="1"');
    html+=path('M'+pt(a)+' L'+pt(f)+' L'+pt(g),'none','#5EC0FF',2.4,'class="rb-cable" data-cable="2"');
    html+=box3(0.2, 0.02, 0.12, d.W-0.4, 0.1, 0.1, d, 'rgba(76,156,255,.28)', '#8FD0FF');
    html+=path('M'+pt(P(0.3,0.15,d.H-0.15,d))+' L'+pt(P(d.W-0.3,0.15,d.H-0.15,d)),'none','#9DD0FF',2.2,'class="rb-cable" data-cable="3"');
    html+=path('M'+pt(P(0.15,0.3,d.H-0.15,d))+' L'+pt(P(0.15,d.D-0.3,d.H-0.15,d)),'none','#9DD0FF',2.2,'class="rb-cable" data-cable="4"');
    addLabel(a,'Table connection', state.step===1);
    addLabel(P(d.W*0.32,0.2,0.35,d),'Cabling run', state.step===1);
    return html;
  }

  function drawConnectivity(d){
    labelLayerOn=state.step>=2;
    var html='';
    html+=box3(d.W-1.15, 0.25, 0, 0.85, 0.7, 2.1, d, 'rgba(70,140,240,.38)', '#C8E8FF');
    for(var i=0;i<5;i++){
      html+=line(P(d.W-1.12,0.28,0.25+i*0.35,d), P(d.W-1.12,0.9,0.25+i*0.35,d),'#E8F8FF',1.4);
      html+=circ(P(d.W-0.78,0.55,0.32+i*0.35,d), 2.1, i%2? '#7AF0FF':'#5B8CFF', 'none', 0);
    }
    addLabel(P(d.W-0.7,0.6,2.15,d),'Network rack', state.step===2);
    if(state.networking){
      var ap=P(d.W/2, d.D/2, d.H-0.12, d);
      html+=circ(ap, 8, 'rgba(122,240,255,.95)', '#F4FDFF', 1.6, 'filter="url(#rb-glow)"');
      var wifiR=[0.55,1.05,1.55].map(function(v){ return 0.7+state.wifi*0.95+v; });
      wifiR.forEach(function(r,idx){
        var a=P(d.W/2-r, d.D/2, 1.55, d), b=P(d.W/2, d.D/2-r, 1.55, d), c=P(d.W/2+r, d.D/2, 1.55, d), e=P(d.W/2, d.D/2+r, 1.55, d);
        html+=path('M'+pt(a)+' Q'+pt(b)+' '+pt(c)+' Q'+pt(e)+' '+pt(a),'none','#7AF0FF',1.5+idx*0.3,
          'class="rb-wifi-ring" style="animation-delay:'+(idx*0.45)+'s" opacity="'+(0.55-idx*0.1)+'"');
      });
      addLabel(ap,'Wi-Fi access point', state.step===2);
    }
    html+=circ(P(d.W/2,d.D/2,0.12,d), 7, 'rgba(122,240,255,.9)', '#fff', 1.2, 'filter="url(#rb-glow)"');
    return html;
  }

  function drawScreenFace(x,y,z,w,h,d){
    var tl=P(x+0.08,y+0.05,z+h-0.08,d);
    var tr=P(x+w-0.08,y+0.05,z+h-0.08,d);
    var br=P(x+w-0.08,y+0.05,z+0.08,d);
    var bl=P(x+0.08,y+0.05,z+0.08,d);
    var html='';
    // bloom behind the glass
    var grow=function(p,k){ var c=P(x+w/2,y+0.05,z+h/2,d); return [p[0]+(p[0]-c[0])*k, p[1]+(p[1]-c[1])*k]; };
    html+=poly([grow(tl,0.18),grow(tr,0.18),grow(br,0.18),grow(bl,0.18)],'rgba(90,180,255,.22)','none',0,'class="rb-screen-glow" filter="url(#rb-softer)"');
    html+=poly([tl,tr,br,bl],'#0A1630','#D8F0FF',1.2);
    if(state.cameras && state.camera){
      // 2x2 video call
      var pal=['#1B4ED8','#0E8F7A','#C47A1A','#5B3CC7'];
      var n=0;
      for(var r=0;r<2;r++){
        for(var c=0;c<2;c++){
          var u0=0.04+c*0.48, u1=u0+0.44, v0=0.06+r*0.47, v1=v0+0.42;
          var a=qpoint(tl,tr,br,bl,u0,v0), b=qpoint(tl,tr,br,bl,u1,v0), cc=qpoint(tl,tr,br,bl,u1,v1), e=qpoint(tl,tr,br,bl,u0,v1);
          html+=poly([a,b,cc,e], pal[n],'rgba(255,255,255,.18)',0.6);
          var head=qpoint(tl,tr,br,bl,(u0+u1)/2, v0+0.16);
          var rad=Math.max(4, Math.hypot(b[0]-a[0], b[1]-a[1])*0.16);
          html+=circ(head, rad, 'rgba(255,255,255,.88)', 'none', 0);
          var shoulder=qpoint(tl,tr,br,bl,(u0+u1)/2, v0+0.3);
          html+=circ(shoulder, rad*1.6, 'rgba(255,255,255,.22)', 'none', 0);
          n++;
        }
      }
    } else {
      // content / presentation
      html+=poly([qpoint(tl,tr,br,bl,0.1,0.18),qpoint(tl,tr,br,bl,0.9,0.18),qpoint(tl,tr,br,bl,0.9,0.28),qpoint(tl,tr,br,bl,0.1,0.28)],'rgba(255,255,255,.8)','none',0);
      html+=poly([qpoint(tl,tr,br,bl,0.1,0.36),qpoint(tl,tr,br,bl,0.72,0.36),qpoint(tl,tr,br,bl,0.72,0.44),qpoint(tl,tr,br,bl,0.1,0.44)],'rgba(180,210,255,.45)','none',0);
      html+=poly([qpoint(tl,tr,br,bl,0.1,0.5),qpoint(tl,tr,br,bl,0.55,0.5),qpoint(tl,tr,br,bl,0.55,0.58),qpoint(tl,tr,br,bl,0.1,0.58)],'rgba(180,210,255,.28)','none',0);
      html+=poly([qpoint(tl,tr,br,bl,0.12,0.68),qpoint(tl,tr,br,bl,0.4,0.68),qpoint(tl,tr,br,bl,0.4,0.9),qpoint(tl,tr,br,bl,0.12,0.9)],'rgba(91,140,255,.7)','none',0);
      html+=poly([qpoint(tl,tr,br,bl,0.46,0.68),qpoint(tl,tr,br,bl,0.88,0.68),qpoint(tl,tr,br,bl,0.88,0.9),qpoint(tl,tr,br,bl,0.46,0.9)],'rgba(122,240,255,.35)','none',0);
    }
    return {html:html, mid:qpoint(tl,tr,br,bl,0.5,0.5), top:qpoint(tl,tr,br,bl,0.5,0)};
  }

  function drawAV(d){
    labelLayerOn=state.step>=3;
    var html='';
    var two=state.screen>=2;
    var span= two ? (state.screen===3?3.6:3.1) : (state.screen===1?2.2:1.8);
    var h= two?1.2:1.05;
    var z0=state.mount?1.2:0.72;
    var screenMid=null;
    if(state.displays){
      var screens=two? (function(){
        var gap=0.18, each=(span-gap)/2, x0=(d.W-span)/2;
        return [[x0,each],[x0+each+gap,each]];
      })() : [[(d.W-span)/2, span]];
      screens.forEach(function(s){
        var x=s[0], w=s[1], y=0.06;
        html+=box3(x, y, z0, w, 0.08, h, d, 'rgba(12,22,48,.95)', '#E8F4FF');
        var face=drawScreenFace(x,y,z0,w,h,d);
        html+=face.html;
        screenMid=face.mid;
        // light spill on the table
        var tx=(d.W-d.tL)/2, ty=(d.D-d.tW)/2;
        var spill=[P(x, ty+0.1, 0.84, d), P(x+w, ty+0.1, 0.84, d), P(x+w*0.85, ty+d.tW*0.7, 0.84, d), P(x+w*0.15, ty+d.tW*0.7, 0.84, d)];
        html+=poly(spill,'rgba(110,180,255,.10)','none',0,'filter="url(#rb-soft)"');
      });
      addLabel(P(d.W/2, 0.12, z0+h, d),'Displays', true);
      var barW=Math.min(span, 2.4), bx=(d.W-barW)/2;
      html+=box3(bx, 0.05, z0-0.18, barW, 0.1, 0.12, d, 'rgba(180,230,255,.7)', '#F4FDFF');
    }
    if(state.cameras && state.camera && state.displays){
      var camX=d.W/2-0.18, camZ=z0+h+0.02;
      html+=box3(camX, 0.04, camZ, 0.36, 0.18, 0.16, d, 'rgba(230,245,255,.9)', '#fff');
      html+=circ(P(d.W/2, 0.12, camZ+0.08, d), 4.5, '#0B1224', '#7AF0FF', 1.3, 'filter="url(#rb-glow)"');
      // field of view cone toward the table
      var cam=P(d.W/2, 0.2, camZ, d);
      var left=P(d.W/2-2.4, d.D*0.72, 0.9, d);
      var right=P(d.W/2+2.4, d.D*0.72, 0.9, d);
      html+=path('M'+pt(cam)+' L'+pt(left)+' L'+pt(right)+' Z','rgba(122,240,255,.14)','rgba(122,240,255,.45)',1,'class="rb-fov" filter="url(#rb-soft)"');
      addLabel(P(d.W/2, 0.14, camZ+0.22, d),'Conference camera', true);
    }
    if(state.audio && state.ceilingAudio){
      var n=state.mic+1;
      for(var i=0;i<n;i++){
        var t=n===1?0.5:i/(n-1);
        var mx=d.W*0.3+t*d.W*0.4;
        var my=d.D*0.38+(i%2===0?0.12:-0.12);
        var cov=0.7+state.mic*0.25;
        var ca=P(mx-cov,my,1.2,d), cb=P(mx,my-cov,1.2,d), cc=P(mx+cov,my,1.2,d), ce=P(mx,my+cov,1.2,d);
        html+=path('M'+pt(ca)+' Q'+pt(cb)+' '+pt(cc)+' Q'+pt(ce)+' '+pt(ca),'rgba(94,192,255,.10)','rgba(122,240,255,.28)',1,'filter="url(#rb-soft)"');
        html+=circ(P(mx,my,d.H-0.08,d), 6, 'rgba(122,240,255,.9)', '#F4FDFF', 1.3, 'filter="url(#rb-glow)"');
      }
      html+=circ(P(d.W*0.3,d.D*0.22,d.H-0.08,d), 7, 'rgba(76,156,255,.4)', '#A6DBFF', 1.2);
      html+=circ(P(d.W*0.7,d.D*0.22,d.H-0.08,d), 7, 'rgba(76,156,255,.4)', '#A6DBFF', 1.2);
      addLabel(P(d.W*0.3,d.D*0.22,d.H,d),'Ceiling speaker', true);
      addLabel(P(d.W*0.55,d.D*0.4,d.H,d),'Ceiling mic', false);
    }
    if(state.hubs || state.booking){
      html+=box3(0.04, d.D-1.15, 1.15, 0.08, 0.35, 0.5, d, 'rgba(122,240,255,.7)', '#F4FDFF');
      addLabel(P(0.12, d.D-1, 1.7, d),'Booking panel', false);
    }
    if(state.hubs){
      var tx=(d.W-d.tL)/2, ty=(d.D-d.tW)/2;
      html+=box3(tx+d.tL*0.42, ty+d.tW*0.32, 0.84, 0.55, 0.38, 0.04, d, 'rgba(200,230,255,.8)', '#fff');
    }
    return html;
  }

  function leaderLines(placed){
    var html='';
    placed.forEach(function(l){
      var ax=l.anchor[0], ay=l.anchor[1];
      var edgeX=l.side==='right'? l.x : l.x+l.w;
      var midX=l.side==='right'? edgeX-8 : edgeX+8;
      var mid=[midX, l.y];
      html+=path('M'+pt(l.anchor)+' L'+pt([ax+(mid[0]-ax)*0.35, ay])+' L'+pt(mid),'none','rgba(170,210,255,.75)',1.2,'stroke-dasharray="3 3"');
      html+=circ(l.anchor, 3.2, '#7AF0FF', '#F4FDFF', 1, 'filter="url(#rb-glow)"');
    });
    return html;
  }

  function layoutLabels(items){
    var tagH=32, placed=[], i;
    var narrow=view.w/view.h<1.32;
    items.forEach(function(item){
      var aw=Math.max(118, item.title.length*8.2+28);
      var preferRight=item.anchor[0]>view.w*0.5;
      var candidates=[];
      for(var dy=-220; dy<=220; dy+=16){
        [true,false].forEach(function(right){
          var ty=Math.max(24, Math.min(view.h-24, item.anchor[1]+dy));
          var tx=right ? view.w-18-aw : 18;
          var overlap=placed.some(function(p){
            return Math.abs(p.y-ty)<tagH+8 && !(tx+aw<p.x-8 || tx>p.x+p.w+8);
          });
          var dist=Math.hypot((right?tx:tx+aw)-item.anchor[0], ty-item.anchor[1])+(right===preferRight?0:90);
          if(!overlap) candidates.push({x:tx,y:ty,side:right?'right':'left',dist:dist,w:aw});
        });
      }
      candidates.sort(function(a,b){ return a.dist-b.dist; });
      var pick=candidates[0]||{x:preferRight?view.w-18-aw:18,y:Math.max(24,Math.min(view.h-24,item.anchor[1])),w:aw,side:preferRight?'right':'left'};
      placed.push({anchor:item.anchor,title:item.title,always:item.always,x:pick.x,y:pick.y,w:pick.w,side:pick.side});
    });
    return placed;
  }

  function toCss(pt){
    var host=stage.querySelector('.rb-svg-host');
    var hw=host.clientWidth, hh=host.clientHeight;
    var scale=Math.min(hw/view.w, hh/view.h);
    var ox=(hw-view.w*scale)/2, oy=(hh-view.h*scale)/2;
    return [ox+pt[0]*scale, oy+pt[1]*scale, scale];
  }


  function nudgeLabels(){
    var host=stage.querySelector('.rb-svg-host');
    var layer=host && host.querySelector('.rb-labels');
    if(!layer) return;
    var hr=host.getBoundingClientRect();
    var els=[].slice.call(layer.querySelectorAll('.rb-label.is-on'));
    function box(el){
      var r=el.getBoundingClientRect();
      return {el:el,x:r.left-hr.left,y:r.top-hr.top,w:r.width,h:r.height};
    }
    function clamp(b){
      b.x=Math.max(4, Math.min(hr.width-b.w-4, b.x));
      b.y=Math.max(4, Math.min(hr.height-b.h-4, b.y));
      b.el.style.left=b.x+'px';
      b.el.style.top=b.y+'px';
    }
    els.forEach(function(el){ clamp(box(el)); });
    var items=els.map(box).sort(function(a,b){ return a.y-b.y||a.x-b.x; });
    for(var i=0;i<items.length;i++){
      for(var j=0;j<i;j++){
        var a=items[i], b=items[j];
        var hit=!(a.x+a.w<b.x-3 || b.x+b.w<a.x-3 || a.y+a.h<b.y-3 || b.y+b.h<a.y-3);
        if(hit){
          a.y=b.y+b.h+8;
          if(a.y+a.h>hr.height-4){
            a.y=Math.max(4, b.y-a.h-8);
          }
          a.el.style.top=a.y+'px';
          clamp(a);
          items[i]=box(a.el);
        }
      }
    }
  }
  function paintLabels(placed, hiddenPlaced){
    var host=stage.querySelector('.rb-svg-host');
    var layer=host.querySelector('.rb-labels');
    if(!layer){
      layer=document.createElement('div');
      layer.className='rb-labels';
      host.appendChild(layer);
    }
    hiddenPlaced=hiddenPlaced||[];
    var hw=host.clientWidth, hh=host.clientHeight;
    function boxFor(l, atAnchor){
      var origin=atAnchor?l.anchor:[l.x, l.y];
      var css=toCss(origin);
      var scale=css[2];
      var w=Math.max(44, l.w*scale);
      var h=Math.max(28, 28*scale);
      var left=css[0]-(atAnchor?w/2:0);
      var top=css[1]-(atAnchor?h/2:14*scale);
      left=Math.max(4, Math.min(hw-w-4, left));
      top=Math.max(4, Math.min(hh-h-4, top));
      return {left:left,top:top,w:w,h:h};
    }
    var html='';
    hiddenPlaced.forEach(function(l,i){
      var a=toCss(l.anchor);
      var s=a[2], hs=Math.max(44, 36*s);
      var left=Math.max(2, Math.min(hw-hs-2, a[0]-hs/2));
      var top=Math.max(2, Math.min(hh-hs-2, a[1]-hs/2));
      var b=boxFor(l,false);
      html+='<button type="button" class="rb-hotspot" data-tip="h'+i+'" aria-label="'+l.title+'" style="left:'+left+'px;top:'+top+'px;width:'+hs+'px;height:'+hs+'px"></button>';
      html+='<span class="rb-label" id="h'+i+'" style="left:'+b.left+'px;top:'+b.top+'px;min-width:'+b.w+'px">'+l.title+'</span>';
    });
    placed.forEach(function(l,i){
      var b=boxFor(l,false);
      html+='<button type="button" class="rb-label is-on" data-idx="'+i+'" style="left:'+b.left+'px;top:'+b.top+'px;min-width:'+b.w+'px">'+l.title+'</button>';
    });
    layer.innerHTML=html;
    nudgeLabels();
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
  function quoteMessage(){ return 'Room Builder quote request. '+caption(); }

  function describeChange(before){
    if(!before || typeof before.step!=='number') return ADDED[state.step];
    if(state.step>before.step) return ADDED[state.step];
    if(state.step<before.step) return 'Back to '+STEPS[state.step].title.toLowerCase()+'.';
    if(state.size!==before.size) return 'Resized the room to a '+SIZE[state.size]+'.';
    if(state.seats!==before.seats) return 'Updated the table to '+state.seats+' seats.';
    if(state.displays!==before.displays) return state.displays?'Added the wall displays.':'Removed the displays.';
    if(state.camera!==before.camera || state.cameras!==before.cameras) return (state.cameras&&state.camera)?'Added the conference camera.':'Removed the conference camera.';
    if(state.audio!==before.audio || state.ceilingAudio!==before.ceilingAudio) return (state.audio&&state.ceilingAudio)?'Added ceiling audio.':'Removed ceiling audio.';
    if(state.networking!==before.networking) return state.networking?'Added networking.':'Removed networking.';
    if(state.wifi!==before.wifi) return 'Wi-Fi coverage set to '+WIFI[state.wifi]+'.';
    if(state.screen!==before.screen) return 'Screen size set to '+SCREEN[state.screen]+'.';
    if(state.mic!==before.mic) return 'Mic range set to '+MIC[state.mic]+'.';
    if(state.booking!==before.booking || state.hubs!==before.hubs) return (state.booking||state.hubs)?'Added a booking panel.':'Removed the booking panel.';
    if(state.mount!==before.mount) return state.mount?'Displays are wall-mounted.':'Displays are on stands.';
    return statusText;
  }

  function renderCanvas(){
    measureView();
    labelItems=[];
    var d=dims();
    fitCam(d);
    var enteredCabling=!reduce && prev && prev.step===0 && state.step>=1;
    var svg='<svg viewBox="0 0 '+view.w+' '+view.h+'" preserveAspectRatio="xMidYMid meet" role="img" aria-hidden="true">'+
      defs()+
      '<rect width="100%" height="100%" fill="#0B1224"/>'+
      layer('room', true, drawRoom(d))+
      layer('cabling', state.step>=1, drawCabling(d))+
      layer('connectivity', state.step>=2, drawConnectivity(d))+
      layer('av', state.step>=3, drawAV(d))+
      '<rect width="100%" height="100%" fill="url(#rb-vignette)" pointer-events="none"/>';
    var seen={};
    var unique=labelItems.filter(function(l){ if(seen[l.title]) return false; seen[l.title]=1; return true; });
    var visible=unique.filter(function(l){ return l.always; });
    var hidden=unique.filter(function(l){ return !l.always; });
    var placed=layoutLabels(visible);
    var hiddenPlaced=layoutLabels(hidden);
    svg+=leaderLines(placed)+'</svg>';
    d._hiddenPlaced=hiddenPlaced;

    var host=stage.querySelector('.rb-svg-host');
    var live=host.querySelector('.rb-svg');
    if(!live){
      live=document.createElement('div');
      live.className='rb-svg';
      host.insertBefore(live, host.firstChild);
    }
    live.innerHTML=svg;
    paintLabels(placed, d._hiddenPlaced||[]);

    if(state.step>=1){
      var paths=live.querySelectorAll('.rb-cable');
      paths.forEach(function(p,i){
        var len=0;
        try{ len=p.getTotalLength(); }catch(err){ len=420; }
        p.style.strokeDasharray=String(len);
        if(enteredCabling){
          p.style.strokeDashoffset=String(len);
          p.style.animationDelay=(i*0.16)+'s';
          p.classList.add('is-draw');
        } else {
          p.style.strokeDashoffset='0';
        }
      });
    }

    var cap=stage.querySelector('.rb-live-cap');
    if(cap) cap.textContent=caption();
    var status=stage.querySelector('.rb-status');
    if(status) status.textContent=statusText;
  }

  function syncPanel(){
    document.querySelectorAll('.rb-step[data-step]').forEach(function(b){
      var n=parseInt(b.getAttribute('data-step'),10);
      b.classList.toggle('is-on', n===state.step);
      b.classList.toggle('is-done', n<state.step);
      b.setAttribute('aria-current', n===state.step?'step':'false');
    });
    var fill=stage.querySelector('.rb-step-fill');
    if(fill) fill.style.width=((state.step)/(STEPS.length-1)*100)+'%';
    var track=stage.querySelector('.rb-step-track');
    if(track) track.setAttribute('aria-valuenow', String(state.step+1));
    var back=document.getElementById('rb-back');
    var next=document.getElementById('rb-next');
    if(back){ back.disabled=state.step===0; back.setAttribute('aria-disabled', state.step===0?'true':'false'); }
    if(next){ next.disabled=false; next.textContent=state.step===3?'Review setup':'Next'; }
    var blurb=panel.querySelector('[data-rb-blurb]');
    if(blurb) blurb.textContent=STEPS[state.step].blurb;
    var seatsOut=panel.querySelector('[data-out="seats"]');
    var screenOut=panel.querySelector('[data-out="screen"]');
    var micOut=panel.querySelector('[data-out="mic"]');
    var wifiOut=panel.querySelector('[data-out="wifi"]');
    if(seatsOut) seatsOut.textContent=String(state.seats);
    if(screenOut) screenOut.textContent=SCREEN[state.screen];
    if(micOut) micOut.textContent=MIC[state.mic];
    if(wifiOut) wifiOut.textContent=WIFI[state.wifi];
    var seatsEl=panel.querySelector('input[name="rb-seats"]');
    var screenEl=panel.querySelector('input[name="screen"]');
    var micEl=panel.querySelector('input[name="mic"]');
    var wifiEl=panel.querySelector('input[name="wifi"]');
    if(seatsEl) seatsEl.value=state.seats;
    if(screenEl) screenEl.value=state.screen;
    if(micEl) micEl.value=state.mic;
    if(wifiEl) wifiEl.value=state.wifi;
    panel.querySelectorAll('[data-size]').forEach(function(b){
      var on=parseInt(b.getAttribute('data-size'),10)===state.size;
      b.classList.toggle('is-on', on);
      b.setAttribute('aria-checked', on?'true':'false');
    });
    panel.querySelectorAll('.cats button').forEach(function(b){
      var key=b.getAttribute('data-cat-key');
      b.classList.toggle('is-on', !!state[key]);
      b.setAttribute('aria-pressed', state[key]?'true':'false');
    });
    var map={'add-camera':'camera','mount-displays':'mount','ceiling-audio':'ceilingAudio','booking-panel':'booking'};
    Object.keys(map).forEach(function(name){
      var el=panel.querySelector('input[name="'+name+'"]');
      if(el) el.checked=state[map[name]];
    });
    var box=document.getElementById('rb-setup');
    if(box) box.innerHTML=summaryChips().map(function(c){ return '<span class="chip">'+c+'</span>'; }).join('');
    var q=document.getElementById('rb-quote');
    if(q) q.href='/contact/?setup='+encodeURIComponent(quoteMessage())+'#contact-form';
    panel.querySelectorAll('[data-when]').forEach(function(el){
      el.hidden=state.step<parseInt(el.getAttribute('data-when'),10);
    });
  }

  function render(){
    statusText=describeChange(prev);
    syncPanel();
    renderCanvas();
    prev=cloneState();
  }

  function setStep(n, record){
    n=Math.max(0, Math.min(3, n));
    if(n===state.step){ render(); return; }
    if(record) pushHist();
    state.step=n;
    render();
  }

  document.querySelectorAll('.rb-steps [data-step]').forEach(function(b){
    b.addEventListener('click', function(){ setStep(parseInt(b.getAttribute('data-step'),10), true); });
  });
  var back=document.getElementById('rb-back');
  var next=document.getElementById('rb-next');
  back&&back.addEventListener('click', function(){ setStep(state.step-1, true); });
  next&&next.addEventListener('click', function(){
    if(state.step<3) setStep(state.step+1, true);
    else { var q=document.getElementById('rb-quote'); if(q) q.focus(); }
  });

  panel.querySelectorAll('[data-size]').forEach(function(b){
    b.addEventListener('click', function(){
      var v=parseInt(b.getAttribute('data-size'),10);
      if(v===state.size) return;
      pushHist();
      state.size=v;
      render();
    });
  });
  panel.querySelectorAll('.cats button').forEach(function(b){
    b.addEventListener('click', function(){
      var key=b.getAttribute('data-cat-key');
      if(!key) return;
      pushHist();
      state[key]=!state[key];
      if(state[key] && (key==='displays'||key==='audio'||key==='cameras'||key==='hubs') && state.step<3) state.step=3;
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
      if(el.name==='rb-seats') state.seats=v;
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

  function setTip(id, on){
    var tip=id && stage.querySelector('.rb-label#'+id);
    if(tip) tip.classList.toggle('is-on', !!on);
  }
  stage.addEventListener('mouseover', function(e){
    var hs=e.target.closest('.rb-hotspot');
    if(hs) setTip(hs.getAttribute('data-tip'), true);
  });
  stage.addEventListener('mouseout', function(e){
    var hs=e.target.closest('.rb-hotspot');
    if(hs) setTip(hs.getAttribute('data-tip'), false);
  });
  stage.addEventListener('click', function(e){
    var hs=e.target.closest('.rb-hotspot');
    if(!hs){
      stage.querySelectorAll('.rb-label:not(.is-on)').forEach(function(){});
      // click elsewhere hides temporary tips that are not always-on buttons
      stage.querySelectorAll('.rb-label[id]').forEach(function(el){ if(!e.target.closest('.rb-hotspot, .rb-label[id]')) el.classList.remove('is-on'); });
      return;
    }
    e.preventDefault();
    var id=hs.getAttribute('data-tip');
    var tip=stage.querySelector('.rb-label#'+id);
    if(tip) tip.classList.toggle('is-on');
  });

  if(window.ResizeObserver){
    var ro=new ResizeObserver(function(){ renderCanvas(); });
    var host=stage.querySelector('.rb-svg-host');
    if(host) ro.observe(host);
  } else {
    window.addEventListener('resize', function(){ renderCanvas(); });
  }

  prev={};
  render();
})();
