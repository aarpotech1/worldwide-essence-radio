// Renders video/great-radio.mp4 (10 s, 1280x720, silent). Run: node video/render.js
const {spawn} = require("child_process");
const fs = require("fs"), path = require("path"), os = require("os");
const sleep = ms => new Promise(r => setTimeout(r, ms));
const FPS = 30, SECONDS = 10;
const OUT = path.join(__dirname, "great-radio.mp4");

// runs inside the browser
function scene() {
  const c = document.createElement("canvas");
  c.width = 1280; c.height = 720;
  document.body.appendChild(c);
  const g = c.getContext("2d");
  const clamp = v => Math.max(0, Math.min(1, v));
  const ease = v => { v = clamp(v); return v < .5 ? 4*v*v*v : 1 - Math.pow(-2*v + 2, 3) / 2; };
  const BG = "#121017", CARD = "#1e1a26", CREAM = "#f6ead2", INK = "#1d1724",
        ORANGE = "#ff7a45", WHITE = "#f8f3ee", MUTED = "#a298ad";
  const FM = [[90.5,"WKAR"],[92.1,"Stacks 92.1"],[92.9,"Cruisin\u2019 92.9"],[101.7,"Mike FM"],[105.3,"WORK-LP"],[106.1,"Q106"]];

  function box(x, y, w, h, r, fill) { g.fillStyle = fill; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); }
  function text(s, x, y, size, color, weight = 700, align = "center") {
    g.fillStyle = color; g.textAlign = align; g.textBaseline = "middle";
    g.font = `${weight} ${size}px system-ui, sans-serif`; g.fillText(s, x, y);
  }
  function waves(x, y, s, t) {
    box(x - s/2, y - s/2, s, s, s*.28, ORANGE);
    g.strokeStyle = INK; g.lineWidth = s*.065; g.lineCap = "round";
    [.2, .36].forEach((r, i) => {
      g.globalAlpha *= 1;
      const p = 1 + .05 * Math.sin(t*5 - i);
      [0, Math.PI].forEach(a => { g.beginPath(); g.arc(x, y, s*r*p, a - .75, a + .75); g.stroke(); });
    });
    g.fillStyle = INK; g.beginPath(); g.arc(x, y, s*.09, 0, 7); g.fill();
  }
  // the micro radio, drawn 380 x 600 around (0,0)
  function radio(st) {
    const {t, band, freq, name, status, playing, press} = st;
    box(-190, -300, 380, 600, 30, CARD);
    text(`${freq} ${band}`, 0, -250, 40, WHITE, 800);
    text(name, 0, -207, 25, WHITE);
    text(status, 0, -174, 17, MUTED, 500);
    box(-164, -150, 328, 70, 14, CREAM);
    const min = band === "AM" ? 540 : 88, max = band === "AM" ? 1700 : 108;
    g.strokeStyle = INK; g.lineWidth = 2;
    for (let i = 0; i <= 30; i++) {
      const x = -150 + i*10;
      g.beginPath(); g.moveTo(x, -80); g.lineTo(x, i % 5 ? -93 : -101); g.stroke();
    }
    (band === "AM" ? [600,800,1000,1200,1400,1600] : [90,94,98,102,106]).forEach(f =>
      text(String(f), -150 + (f-min)/(max-min)*300, -132, 14, INK));
    const nx = -150 + (st.needle - min)/(max - min)*300;
    box(nx - 3, -145, 6, 60, 3, "#b83d0b");
    [["AM", -164], ["FM", -52], ["Scan", 60]].forEach(([l, x]) => {
      const on = l === band, hit = l === press;
      box(x, -60, 104, 56, 12, hit ? ORANGE : on ? CREAM : "#2b2537");
      text(l, x + 52, -32, 21, on || hit ? INK : WHITE);
    });
    box(-164, 14, 328, 110, 12, BG);
    for (let i = 0; i < 24; i++) {
      const v = playing ? .25 + .65*Math.abs(Math.sin(t*4.1 + i*.63) * Math.cos(t*2.3 + i*.29)) * (1 - i/55) : .02;
      box(-158 + i*13.3, 118 - v*96, 10, v*96, 2, "#ff8a5b");
    }
    box(-164, 142, 328, 62, 12, ORANGE);
    text(playing ? "Stop" : "Play", 0, 173, 23, INK);
    box(-164, 245, 328, 8, 4, "#3a3347"); box(-164, 245, 262, 8, 4, ORANGE);
    g.fillStyle = ORANGE; g.beginPath(); g.arc(98, 249, 13, 0, 7); g.fill();
  }
  function fade(t, a, b) { return Math.min(ease((t - a)/.3), ease((b - t)/.3)); }

  function state(t) {
    const st = {t, band:"FM", freq:90.5, name:"WKAR", needle:90.5, status:"Ready.", playing:false, press:null};
    if (t >= 2) { st.playing = true; st.status = "Live"; }
    // dial sweep across the band and back
    if (t >= 2.1 && t < 3.9) {
      const k = t < 3 ? ease((t-2.1)/.9) : 1 - ease((t-3)/.9);
      st.needle = 90.5 + k*15.6;
      const s = FM.reduce((a, b) => Math.abs(b[0]-st.needle) < Math.abs(a[0]-st.needle) ? b : a);
      st.freq = s[0]; st.name = s[1]; st.status = "Tuning\u2026";
    }
    // scan through FM: five steps
    if (t >= 4.1 && t < 6.7) {
      const idx = Math.min(5, Math.floor((t - 4.1)/.5) + 1), local = t - 4.1 - (idx - 1)*.5;
      st.freq = FM[idx][0]; st.name = FM[idx][1];
      st.needle = FM[idx-1][0] + (FM[idx][0] - FM[idx-1][0])*ease(local/.25);
      st.press = local < .18 ? "Scan" : null;
    }
    if (t >= 6.7) { st.band = "AM"; st.freq = 870; st.name = "WKAR NewsTalk"; st.needle = 870; st.press = t < 6.95 ? "AM" : null; }
    return st;
  }
  const CAPTIONS = [
    [1.7, 3.95, "One dial", "Tune across the band"],
    [3.95, 6.7, "Scan local stations", "Lansing, Michigan"],
    [6.7, 8.5, "AM and FM", "Internet streams of local stations"]
  ];

  window.render = t => {
    g.globalAlpha = 1; g.fillStyle = BG; g.fillRect(0, 0, 1280, 720);
    const glow = g.createRadialGradient(900 + 80*Math.sin(t*.35), 300, 0, 900, 300, 620);
    glow.addColorStop(0, "rgba(255,122,69,.17)"); glow.addColorStop(1, "rgba(255,122,69,0)");
    g.fillStyle = glow; g.fillRect(0, 0, 1280, 720);

    if (t < 1.8) { // title
      g.globalAlpha = fade(t, -.3, 1.8);
      waves(640, 265, 170*(.85 + .15*ease(t/.5)), t);
      text("Great Radio", 640, 440 + 30*(1 - ease(t/.6)), 88, WHITE, 800);
      text("Local AM and FM, on one dial", 640, 525, 30, MUTED, 500);
    }
    if (t >= 1.6 && t < 8.6) {
      g.globalAlpha = fade(t, 1.6, 8.6);
      g.save(); g.translate(900, 360 + 80*(1 - ease((t-1.6)/.5))); g.scale(1.05, 1.05); radio(state(t)); g.restore();
      CAPTIONS.forEach(([a, b, h, s]) => {
        if (t < a || t >= b) return;
        g.globalAlpha = fade(t, a, b);
        const dx = 40*(1 - ease((t-a)/.35));
        box(90 - dx, 282, 60, 7, 3, ORANGE);
        text(h, 90 - dx, 345, 52, WHITE, 800, "left");
        text(s, 90 - dx, 408, 26, MUTED, 500, "left");
      });
    }
    if (t >= 8.5) { // closing card
      g.globalAlpha = ease((t - 8.5)/.4);
      waves(640, 250, 140, t);
      text("Great Radio", 640, 410, 80, WHITE, 800);
      text("by AARPOTECH", 640, 495, 34, ORANGE, 600);
    }
    g.globalAlpha = 1;
    return c.toDataURL("image/jpeg", .93).split(",")[1];
  };
}

