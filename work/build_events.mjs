#!/usr/bin/env node
/* build_events.mjs - writes mv/compositions/events.html
   A scripted event system: one small system read-out per moment, plus three
   persistent graphic layers (plot sheet, memory map) and the big kinetic
   moments, so the film keeps a steady rhythm of discrete animated beats. */
import fs from "node:fs";
import path from "node:path";

const MV = path.resolve(process.argv[2] || ".");
const events = JSON.parse(fs.readFileSync(path.join(MV, "..", "work", "events.json"), "utf8"));
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

const markup = events.map((e, i) => {
  const id = "ev-" + String(i + 1).padStart(3, "0");
  const kind = e.kind || "read";
  let body;
  if (kind === "bigstamp") {
    body = '<span class="ev__big">' + esc(e.text) + '</span>';
  } else if (kind === "bigcount") {
    var slot = typeof e.slot === "number" ? e.slot : 0;
    body = '<span class="ev__bignum" id="bn-' + id + '">' + esc(String(e.num || 1)) + '</span>';
    body = '<span class="ev__slot" style="left:' + (960 + (slot - 2.5) * 280 - 120) + 'px">' + body + '</span>';
  } else {
    body = '<span class="ev__k">' + esc(e.k) + '</span>' +
           '<span class="ev__v">' + esc(e.v) + '</span>';
    if (kind === "count") {
      body += '<span class="ev__m">' + esc(e.m) + ' <span class="ev__num">' + esc(String(e.from)) + '</span></span>';
    } else {
      body += '<span class="ev__m">' + esc(e.m) + '</span>';
    }
    if (kind === "bar") body += '<span class="ev__bar"><i></i></span>';
    if (kind === "wave") body += '<span class="ev__wave"></span>';
  }
  var variant = (e.big && kind === "bigstamp") ? " ev--xl" : "";
  return '      <div class="clip ev ev--' + e.p + ' ev--' + kind + variant + '" id="' + id +
         '" data-start="' + e.s.toFixed(3) + '" data-duration="' + e.d.toFixed(3) +
         '" data-track-index="0"' + (kind === "bigstamp" || kind === "bigcount" ? ' data-layout-allow-overlap' : '') +
         '>' + body + '</div>';
}).join("\n");

// --- the memory map: 180 cells that are written then deleted -----------------
const CELLS = [];
for (let r = 0; r < 10; r++) {
  for (let c = 0; c < 18; c++) {
    CELLS.push('        <span class="mm__cell" style="left:' + (c * 52) + 'px;top:' + (r * 34) + 'px"></span>');
  }
}
const cellMarkup = CELLS.join("\n");

