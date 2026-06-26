import streamlit.components.v1 as components
import json

def render_pipe_editor(height=550, initial_state=None):
    html = _build_html(initial_state)
    return components.html(html, height=height)

def _build_html(initial_state=None):
    init_json = json.dumps(initial_state or {})
    return f"""<!DOCTYPE html>
<html>
<head>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:100%;height:100%;overflow:hidden;background:#0a0f24;font-family:'Segoe UI',Arial,sans-serif;color:#e0e0e0;}}
#app{{display:flex;width:100%;height:100%}}
#canvas-wrap{{flex:1;position:relative;overflow:hidden;background:#0a0f24}}
#canvas-wrap svg{{width:100%;height:100%;display:block;cursor:grab}}
#toolbar{{position:absolute;top:10px;left:10px;z-index:10;display:flex;gap:5px;flex-wrap:wrap;
  background:rgba(12,16,38,0.82);padding:6px 8px;border-radius:11px;border:1px solid rgba(120,150,255,0.14);
  backdrop-filter:blur(8px);box-shadow:0 6px 22px rgba(0,0,0,0.35)}}
#toolbar button{{background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);color:#cfd8ee;
  padding:6px 12px;border-radius:7px;cursor:pointer;font-size:11.5px;font-weight:600;transition:.16s;white-space:nowrap}}
#toolbar button:hover{{background:rgba(59,111,224,0.28);border-color:#4a7aff;color:#fff;transform:translateY(-1px);box-shadow:0 4px 12px rgba(59,111,224,0.3)}}
#toolbar button.dng:hover{{background:rgba(255,70,90,0.25);border-color:#ff465a;color:#ff8d9b;box-shadow:0 4px 12px rgba(255,70,90,0.25)}}
#legend{{position:absolute;bottom:10px;left:10px;z-index:10;display:flex;gap:12px;
  background:rgba(12,16,38,0.78);padding:6px 12px;border-radius:9px;border:1px solid rgba(120,150,255,0.12);
  backdrop-filter:blur(6px);font-size:10.5px;color:#aeb8d4}}
#legend .lg{{display:flex;align-items:center;gap:5px}}
#legend .dot{{width:11px;height:11px;border-radius:3px;display:inline-block}}
#panel{{width:222px;min-width:222px;background:rgba(12,16,38,0.96);border-left:1px solid rgba(120,150,255,0.1);
  padding:14px;font-size:12px;overflow-y:auto;backdrop-filter:blur(10px)}}
#panel h3{{font-size:11px;font-weight:700;color:#7aa8ff;margin-bottom:10px;text-transform:uppercase;letter-spacing:0.6px;
  display:flex;align-items:center;gap:6px}}
#panel h3:before{{content:'';width:7px;height:7px;border-radius:50%;background:#3b6fe0;box-shadow:0 0 8px #3b6fe0}}
#panel .pr{{display:flex;justify-content:space-between;padding:3px 0;font-size:11px;color:#94a0bd}}
#panel .pr .vl{{color:#e6ecfb;font-weight:600}}
#panel input[type=range]{{width:100%;margin:5px 0;accent-color:#3b6fe0;height:4px;cursor:pointer}}
#panel .rl{{text-align:right;font-size:10px;color:#7aa8ff;font-weight:600;margin-bottom:4px}}
#panel .btn{{width:100%;margin-top:10px;padding:9px;border:none;border-radius:8px;font-weight:700;font-size:12.5px;cursor:pointer;transition:.16s}}
#panel .btn-send{{background:linear-gradient(135deg,#00c864,#00b894);color:#04220f;box-shadow:0 4px 14px rgba(0,200,100,0.3)}}
#panel .btn-send:hover{{filter:brightness(1.08);transform:translateY(-1px);box-shadow:0 6px 18px rgba(0,200,100,0.4)}}
#panel .btn-mini{{background:rgba(255,255,255,0.06);color:#cfd8ee;margin-top:6px;padding:7px;font-size:11px}}
#panel .btn-mini:hover{{background:rgba(59,111,224,0.25)}}
#panel .btn-del{{background:rgba(255,70,90,0.14);color:#ff8d9b;margin-top:6px;padding:7px;font-size:11px}}
#panel .btn-del:hover{{background:rgba(255,70,90,0.3)}}
#panel .statbox{{background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.05);border-radius:9px;padding:9px 11px;margin-top:8px}}
#panel .hint{{color:#6b76a0;font-size:10px;margin-top:6px;line-height:1.5}}
#tooltip{{position:absolute;pointer-events:none;z-index:20;background:rgba(8,12,30,0.92);color:#fff;padding:4px 9px;
  border-radius:6px;font-size:11px;display:none;white-space:nowrap;border:1px solid rgba(120,150,255,0.25);box-shadow:0 4px 14px rgba(0,0,0,0.4)}}
.caption{{font-size:10px;color:#566089;text-align:center;padding:6px;border-top:1px solid rgba(255,255,255,0.05);margin-top:8px}}
.seg{{cursor:pointer}}
.seg:hover{{filter:brightness(1.12)}}
.loopel{{cursor:pointer}}
.loopel:hover{{filter:brightness(1.12)}}
.nodeHandle{{cursor:grab}}
.nodeHandle:active{{cursor:grabbing}}
</style>
</head>
<body>
<div id="app">
  <div id="canvas-wrap">
    <svg id="svg" viewBox="-50 -50 100 100">
      <defs>
        <radialGradient id="bgGrad" cx="50%" cy="40%" r="80%">
          <stop offset="0%" stop-color="#1b2550"/>
          <stop offset="58%" stop-color="#121a3a"/>
          <stop offset="100%" stop-color="#080d20"/>
        </radialGradient>
        <linearGradient id="pipeGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#16305c"/>
          <stop offset="15%" stop-color="#4f8bff"/>
          <stop offset="38%" stop-color="#cfe0ff"/>
          <stop offset="60%" stop-color="#3b6fe0"/>
          <stop offset="100%" stop-color="#0e2147"/>
        </linearGradient>
        <linearGradient id="loopGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#7a3c00"/>
          <stop offset="18%" stop-color="#ffb347"/>
          <stop offset="42%" stop-color="#ffe6c2"/>
          <stop offset="65%" stop-color="#ef8e1c"/>
          <stop offset="100%" stop-color="#5c2e00"/>
        </linearGradient>
        <radialGradient id="hubGrad" cx="38%" cy="32%" r="75%">
          <stop offset="0%" stop-color="#dfe9ff"/>
          <stop offset="55%" stop-color="#6f93d8"/>
          <stop offset="100%" stop-color="#13284e"/>
        </radialGradient>
        <radialGradient id="elbowHub" cx="38%" cy="32%" r="75%">
          <stop offset="0%" stop-color="#d6ffe9"/>
          <stop offset="55%" stop-color="#34c98a"/>
          <stop offset="100%" stop-color="#073d22"/>
        </radialGradient>
        <pattern id="grid" width="6" height="6" patternUnits="userSpaceOnUse">
          <path d="M6 0 H0 V6" fill="none" stroke="rgba(120,150,255,0.06)" stroke-width="0.14"/>
        </pattern>
        <pattern id="gridBig" width="30" height="30" patternUnits="userSpaceOnUse">
          <path d="M30 0 H0 V30" fill="none" stroke="rgba(120,150,255,0.10)" stroke-width="0.2"/>
        </pattern>
        <filter id="soft" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="0.55"/></filter>
      </defs>
      <rect id="bg" x="-600" y="-600" width="1200" height="1200" fill="url(#bgGrad)"/>
      <rect x="-600" y="-600" width="1200" height="1200" fill="url(#grid)" style="pointer-events:none"/>
      <rect x="-600" y="-600" width="1200" height="1200" fill="url(#gridBig)" style="pointer-events:none"/>
      <g id="elements"></g>
    </svg>
    <div id="tooltip"></div>
    <div id="toolbar">
      <button onclick="addPipe()">＋ Pipe</button>
      <button onclick="addElbow()">＋ Elbow (turn)</button>
      <button onclick="addLoop()">＋ Loop</button>
      <button onclick="deleteSelected()" class="dng">✕ Delete</button>
      <button onclick="resetScene()" class="dng">⟳ Reset</button>
    </div>
    <div id="legend">
      <div class="lg"><span class="dot" style="background:linear-gradient(#cfe0ff,#0e2147)"></span>Pipe run</div>
      <div class="lg"><span class="dot" style="background:radial-gradient(#d6ffe9,#073d22)"></span>Elbow joint</div>
      <div class="lg"><span class="dot" style="background:linear-gradient(#ffe6c2,#5c2e00)"></span>Expansion loop</div>
      <div class="lg"><span class="dot" style="background:radial-gradient(#dfe9ff,#13284e)"></span>Drag node</div>
    </div>
  </div>
  <div id="panel">
    <h3>Properties</h3>
    <div id="propContent"><div style="color:#566089;font-size:11px;text-align:center;padding:18px 0">Click a pipe, joint or loop.<br>Drag the round joints to reshape.</div></div>
    <div class="statbox" id="statsContent" style="font-size:10.5px"></div>
    <button class="btn btn-send" id="sendBtn" onclick="sendToStreamlit()">▶ Send to Prediction</button>
    <div class="caption">Drag joints to route · Drag bg to pan · Scroll to zoom</div>
  </div>
</div>

<script>
// ===== connected pipe-router model =====
var FT = 200;            // ft per svg unit
var BEND_THRESH = 12;    // deg, above this an interior joint counts as an elbow
var nodes = [];          // joints: {{id, x, y}}
var loops = [];          // expansion loops attached to a segment: {{id, seg, H, W, side}}
var nextId = 0;
var selected = null;     // {{type:'node'|'seg'|'loop', ref}}

var draggingNode = null;
var isPanning = false;
var panStart = {{}};
var viewOffset = {{x:0, y:0}};
var zoomLevel = 1;

var svg = document.getElementById('svg');
var elGroup = document.getElementById('elements');
var tooltip = document.getElementById('tooltip');
var canvasWrap = document.getElementById('canvas-wrap');
var INIT_DATA = {init_json};

// ---- geometry ----
function dist(a,b) {{ return Math.hypot(b.x-a.x, b.y-a.y); }}
function segLenFt(i) {{ return dist(nodes[i], nodes[i+1]) * FT; }}
function totalFt() {{ var t=0; for (var i=0;i<nodes.length-1;i++) t+=segLenFt(i); return t; }}
function heading(i) {{ return Math.atan2(nodes[i+1].y-nodes[i].y, nodes[i+1].x-nodes[i].x); }}
function lastHeading() {{ return nodes.length>=2 ? heading(nodes.length-2) : 0; }}
function bendAt(i) {{ // interior node i (1..n-2)
  var h1 = Math.atan2(nodes[i].y-nodes[i-1].y, nodes[i].x-nodes[i-1].x);
  var h2 = Math.atan2(nodes[i+1].y-nodes[i].y, nodes[i+1].x-nodes[i].x);
  var d = (h2-h1)*180/Math.PI;
  while (d>180) d-=360; while (d<-180) d+=360;
  return d;
}}
function elbowCount() {{ var c=0; for (var i=1;i<nodes.length-1;i++) if (Math.abs(bendAt(i))>BEND_THRESH) c++; return c; }}

// ---- svg string builders ----
function labelBadge(text, lx, ly, color, deg) {{
  var w = Math.max(9, text.length*1.05);
  return '<g transform="rotate(' + (-deg) + ' ' + lx + ' ' + ly + ')">'
    + '<rect x="' + (lx-w/2) + '" y="' + (ly-1.85) + '" width="' + w + '" height="3.3" rx="1.65" '
    + 'fill="rgba(8,12,30,0.88)" stroke="' + color + '" stroke-width="0.16"/>'
    + '<text x="' + lx + '" y="' + (ly+0.45) + '" fill="' + color + '" font-size="1.7" text-anchor="middle" font-weight="700">' + text + '</text>'
    + '</g>';
}}

function buildSeg(i) {{
  var A=nodes[i], B=nodes[i+1];
  var L=dist(A,B), deg=Math.atan2(B.y-A.y, B.x-A.x)*180/Math.PI, T=3.0;
  var sel = (selected && selected.type==='seg' && selected.ref===i);
  var m = '<g transform="translate('+A.x+' '+A.y+') rotate('+deg+')">';
  m += '<rect x="0" y="'+(-T/2+1.1)+'" width="'+L+'" height="'+T+'" rx="'+(T/2)+'" fill="#000" opacity="0.30" filter="url(#soft)"/>';
  m += '<rect class="seg" data-seg="'+i+'" x="0" y="'+(-T/2)+'" width="'+L+'" height="'+T+'" rx="'+(T/2)+'" fill="url(#pipeGrad)" stroke="'+(sel?'#ffd54a':'#0b1c3a')+'" stroke-width="'+(sel?0.4:0.2)+'"/>';
  m += '<rect x="0.7" y="'+(-T/2+0.42)+'" width="'+(Math.max(0,L-1.4))+'" height="'+(T*0.22)+'" rx="'+(T*0.11)+'" fill="#ffffff" opacity="0.35" style="pointer-events:none"/>';
  m += '<line x1="1" y1="0" x2="'+(L-1)+'" y2="0" stroke="#e6f0ff" stroke-width="0.5" stroke-dasharray="2 3.4" stroke-linecap="round" opacity="0.55" style="pointer-events:none">'
     + '<animate attributeName="stroke-dashoffset" from="0" to="-5.4" dur="0.85s" repeatCount="indefinite"/></line>';
  m += labelBadge(segLenFt(i).toFixed(0)+' ft', L/2, -(T/2)-2.4, '#bcd4ff', deg);
  m += '</g>';
  return m;
}}

function buildLoop(loop) {{
  var s = Math.max(0, Math.min(nodes.length-2, loop.seg));
  var A=nodes[s], B=nodes[s+1];
  var L=dist(A,B); if (L<0.1) return '';
  var deg=Math.atan2(B.y-A.y, B.x-A.x)*180/Math.PI;
  var Mx=(A.x+B.x)/2, My=(A.y+B.y)/2;
  var side = loop.side||-1, T=2.6;
  var ww=Math.min(L*0.8, Math.max(4, Math.min(16, loop.W*0.4)));
  var hh=Math.max(3, Math.min(20, loop.H*0.7));
  var hw=ww/2, top=side*(hh+ww*0.6), hb=side*hh;
  var sel = (selected && selected.type==='loop' && selected.ref===loop.id);
  var d = 'M '+(-hw)+' 0 L '+(-hw)+' '+hb+' Q '+(-hw)+' '+top+' 0 '+top+' Q '+hw+' '+top+' '+hw+' '+hb+' L '+hw+' 0';
  var m = '<g transform="translate('+Mx+' '+My+') rotate('+deg+')">';
  m += '<path d="'+d+'" fill="none" stroke="#000" stroke-width="'+(T+0.5)+'" stroke-linecap="round" stroke-linejoin="round" opacity="0.26" filter="url(#soft)" transform="translate(0 1)"/>';
  m += '<path class="loopel" data-id="'+loop.id+'" d="'+d+'" fill="none" stroke="url(#loopGrad)" stroke-width="'+T+'" stroke-linecap="round" stroke-linejoin="round"/>';
  m += '<path d="'+d+'" fill="none" stroke="'+(sel?'#ffd54a':'#ffffff')+'" stroke-width="'+(sel?0.4:T*0.22)+'" stroke-linecap="round" stroke-linejoin="round" opacity="'+(sel?0.9:0.38)+'" style="pointer-events:none" transform="translate(0 '+(side*-0.5)+')"/>';
  m += labelBadge("H="+loop.H.toFixed(1)+"' W="+loop.W.toFixed(1)+"'", 0, side*(hh+ww*0.6)+side*2.0-(side<0?0:1.0), '#ffce8f', deg);
  m += '</g>';
  return m;
}}

function buildNode(i) {{
  var n=nodes[i];
  var corner = (i>0 && i<nodes.length-1 && Math.abs(bendAt(i))>BEND_THRESH);
  var selNode = (selected && selected.type==='node' && selected.ref===n.id);
  var r = corner ? 2.0 : 1.6;
  var grad = corner ? 'url(#elbowHub)' : 'url(#hubGrad)';
  var ring = selNode ? '#ffd54a' : (corner ? '#2ee08a' : '#9fc0ff');
  var m = '';
  m += '<circle cx="'+n.x+'" cy="'+n.y+'" r="'+(r+0.5)+'" fill="#000" opacity="0.25" filter="url(#soft)"/>';
  m += '<circle cx="'+n.x+'" cy="'+n.y+'" r="'+r+'" fill="'+grad+'" stroke="'+ring+'" stroke-width="'+(selNode?0.45:0.28)+'"/>';
  if (corner) m += labelBadge(Math.abs(bendAt(i)).toFixed(0)+'°', n.x, n.y-r-2.0, '#9bf0c4', 0);
  // drag handle on top
  m += '<circle class="nodeHandle" data-id="'+n.id+'" cx="'+n.x+'" cy="'+n.y+'" r="3.0" fill="transparent" pointer-events="all"/>';
  return m;
}}

function renderAll() {{
  var m='';
  for (var i=0;i<nodes.length-1;i++) m += buildSeg(i);
  loops.forEach(function(lp){{ m += buildLoop(lp); }});
  for (var j=0;j<nodes.length;j++) m += buildNode(j);
  elGroup.innerHTML = m;
  updateStats();
}}

// ---- view transform ----
function updateTransform() {{
  var vbx=-50*zoomLevel+viewOffset.x, vby=-50*zoomLevel+viewOffset.y;
  svg.setAttribute('viewBox', vbx+' '+vby+' '+(100*zoomLevel)+' '+(100*zoomLevel));
}}
function screenToWorld(e) {{
  var vb=svg.viewBox.baseVal, rect=svg.getBoundingClientRect();
  return {{x: vb.x+(e.clientX-rect.left)/rect.width*vb.width,
           y: vb.y+(e.clientY-rect.top)/rect.height*vb.height}};
}}

// ---- selection ----
function selectNode(id) {{ selected={{type:'node', ref:id}}; renderAll(); updatePanel(); }}
function selectSeg(i) {{ selected={{type:'seg', ref:i}}; renderAll(); updatePanel(); }}
function selectLoop(id) {{ selected={{type:'loop', ref:id}}; renderAll(); updatePanel(); }}
function clearSel() {{ selected=null; renderAll(); updatePanel(); }}

// ---- events ----
svg.addEventListener('mousedown', function(e) {{
  var t=e.target;
  if (t.classList && t.classList.contains('nodeHandle')) {{
    draggingNode = parseInt(t.dataset.id); selectNode(draggingNode); e.preventDefault(); return;
  }}
  if (t.id==='bg' || t===svg) {{ isPanning=true; panStart={{x:e.clientX,y:e.clientY}}; svg.style.cursor='grabbing'; }}
}});

svg.addEventListener('click', function(e) {{
  var t=e.target;
  if (t.classList && t.classList.contains('seg')) selectSeg(parseInt(t.dataset.seg));
  else if (t.classList && t.classList.contains('loopel')) selectLoop(parseInt(t.dataset.id));
  else if (t.id==='bg' || t===svg) clearSel();
}});

svg.addEventListener('mousemove', function(e) {{
  if (draggingNode !== null) {{
    var n = nodes.find(function(x){{return x.id===draggingNode}});
    if (n) {{ var w=screenToWorld(e); n.x=w.x; n.y=w.y; renderAll(); updatePanel(); }}
    return;
  }}
  if (isPanning) {{
    var dx=(e.clientX-panStart.x)/svg.getBoundingClientRect().width*100*zoomLevel;
    var dy=(e.clientY-panStart.y)/svg.getBoundingClientRect().height*100*zoomLevel;
    viewOffset.x+=dx; viewOffset.y+=dy; panStart={{x:e.clientX,y:e.clientY}}; updateTransform();
  }}
}});

document.addEventListener('mouseup', function() {{
  draggingNode=null;
  if (isPanning) {{ isPanning=false; svg.style.cursor='grab'; }}
}});

svg.addEventListener('wheel', function(e) {{
  e.preventDefault();
  zoomLevel *= (e.deltaY>0 ? 1.1 : 0.9);
  zoomLevel = Math.max(0.2, Math.min(10, zoomLevel));
  updateTransform();
}}, {{passive:false}});

// ---- toolbar actions ----
function addPipe() {{
  if (nodes.length===0) {{ nodes.push({{id:++nextId,x:-20,y:0}}); }}
  var last=nodes[nodes.length-1], h=lastHeading(), L=20;
  nodes.push({{id:++nextId, x:last.x+Math.cos(h)*L, y:last.y+Math.sin(h)*L}});
  selectNode(nodes[nodes.length-1].id);
}}
function addElbow() {{
  if (nodes.length<2) {{ addPipe(); }}
  var last=nodes[nodes.length-1], h=lastHeading()+Math.PI/2, L=16;
  nodes.push({{id:++nextId, x:last.x+Math.cos(h)*L, y:last.y+Math.sin(h)*L}});
  selectNode(nodes[nodes.length-2].id);  // the new corner
}}
function addLoop() {{
  if (nodes.length<2) return;
  var seg = (selected && selected.type==='seg') ? selected.ref : (nodes.length-2);
  loops.push({{id:++nextId, seg:seg, H:5, W:10, side:-1}});
  selectLoop(loops[loops.length-1].id);
}}
function deleteSelected() {{
  if (!selected) return;
  if (selected.type==='loop') {{
    loops = loops.filter(function(l){{return l.id!==selected.ref}});
  }} else if (selected.type==='node') {{
    if (nodes.length<=2) return;
    var idx = nodes.findIndex(function(n){{return n.id===selected.ref}});
    if (idx>=0) {{ nodes.splice(idx,1); loops=loops.filter(function(l){{return l.seg<nodes.length-1}}); }}
  }} else if (selected.type==='seg') {{
    if (nodes.length<=2) return;
    var i=selected.ref+1; if (i<nodes.length) {{ nodes.splice(i,1); loops=loops.filter(function(l){{return l.seg<nodes.length-1}}); }}
  }}
  clearSel();
}}
function resetScene() {{ defaultScene(); clearSel(); }}

// ---- panel ----
function updatePanel() {{
  var c=document.getElementById('propContent');
  if (!selected) {{ c.innerHTML='<div style="color:#566089;font-size:11px;text-align:center;padding:18px 0">Click a pipe, joint or loop.<br>Drag the round joints to reshape.</div>'; return; }}
  var h='';
  if (selected.type==='seg') {{
    var i=selected.ref;
    h += '<div class="pr"><span>Type</span><span class="vl">🟦 Pipe segment</span></div>';
    h += '<div class="pr"><span>Length</span><span class="vl">'+segLenFt(i).toFixed(0)+' ft</span></div>';
    h += '<input type="range" min="100" max="40000" value="'+segLenFt(i).toFixed(0)+'" step="100" oninput="setSegLen('+i+',this.value)">';
    h += '<div class="rl">'+segLenFt(i).toFixed(0)+' ft</div>';
    h += '<button class="btn btn-mini" onclick="addLoopHere('+i+')">＋ Add loop on this pipe</button>';
    h += '<button class="btn btn-del" onclick="deleteSelected()">✕ Remove next joint</button>';
    h += '<div class="hint">Tip: drag either round joint to bend or stretch this pipe.</div>';
  }} else if (selected.type==='node') {{
    var idx=nodes.findIndex(function(n){{return n.id===selected.ref}});
    var corner=(idx>0 && idx<nodes.length-1 && Math.abs(bendAt(idx))>BEND_THRESH);
    h += '<div class="pr"><span>Type</span><span class="vl">'+(corner?'🟩 Elbow joint':'⚪ Joint')+'</span></div>';
    if (corner) h += '<div class="pr"><span>Bend angle</span><span class="vl">'+Math.abs(bendAt(idx)).toFixed(0)+'°</span></div>';
    h += '<div class="pr"><span>Position</span><span class="vl">'+nodes[idx].x.toFixed(0)+', '+nodes[idx].y.toFixed(0)+'</span></div>';
    h += '<button class="btn btn-del" onclick="deleteSelected()">✕ Delete joint</button>';
    h += '<div class="hint">Drag this joint on the canvas to route the pipe. A bend &gt; '+BEND_THRESH+'° becomes an elbow.</div>';
  }} else {{
    var lp=loops.find(function(l){{return l.id===selected.ref}});
    if (!lp) {{ c.innerHTML=''; return; }}
    h += '<div class="pr"><span>Type</span><span class="vl">🟧 Expansion loop</span></div>';
    h += '<div class="pr"><span>On pipe</span><span class="vl">segment '+(lp.seg+1)+'</span></div>';
    h += '<input type="range" min="1" max="40" value="'+lp.H+'" step="0.5" oninput="setLoopH('+lp.id+',this.value)">';
    h += '<div class="rl">Height H = '+lp.H.toFixed(1)+' ft</div>';
    h += '<input type="range" min="2" max="60" value="'+lp.W+'" step="0.5" oninput="setLoopW('+lp.id+',this.value)">';
    h += '<div class="rl">Width W = '+lp.W.toFixed(1)+' ft</div>';
    h += '<button class="btn btn-mini" onclick="flipLoop('+lp.id+')">⇅ Flip to other side</button>';
    h += '<button class="btn btn-del" onclick="deleteSelected()">✕ Delete loop</button>';
  }}
  c.innerHTML=h;
}}

function updateStats() {{
  var s=document.getElementById('statsContent');
  s.innerHTML='<div class="pr"><span>Total Pipe Length</span><span class="vl">'+totalFt().toFixed(0)+' ft</span></div>'+
    '<div class="pr"><span>Elbows (bends)</span><span class="vl">'+elbowCount()+'</span></div>'+
    '<div class="pr"><span>Expansion Loops</span><span class="vl">'+loops.length+'</span></div>'+
    '<div class="pr"><span>Joints</span><span class="vl">'+nodes.length+'</span></div>';
}}

// ---- slider handlers ----
window.setSegLen = function(i, val) {{
  var A=nodes[i], B=nodes[i+1];
  var L=dist(A,B); if (L<0.01) return;
  var ux=(B.x-A.x)/L, uy=(B.y-A.y)/L;
  var newU=parseFloat(val)/FT;
  var nx=A.x+ux*newU, ny=A.y+uy*newU;
  var ddx=nx-B.x, ddy=ny-B.y;
  for (var k=i+1;k<nodes.length;k++) {{ nodes[k].x+=ddx; nodes[k].y+=ddy; }} // rigidly move the tail
  renderAll(); updatePanel();
}};
window.setLoopH = function(id, val) {{ var l=loops.find(function(x){{return x.id===id}}); if(l){{l.H=parseFloat(val); renderAll(); updatePanel();}} }};
window.setLoopW = function(id, val) {{ var l=loops.find(function(x){{return x.id===id}}); if(l){{l.W=parseFloat(val); renderAll(); updatePanel();}} }};
window.flipLoop = function(id) {{ var l=loops.find(function(x){{return x.id===id}}); if(l){{l.side=-(l.side||-1); renderAll();}} }};
window.addLoopHere = function(i) {{ loops.push({{id:++nextId, seg:i, H:5, W:10, side:-1}}); selectLoop(loops[loops.length-1].id); }};

// ---- streamlit ----
function sendToStreamlit() {{
  var data = {{L_ft: totalFt(), n_el: elbowCount(), n_loops: loops.length,
    elements: {{nodes: nodes.map(function(n){{return {{id:n.id,x:n.x,y:n.y}}}}),
                loops: loops.map(function(l){{return {{id:l.id,seg:l.seg,H:l.H,W:l.W,side:l.side}}}})}} }};
  var btn=document.getElementById('sendBtn');
  btn.textContent='✓ Sent!'; btn.style.filter='brightness(1.15)';
  setTimeout(function(){{btn.textContent='▶ Send to Prediction';btn.style.filter='';}}, 2000);
  if (window.Streamlit) Streamlit.setComponentValue(JSON.stringify(data));
}}

// ---- init ----
function defaultScene() {{
  nextId=0;
  nodes=[{{id:++nextId,x:-32,y:8}}, {{id:++nextId,x:2,y:8}}, {{id:++nextId,x:2,y:-18}}];
  loops=[{{id:++nextId, seg:0, H:5, W:10, side:-1}}];
}}
if (INIT_DATA && INIT_DATA.elements && INIT_DATA.elements.nodes && INIT_DATA.elements.nodes.length>1) {{
  nodes = INIT_DATA.elements.nodes.map(function(n){{return {{id:n.id,x:n.x,y:n.y}}}});
  loops = (INIT_DATA.elements.loops||[]).map(function(l){{return {{id:l.id,seg:l.seg,H:l.H,W:l.W,side:l.side||-1}}}});
  nextId = Math.max.apply(null, nodes.map(function(n){{return n.id}}).concat(loops.map(function(l){{return l.id}})).concat([0]));
}} else {{
  defaultScene();
}}
renderAll(); updatePanel();
if (window.Streamlit) Streamlit.setComponentReady();
</script>
</body>
</html>"""