(async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "vid-"));
  const chrome = spawn("chromium", ["--headless=new", "--no-sandbox", "--disable-gpu",
    "--remote-debugging-port=9340", "--user-data-dir=" + dir, "about:blank"]);
  const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS), "-i", "-",
    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], {stdio: ["pipe", "inherit", "inherit"]});
  let list;
  for (let i = 0; i < 200 && !list; i++) {
    await sleep(200);
    try { const l = await (await fetch("http://127.0.0.1:9340/json/list")).json(); if (l.some(x => x.type === "page")) list = l; } catch (e) {}
  }
  const ws = new WebSocket(list.find(x => x.type === "page").webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);
  let id = 0; const wait = {};
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) wait[d.id](d.result); };
  const ev = expression => new Promise((res, rej) => {
    wait[++id] = r => r.exceptionDetails ? rej(new Error(r.exceptionDetails.exception.description)) : res(r.result.value);
    ws.send(JSON.stringify({id, method: "Runtime.evaluate", params: {expression, returnByValue: true}}));
  });
  await ev(`(${scene})()`);
  for (let i = 0; i < FPS*SECONDS; i++) {
    const frame = Buffer.from(await ev(`render(${i/FPS})`), "base64");
    if (!ff.stdin.write(frame)) await new Promise(r => ff.stdin.once("drain", r));
  }
  ff.stdin.end();
  ff.on("close", code => { chrome.kill(); console.log("ffmpeg exit", code); process.exit(code); });
})().catch(e => { console.error(e); process.exit(1); });
