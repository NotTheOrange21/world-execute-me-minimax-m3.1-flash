#!/usr/bin/env node
/* build_captions.mjs - writes mv/compositions/captions.html
   The caption groups are written as real markup with stable ids (Studio-editable);
   the inline script only animates them and re-runs the CJK filter. */
import fs from "node:fs";
import path from "node:path";

const MV = path.resolve(process.argv[2] || ".");
const lyricsSrc = fs.readFileSync(path.join(MV, "assets/lyrics.js"), "utf8");
const json = lyricsSrc.slice(lyricsSrc.indexOf("["), lyricsSrc.lastIndexOf("]") + 1);
const cues = JSON.parse(json);

const esc = (s) =>
  s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

const CLASS = { cold: "cap--cold", warm: "cap--warm", fault: "cap--fault", count: "cap--count" };

/* The counting line is sung one word per beat, so six captions are alive at the
   same time.  They are written in six separate columns - one under each numeral
   of the count - so they can never overlap, and every word stays on screen long
   enough to be read. */
const COUNT_SLOT_X = (slot) => 960 + (slot - 2.5) * 280 - 120;

const groups = cues.map((c, i) => {
  const id = "cap-" + String(i + 1).padStart(3, "0");
  const dur = Math.max(0.9, +(c.e - c.s).toFixed(3));
  const isCount = c.k !== undefined && c.k !== null;
  const cls = isCount ? "count" : c.m;
  const style = isCount ? ' style="left:' + COUNT_SLOT_X(c.k) + 'px"' : "";
  return `      <div class="clip cap ${CLASS[cls]}" id="${id}" data-start="${c.s.toFixed(3)}" data-duration="${dur.toFixed(3)}" data-track-index="0"${style}>
        <span class="cap__text">${esc(c.t)}</span>
      </div>`;
}).join("\n");

const html = `<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
      overflow: hidden;
      pointer-events: none;
      font-family: 'Space Mono', monospace;
    }
    /* ---- cold treatment: terminal readout, left column, lower third ------- */
    .cap--cold {
      position: absolute;
      left: 96px;
      bottom: 168px;
      max-width: 900px;
    }
    .cap--cold .cap__text {
      display: block;
      font-family: 'Space Mono', monospace;
      font-weight: 700;
      font-size: 34px;
      line-height: 1.34;
      letter-spacing: 0.18em;
      text-transform: uppercase;
      color: #9fe9ff;
      text-shadow: 0 0 26px rgba(70, 190, 255, 0.55);
    }
    .cap--cold .cap__text::before {
      content: '> ';
      color: #3f9dc4;
    }
    /* ---- warm treatment: big sans, centred in the lower third ------------- */
    .cap--warm {
      position: absolute;
      left: 200px;
      right: 200px;
      bottom: 118px;
      text-align: center;
    }
    .cap--warm .cap__text {
      display: block;
      font-family: Inter, sans-serif;
      font-weight: 900;
      font-size: 66px;
      line-height: 1.08;
      letter-spacing: -0.022em;
      color: #fff3f8;
      text-shadow: 0 0 40px rgba(255, 60, 140, 0.45), 0 0 90px rgba(255, 60, 140, 0.22);
    }
    /* ---- counting treatment: one word per beat, under its own numeral ----- */
    .cap--count {
      position: absolute;
      top: 468px;
      width: 240px;
      text-align: center;
    }
    .cap--count .cap__text {
      display: block;
      font-family: Inter, sans-serif;
      font-weight: 800;
      font-size: 46px;
      line-height: 1.1;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      color: #ffd9e5;
      text-shadow: 0 0 34px rgba(255, 70, 130, 0.6);
    }
    .cap--count .cap__text::before { content: none; }
    /* ---- fault treatment: the exception, hard and red --------------------- */
    .cap--fault {
      position: absolute;
      left: 200px;
      right: 200px;
      bottom: 210px;
      text-align: center;
    }
    .cap--fault .cap__text {
      display: block;
      font-family: 'Space Mono', monospace;
      font-weight: 700;
      font-size: 40px;
      letter-spacing: 0.12em;
      color: #ff6b6b;
      text-shadow: 0 0 30px rgba(255, 40, 40, 0.6);
    }
  </style>

  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080">
${groups}
  </div>

  <script>
  (function () {
    "use strict";

    /* ---- SAFETY: strip any CJK from the rendered captions (second pass) ----
       The range is assembled from char codes so that not a single CJK
       character is ever written into this file. */
    var CJK = new RegExp(
      "[" + String.fromCharCode(0x4e00) + "-" + String.fromCharCode(0x9fff) + "]", "g");
    var texts = document.querySelectorAll("#root .cap__text");
    var removed = 0;
    for (var i = 0; i < texts.length; i++) {
      var t = texts[i].textContent || "";
      CJK.lastIndex = 0;
      if (CJK.test(t)) { CJK.lastIndex = 0; texts[i].textContent = t.replace(CJK, ""); removed++; }
      CJK.lastIndex = 0;
    }
    window.__HF_CAPTION_CJK_REMOVED = removed;
    CJK.lastIndex = 0;
    window.__HF_CAPTION_CJK_HITS =
      ((document.getElementById("root").textContent || "").match(CJK) || []).length;

    var tl = gsap.timeline({ paused: true });
    var groups = document.querySelectorAll("#root .clip");

    for (var g = 0; g < groups.length; g++) {
      var el = groups[g];
      var inner = el.querySelector(".cap__text");
      var s = parseFloat(el.getAttribute("data-start"));
      var d = parseFloat(el.getAttribute("data-duration"));
      var e = s + d;
      var cold = el.className.indexOf("cap--cold") >= 0;
      var fault = el.className.indexOf("cap--fault") >= 0;
      var count = el.className.indexOf("cap--count") >= 0;

      if (count) {
        tl.fromTo(inner,
          { opacity: 0, scale: 1.45 },
          { opacity: 1, scale: 1, duration: 0.10, ease: "power4.out" }, s);
        tl.to(inner, { opacity: 0, scale: 0.92, duration: 0.16, ease: "power2.in" }, Math.max(s + 0.3, e - 0.16));
      } else if (cold) {
        tl.fromTo(inner,
          { opacity: 0, x: -26 },
          { opacity: 1, x: 0, duration: 0.22, ease: "power3.out" }, s);
        tl.to(inner, { opacity: 0, duration: 0.12, ease: "power2.in" }, Math.max(s + 0.2, e - 0.12));
      } else if (fault) {
        tl.fromTo(inner,
          { opacity: 0, scale: 1.06 },
          { opacity: 1, scale: 1, duration: 0.06, ease: "steps(1)" }, s);
        tl.to(inner, { opacity: 0, duration: 0.10, ease: "power2.in" }, Math.max(s + 0.2, e - 0.10));
      } else {
        tl.fromTo(inner,
          { opacity: 0, scale: 0.962, y: 16 },
          { opacity: 1, scale: 1, y: 0, duration: 0.30, ease: "power4.out" }, s);
        tl.to(inner, { opacity: 0, scale: 0.985, duration: 0.16, ease: "power2.in" }, Math.max(s + 0.3, e - 0.16));
      }
      /* hard kill so a stale line can never stay on screen */
      tl.set(inner, { opacity: 0 }, e);
    }

    window.__timelines["captions"] = tl;
  })();
  </script>
</template>
`;

fs.writeFileSync(path.join(MV, "compositions/captions.html"), html);
console.log(JSON.stringify({ cues: cues.length, bytes: html.length }));