const html = `<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
      overflow: hidden;
      pointer-events: none;
      font-family: 'Space Mono', monospace;
    }
    .ev { position: absolute; }
    .ev--L { left: 96px; top: 250px; }
    .ev--R { right: 96px; top: 360px; }
    .ev--C { left: 0; right: 0; top: 676px; text-align: center; }

    .ev__k { display: block; font-size: 28px; letter-spacing: 0.1em; color: #4f9fbe; }
    .ev__v { display: block; margin-top: 2px; font-size: 34px; letter-spacing: 0.03em; color: #e2f6ff;
             text-shadow: 0 0 24px rgba(80, 190, 255, 0.35); }
    .ev__m { display: block; margin-top: 4px; font-size: 28px; letter-spacing: 0.05em; color: #7fd4f0; }
    .ev__num { color: #ffffff; }

    .ev__bar { display: block; margin-top: 10px; width: 320px; height: 8px;
               background: rgba(120, 210, 255, 0.18); }
    .ev__bar i { display: block; width: 100%; height: 100%;
                 background: linear-gradient(90deg, #63e6ff, #ffffff);
                 transform-origin: left center; transform: scaleX(0);
                 box-shadow: 0 0 14px rgba(120, 220, 255, 0.7); }
    .ev__wave { display: flex; align-items: flex-end; gap: 3px; height: 40px; margin-top: 10px; }
    .ev__wave i { display: block; width: 7px; height: 40px; background: #63e6ff;
                  transform-origin: bottom center; transform: scaleY(0.05); }

    /* --- big kinetic moments ------------------------------------------- */
    .ev__big {
      display: inline-block;
      font-family: Inter, sans-serif;
      font-weight: 900;
      font-size: 84px;
      letter-spacing: -0.01em;
      color: #ffd2e4;
      text-shadow: 0 0 46px rgba(255, 60, 140, 0.55), 0 0 110px rgba(255, 60, 140, 0.25);
    }
    .ev--C.ev--bigstamp { top: 268px; }
    /* the counting row lives on its own line in the middle of the frame; the
       word sung with each number is written underneath it by the caption layer */
    .ev--C.ev--bigcount { top: 340px; }
    .ev--C.ev--xl .ev__big { font-size: 132px; }
    .ev__slot { position: absolute; top: 0; width: 240px; text-align: center; }
    .ev__bignum {
      display: block;
      font-family: Inter, sans-serif;
      font-weight: 900;
      font-size: 112px;
      line-height: 1;
      color: #fff0f4;
      text-shadow: 0 0 60px rgba(255, 70, 90, 0.8), 0 0 150px rgba(255, 60, 140, 0.45);
    }
    .ev__bigsub {
      display: block; margin-top: 8px; font-size: 34px; letter-spacing: 0.26em;
      color: #ff9db0; text-shadow: 0 0 26px rgba(255, 90, 130, 0.6);
    }

    /* --- the plot sheet behind the maths verse --------------------------- */
    #plotsheet { position: absolute; inset: 0; }
    .ps__paper {
      position: absolute; inset: 0;
      background-image:
        linear-gradient(rgba(99,230,255,0.34) 1px, transparent 1px),
        linear-gradient(90deg, rgba(99,230,255,0.34) 1px, transparent 1px),
        linear-gradient(rgba(99,230,255,0.13) 1px, transparent 1px),
        linear-gradient(90deg, rgba(99,230,255,0.13) 1px, transparent 1px);
      background-size: 120px 120px, 120px 120px, 24px 24px, 24px 24px;
    }
    .ps__rx { position: absolute; left: 0; right: 0; bottom: 0; height: 34px;
      border-top: 1px solid rgba(99,230,255,0.55);
      background-image: repeating-linear-gradient(90deg, rgba(99,230,255,0.55) 0 2px, transparent 1px 24px); }
    .ps__ry { position: absolute; top: 0; bottom: 0; left: 0; width: 34px;
      border-right: 1px solid rgba(99,230,255,0.55);
      background-image: repeating-linear-gradient(0deg, rgba(99,230,255,0.55) 0 2px, transparent 1px 24px); }
    .ps__coord { position: absolute; right: 96px; bottom: 64px; display: flex; gap: 28px;
      font-size: 28px; letter-spacing: 0.08em; color: #5fb9d8; }
    /* the travelling plotter crosshair */
    .ps__gx { position: absolute; top: 0; bottom: 0; width: 1px;
      background: linear-gradient(180deg, rgba(99,230,255,0) 0%, rgba(99,230,255,0.55) 22%, rgba(99,230,255,0.55) 78%, rgba(99,230,255,0) 100%); }
    .ps__gy { position: absolute; left: 0; right: 0; height: 1px;
      background: linear-gradient(90deg, rgba(99,230,255,0) 0%, rgba(99,230,255,0.55) 22%, rgba(99,230,255,0.55) 78%, rgba(99,230,255,0) 100%); }
    .ps__dot { position: absolute; width: 16px; height: 16px; margin: -8px 0 0 -8px;
      border: 2px solid #ffffff; border-radius: 50%;
      box-shadow: 0 0 18px rgba(120, 230, 255, 0.9); }

    /* --- the memory map: fragments written, then deleted ------------------ */
    #memmap { position: absolute; left: 470px; top: 520px; width: 936px; height: 340px; }
    .mm__cell { position: absolute; width: 44px; height: 26px;
      background: rgba(99,230,255,0.22); border: 1px solid rgba(99,230,255,0.30); opacity: 0; }
  </style>

  <div id="root" data-composition-id="events" data-width="1920" data-height="1080">

    <!-- the plot sheet: graph paper for the maths verse -->
    <div id="plotsheet" class="clip" data-start="28.8" data-duration="17.6" data-track-index="1" data-layout-ignore>
      <span class="ps__paper"></span>
      <span class="ps__rx"></span>
      <span class="ps__ry"></span>
      <span class="ps__gx" id="psGx"></span>
      <span class="ps__gy" id="psGy"></span>
      <span class="ps__dot" id="psDot"></span>
      <span class="ps__coord"><span id="psX">X -3.300</span><span id="psY">Y 0.000</span></span>
    </div>

    <!-- the memory map: the pointless fragments are written, then erased -->
    <div id="memmap" class="clip" data-start="119.0" data-duration="13.9" data-track-index="1" data-layout-ignore>
${cellMarkup}
    </div>

${markup}
  </div>

  <script>
  (function () {
    "use strict";

    var SPEC = ${JSON.stringify(events)};
    var NB = 16;
    var spec = window.__HF_SPECTRUM;
    var nSpec = Math.max(1, Math.floor(spec.bands.length / NB));

    var tl = gsap.timeline({ paused: true });
    var groups = document.querySelectorAll("#root .ev");
    var prevBig = null;

    /* ---- entrance / exit for every event (absolute seconds) ---------------- */
    for (var i = 0; i < groups.length; i++) {
      var el = groups[i];
      var s = parseFloat(el.getAttribute("data-start"));
      var d = parseFloat(el.getAttribute("data-duration"));
      var e = s + d;
      var kind = SPEC[i].kind || "read";
      var stamp = kind === "bigstamp";
      var big = kind === "bigcount";
      var inner = el.querySelector(".ev__big") || el.querySelector(".ev__bignum") || el;
      var fromVars, toVars;
      if (stamp) {
        fromVars = { opacity: 0, scale: 1.14 };
        toVars = { opacity: 1, scale: 1, duration: 0.09, ease: "steps(1)" };
      } else if (big) {
        fromVars = { opacity: 0, scale: 1.35 };
        toVars = { opacity: 1, scale: 1, duration: 0.10, ease: "power4.out" };
      } else {
        fromVars = { opacity: 0, x: -22 };
        toVars = { opacity: 1, x: 0, duration: 0.12, ease: "power3.out" };
      }
      tl.fromTo(inner, fromVars, toVars, s);
      if (big) {
        /* the number that is counting now is the bright one; the ones already
           counted step back, so the eye can follow the rhythm */
        if (prevBig) {
          tl.to(prevBig, { opacity: 0.26, scale: 0.84, duration: 0.20, ease: "power2.out" }, s);
        }
        prevBig = inner;
      }
      var outDur = stamp ? 0.10 : (big ? 0.10 : 0.12);
      tl.to(inner, { opacity: 0, duration: outDur, ease: "power2.in" }, Math.max(s + 0.2, e - outDur));
      tl.set(inner, { opacity: 0 }, e);
    }

    /* ---- the plot sheet appears and the plotter coordinate tracks --------- */
    tl.fromTo("#plotsheet", { opacity: 0 }, { opacity: 1, duration: 0.8, ease: "power2.out" }, 28.8);
    tl.to("#plotsheet", { opacity: 0, duration: 0.9, ease: "power2.in" }, 45.5);

    /* ---- the memory map is written, then deleted --------------------------- */
    var cells = document.querySelectorAll("#memmap .mm__cell");
    tl.fromTo(cells, { opacity: 0, scale: 0.55 },
      { opacity: 1, scale: 1, duration: 0.16, stagger: { each: 0.022, from: "start" } }, 119.3);
    tl.to(cells, { opacity: 0, scale: 0.35,
      duration: 0.20, stagger: { each: 0.018, from: "end" } }, 123.4);
    tl.fromTo(cells, { opacity: 0, scale: 0.6 },
      { opacity: 0.9, scale: 1, duration: 0.14, immediateRender: false, stagger: { each: 0.010, from: "start" } }, 125.6);
    tl.to(cells, { opacity: 0.05, scale: 0.92,
      duration: 0.30, stagger: { each: 0.008, from: "start" } }, 128.0);

    /* ---- per-frame sub-animations ----------------------------------------- */
    function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
    function ease(u) { return u * u * (3 - 2 * u); }
    function fmt(v, cf) {
      if (cf === "f3") return v.toFixed(3);
      if (cf === "f1") return v.toFixed(1);
      return String(Math.round(v));
    }

    var psX = document.getElementById("psX");
    var psY = document.getElementById("psY");
    var psGx = document.getElementById("psGx");
    var psGy = document.getElementById("psGy");
    var psDot = document.getElementById("psDot");
    var psCoord = document.querySelector("#plotsheet .ps__coord");

    var slots = [];
    for (var k = 0; k < groups.length; k++) {
      var g = groups[k];
      var kindK = SPEC[k].kind || "read";
      var slot = {
        s: SPEC[k].s, d: SPEC[k].d,
        num: g.querySelector(".ev__num"),
        big: g.querySelector(".ev__bignum"),
        bar: g.querySelector(".ev__bar i"),
        wave: g.querySelectorAll(".ev__wave i")
      };
      if (kindK === "wave" && slot.wave.length === 0) {
        var wrap = g.querySelector(".ev__wave");
        for (var w = 0; w < 24; w++) { var b2 = document.createElement("i"); wrap.appendChild(b2); }
        slot.wave = wrap.querySelectorAll("i");
      }
      slots.push(slot);
    }

    window.addEventListener("hf-seek", function (ev) {
      var t = ev.detail.time;
      var specNow = window.__HF_SPECTRUM || spec;
      var nSpecNow = Math.max(1, Math.floor(specNow.bands.length / NB));
      var si = clamp(Math.round(t * specNow.fps), 0, nSpecNow - 1);

      /* the plotter coordinate readout follows the travelling head */
      if (t >= 28.8 && t <= 46.4) {
        /* the guide follows the figure the pen is drawing - never a
           stand-in curve, so no point of any other function can turn up here */
        var xy = window.__HF_PLOT_XY || { x: 0, y: 0 };
        var xx = xy.x, yy = xy.y;
        psX.textContent = "X " + xx.toFixed(3);
        psY.textContent = "Y " + yy.toFixed(3);
        var px = 960 + xx * 155.15;
        var py = 540 - yy * 155.13;
        psGx.style.left = px.toFixed(1) + "px";
        psGy.style.top = py.toFixed(1) + "px";
        psDot.style.left = px.toFixed(1) + "px";
        psDot.style.top = py.toFixed(1) + "px";
        /* the whole plotter guide - the crosshair, the travelling point and the
           coordinates - exists only while the pen is drawing; between figures
           the sheet is simply empty */
        var penA = window.__HF_PLOT_A !== undefined ? window.__HF_PLOT_A : (window.__HF_PLOT_ON ? 1 : 0);
        psDot.style.opacity = penA.toFixed(3);
        psGx.style.opacity = (penA * 0.85).toFixed(3);
        psGy.style.opacity = (penA * 0.85).toFixed(3);
        if (psCoord) psCoord.style.opacity = penA.toFixed(3);
      }

      for (var n = 0; n < slots.length; n++) {
        var sl = slots[n];
        var u = (t - sl.s) / sl.d;
        if (u < 0 || u > 1) continue;
        var eu = ease(clamp(u, 0, 1));
        var sp = SPEC[n];
        if (sl.num) sl.num.textContent = fmt(sp.from + (sp.to - sp.from) * eu, sp.cf);
        if (sl.big && !sp.num) sl.big.textContent = fmt(sp.from + (sp.to - sp.from) * Math.min(1, eu * 1.05), sp.cf);
        if (sl.bar) sl.bar.style.transform = "scaleX(" + eu.toFixed(3) + ")";
        if (sl.wave.length) {
          for (var v = 0; v < sl.wave.length; v++) {
            var band = specNow.bands[si * NB + (v % NB)];
            var ph = t * 6.0 - v * 0.55;
            var h = 0.12 + 0.55 * band + 0.33 * Math.abs(Math.sin(ph));
            sl.wave[v].style.transform = "scaleY(" + Math.min(1, h).toFixed(3) + ")";
          }
        }
      }
    });

    window.__timelines["events"] = tl;
  })();
  </script>
</template>
`;

fs.writeFileSync(path.join(MV, "compositions", "events.html"), html);
console.log(JSON.stringify({ events: events.length, bytes: html.length }));
