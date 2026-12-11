import base64
import html
import json
import os

import streamlit as st
import streamlit.components.v1 as components


MAX_PHOTOS = 10
MAX_PHOTO_BYTES = 5 * 1024 * 1024
MAX_TOTAL_PHOTO_BYTES = 20 * 1024 * 1024
MAX_AUDIO_BYTES = 15 * 1024 * 1024

PAGE = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#fff7f7">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {
      color-scheme: light;
      --ink: #43272d;
      --muted: #785158;
      --rose: #d6405f;
      --rose-dark: #a91f43;
      --blush: #ecc0c7;
      --cream: #fff4f5;
      --gold: #b77a82;
      --serif: "Playfair Display", Georgia, serif;
      --sans: "DM Sans", Arial, sans-serif;
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; scroll-padding-top: 30px; }
    body {
      margin: 0;
      color: var(--ink);
      background:
        radial-gradient(ellipse at 2% 12%, rgba(230, 120, 140, .34), transparent 28rem),
        radial-gradient(ellipse at 96% 44%, rgba(239, 145, 158, .30), transparent 30rem),
        var(--cream);
      font: 16px/1.65 var(--sans);
    }
    button, audio { font: inherit; }
    button { color: inherit; }
    .site { max-width: 1160px; margin: auto; padding: 0 34px; }
    .topbar {
      min-height: 76px; display: flex; align-items: center; justify-content: space-between;
      gap: 20px; border-bottom: 1px solid rgba(166, 119, 113, .16);
    }
    .wordmark { font: 600 18px var(--serif); letter-spacing: .03em; }
    .wordmark span { color: var(--rose); }
    .nav { display: flex; gap: 27px; align-items: center; }
    .nav a { color: var(--muted); font-size: 12px; text-decoration: none; transition: color .2s; }
    .nav a:hover { color: var(--rose-dark); }
    .hero {
      min-height: 570px; display: grid; grid-template-columns: 1.05fr .95fr;
      gap: 48px; align-items: center; padding: 64px 0 70px;
    }
    .eyebrow {
      color: var(--rose-dark); font-size: 11px; font-weight: 700;
      letter-spacing: .2em; text-transform: uppercase;
    }
    h1, h2, h3, p { margin-top: 0; }
    h1, h2, h3 { font-family: var(--serif); font-weight: 500; }
    .hero h1 { margin: 17px 0 14px; font-size: clamp(44px, 6vw, 72px); line-height: 1.06; }
    .hero h1 em { color: var(--rose); font-weight: 400; }
    .hero-copy { max-width: 455px; color: var(--muted); font-size: 16px; }
    .names { margin: 22px 0 28px; color: var(--rose-dark); font: 500 18px var(--serif); }
    .primary-button, .surprise-button {
      display: inline-flex; align-items: center; justify-content: center; gap: 10px;
      border: 0; border-radius: 999px; padding: 14px 23px; color: white;
      background: linear-gradient(120deg, #db526d, #a91f43);
      box-shadow: 0 9px 22px rgba(169, 97, 113, .2);
      cursor: pointer; font-size: 13px; font-weight: 600;
      transition: transform .2s, box-shadow .2s;
    }
    .primary-button:hover, .surprise-button:hover {
      transform: translateY(-2px); box-shadow: 0 13px 25px rgba(169, 97, 113, .28);
    }
    .hero-art {
      position: relative; min-height: 410px; overflow: hidden; border-radius: 48% 48% 9px 9px;
      display: grid; place-items: center; isolation: isolate;
      background:
        radial-gradient(ellipse at 50% 40%, rgba(255,255,255,.62), transparent 35%),
        linear-gradient(145deg, #efaabd, #cf6d82 45%, #df9da8);
      box-shadow: 0 28px 65px rgba(116, 71, 72, .12);
    }
    .hero-art::before, .hero-art::after {
      position: absolute; z-index: -1; content: ""; border: 1px solid rgba(255,255,255,.62);
      border-radius: 50%;
    }
    .hero-art::before { width: 75%; height: 75%; }
    .hero-art::after { width: 88%; height: 88%; }
    .hero-art img { width: 100%; height: 100%; position: absolute; inset: 0; object-fit: cover; }
    .hero-art.has-photo::after, .hero-art.has-photo::before { display: none; }
    .hero-heart { color: rgba(255,255,255,.88); font-size: 112px; line-height: 1; text-shadow: 0 14px 36px rgba(153, 82, 98, .17); animation: heartbeat 1.7s ease-in-out infinite; }
    .hero-note {
      position: absolute; bottom: 25px; left: 50%; transform: translateX(-50%);
      width: max-content; max-width: 82%; padding: 10px 17px; border-radius: 999px;
      color: var(--rose-dark); background: rgba(255,250,246,.85); backdrop-filter: blur(8px);
      font: 500 13px var(--serif); text-align: center;
    }
    .section { padding: 67px 0; }
    .section-heading { max-width: 620px; margin: 0 auto 34px; text-align: center; }
    .section-heading h2 { margin: 9px 0 8px; font-size: clamp(31px, 4vw, 43px); line-height: 1.2; }
    .section-heading p { margin-bottom: 0; color: var(--muted); font-size: 14px; }
    .countdown-panel {
      position: relative; overflow: hidden; border: 1px solid rgba(191, 145, 137, .2);
      border-radius: 22px; padding: 36px 30px 30px; text-align: center;
      background: rgba(255,255,255,.63); box-shadow: 0 15px 44px rgba(110, 75, 74, .055);
    }
    .countdown-panel::before { content: "♡"; position: absolute; top: -50px; right: 24px; color: rgba(190, 125, 131, .09); font: 180px var(--serif); }
    .countdown-panel h3 { position: relative; margin-bottom: 22px; color: var(--rose-dark); font-size: 19px; }
    .timer { position: relative; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; max-width: 650px; margin: auto; }
    .time-unit { padding: 15px 8px 11px; border-radius: 14px; background: #fff1f2; }
    .time-value { display: block; color: var(--rose-dark); font: 600 clamp(26px, 4vw, 38px)/1.1 var(--serif); font-variant-numeric: tabular-nums; }
    .time-label { display: block; margin-top: 6px; color: var(--muted); font-size: 10px; letter-spacing: .12em; text-transform: uppercase; }
    .elapsed { margin: 21px 0 0; color: var(--muted); font-size: 12px; }
    .elapsed strong { color: var(--rose-dark); font-weight: 600; }
    .gallery { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 20px; }
    .memory-card {
      width: 100%; padding: 0; overflow: hidden; border: 1px solid rgba(184, 142, 135, .18);
      border-radius: 15px; background: #fff; text-align: left; cursor: zoom-in;
      box-shadow: 0 10px 28px rgba(93, 66, 65, .055);
      transition: transform .25s, box-shadow .25s;
    }
    .memory-card:hover { transform: translateY(-5px); box-shadow: 0 17px 34px rgba(93,66,65,.12); }
    .memory-card img { display: block; width: 100%; aspect-ratio: 4 / 3; object-fit: cover; background: var(--blush); }
    .memory-caption { display: block; padding: 13px 15px 15px; color: var(--ink); font: 500 15px/1.45 var(--serif); }
    .empty-gallery { grid-column: 1 / -1; padding: 37px 24px; border: 1px dashed rgba(185, 108, 123, .36); border-radius: 16px; color: var(--muted); background: rgba(255,255,255,.5); text-align: center; }
    .empty-gallery span { display: block; margin-bottom: 5px; color: var(--rose); font-size: 28px; }
    .letter-wrap { max-width: 760px; margin: auto; padding: 43px clamp(23px, 6vw, 64px); border: 1px solid rgba(196, 159, 129, .35); border-radius: 5px 25px 5px 25px; background: #fffaf2; box-shadow: 0 18px 45px rgba(115, 82, 68, .07); }
    .letter-top { margin-bottom: 23px; color: var(--gold); font-size: 12px; letter-spacing: .17em; text-transform: uppercase; }
    .letter-wrap h3 { margin-bottom: 18px; color: var(--rose-dark); font-size: 25px; }
    .letter-copy { min-height: 170px; color: #705d5b; white-space: pre-wrap; }
    .signature { margin: 24px 0 0; color: var(--rose-dark); font: italic 22px var(--serif); }
    .music-card { max-width: 680px; margin: auto; padding: 27px; border: 1px solid rgba(191,145,137,.2); border-radius: 19px; background: rgba(255,255,255,.72); text-align: center; }
    .music-icon { display: grid; place-items: center; width: 55px; height: 55px; margin: 0 auto 13px; border-radius: 50%; color: var(--rose-dark); background: #f4dade; font-size: 22px; }
    .music-card h3 { margin-bottom: 5px; font-size: 22px; }
    .music-card p { margin-bottom: 16px; color: var(--muted); font-size: 13px; }
    .music-card audio { display: block; width: 100%; max-width: 470px; margin: 12px auto; }
    .music-play { padding: 9px 18px; border: 1px solid rgba(185,108,123,.35); border-radius: 99px; color: var(--rose-dark); background: white; cursor: pointer; font-size: 12px; font-weight: 600; }
    .music-play:disabled { opacity: .5; cursor: not-allowed; }
    .audio-status { min-height: 20px; margin: 8px 0 0 !important; color: var(--rose-dark) !important; }
    .surprise-card { position: relative; overflow: hidden; max-width: 790px; margin: auto; padding: 48px 26px; border-radius: 24px; background: linear-gradient(135deg, #efbbc5, #f6d4d8); text-align: center; }
    .surprise-card h2 { margin: 8px 0 12px; font-size: clamp(30px, 4vw, 42px); }
    .surprise-card > p { max-width: 475px; margin: 0 auto 22px; color: var(--muted); font-size: 14px; }
    .surprise-message { max-width: 560px; margin: 24px auto 0; padding: 22px; border: 1px solid rgba(193,122,134,.22); border-radius: 16px; color: var(--rose-dark); background: rgba(255,255,255,.68); font: 500 20px/1.55 var(--serif); animation: reveal .6s ease both; }
    .surprise-message[hidden] { display: none; }
    .footer { padding: 36px 0 46px; color: var(--muted); text-align: center; font-size: 12px; }
    .footer .footer-heart { display: block; margin-bottom: 7px; color: var(--rose); font-size: 18px; animation: heartbeat 1.7s ease-in-out infinite; }
    .footer strong { display: block; color: var(--rose-dark); font: 500 18px var(--serif); }
    .lightbox { position: fixed; z-index: 20; inset: 0; display: grid; place-items: center; padding: 25px; background: rgba(39, 27, 30, .88); opacity: 0; visibility: hidden; transition: opacity .2s, visibility .2s; }
    .lightbox.open { opacity: 1; visibility: visible; }
    .lightbox img { max-width: min(94vw, 1050px); max-height: 84vh; object-fit: contain; border-radius: 9px; box-shadow: 0 20px 70px rgba(0,0,0,.32); }
    .lightbox-close { position: absolute; top: 17px; right: 20px; width: 42px; height: 42px; border: 1px solid rgba(255,255,255,.5); border-radius: 50%; color: white; background: rgba(255,255,255,.1); cursor: pointer; font-size: 24px; }
    .lightbox-caption { position: absolute; bottom: 18px; max-width: 90%; color: white; font: 15px var(--serif); text-align: center; }
    .welcome {
      position: fixed; z-index: 30; inset: 0; display: grid; place-items: center; overflow: hidden;
      padding: 24px; background: radial-gradient(ellipse at 50% 40%, #fffafa 0%, #f6dde0 54%, #ecc6cc 100%);
      transition: opacity .8s ease, transform .8s ease, visibility .8s;
    }
    .welcome.is-leaving { opacity: 0; visibility: hidden; transform: scale(1.035); }
    .welcome::before, .welcome::after { position: absolute; content: "♡"; color: rgba(183,109,122,.11); font: 240px var(--serif); }
    .welcome::before { top: -67px; left: -40px; transform: rotate(-18deg); }
    .welcome::after { right: -44px; bottom: -96px; transform: rotate(16deg); }
    .welcome-inner { position: relative; z-index: 1; max-width: 530px; text-align: center; }
    .welcome-kicker { color: var(--rose-dark); font-size: 11px; font-weight: 700; letter-spacing: .23em; text-transform: uppercase; }
    .welcome h2 { margin: 14px 0 8px; font-size: clamp(43px, 8vw, 66px); line-height: 1.1; }
    .welcome-names { margin-bottom: 25px; color: var(--muted); font: 19px var(--serif); }
    .heart-entry { display: grid; place-items: center; width: 104px; height: 104px; margin: 0 auto 12px; border: 0; border-radius: 50%; color: #bd7180; background: rgba(255,255,255,.78); box-shadow: 0 12px 35px rgba(167,97,111,.18); cursor: pointer; font-size: 54px; animation: heartbeat 1.35s ease-in-out infinite; }
    .heart-entry:hover { color: #a85669; }
    .welcome-hint { color: var(--muted); font-size: 12px; }
    .petal { position: fixed; z-index: 10; top: -30px; pointer-events: none; color: #d78b94; opacity: .72; animation: fall linear forwards; }
    .celebration-heart { position: fixed; z-index: 15; bottom: -35px; pointer-events: none; color: var(--rose); animation: float-up 2.8s ease-out forwards; }
    @keyframes heartbeat { 0%, 100% { transform: scale(1); } 14% { transform: scale(1.12); } 28% { transform: scale(1); } 42% { transform: scale(1.08); } 70% { transform: scale(1); } }
    @keyframes fall { to { transform: translate3d(var(--drift), 110vh, 0) rotate(620deg); opacity: .08; } }
    @keyframes float-up { to { transform: translate3d(var(--drift), -105vh, 0) rotate(25deg); opacity: 0; } }
    @keyframes reveal { from { opacity: 0; transform: translateY(12px) scale(.98); } to { opacity: 1; transform: none; } }
    @media (max-width: 760px) {
      .site { padding: 0 20px; }
      .topbar { min-height: 66px; }
      .nav { gap: 14px; }
      .nav a { font-size: 11px; }
      .nav a:nth-child(2) { display: none; }
      .hero { min-height: auto; grid-template-columns: 1fr; gap: 32px; padding: 58px 0 50px; }
      .hero-copy-wrap { text-align: center; }
      .hero-copy { margin-left: auto; margin-right: auto; }
      .hero-art { min-height: 340px; max-width: 470px; width: 100%; margin: auto; }
      .section { padding: 50px 0; }
      .gallery { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
      .memory-caption { padding: 10px 11px 12px; font-size: 13px; }
      .countdown-panel { padding: 29px 16px 24px; }
      .timer { gap: 7px; }
      .time-unit { padding: 13px 4px 10px; }
    }
    @media (max-width: 420px) {
      .site { padding: 0 15px; }
      .wordmark { font-size: 16px; }
      .nav { gap: 10px; }
      .nav a { font-size: 10px; }
      .hero-art { min-height: 290px; }
      .gallery { gap: 9px; }
      .section-heading { margin-bottom: 25px; }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { scroll-behavior: auto !important; animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
    }
  </style>
</head>
<body>
  <div class="welcome" id="welcome" role="dialog" aria-modal="true" aria-labelledby="welcomeTitle">
    <div class="welcome-inner">
      <div class="welcome-kicker">A little celebration of us</div>
      <h2 id="welcomeTitle">Happy<br>Anniversary!</h2>
      <p class="welcome-names">Precious Jhulies <span aria-hidden="true">&amp;</span> Juhn Michael</p>
      <button class="heart-entry" id="enterButton" type="button" aria-label="Open our anniversary website">♥</button>
      <div class="welcome-hint">Tap the heart to open</div>
    </div>
  </div>
  <main class="site">
    <header class="topbar">
      <div class="wordmark">P <span>&amp;</span> J</div>
      <nav class="nav" aria-label="Main navigation">
        <a href="#countdown">Our time</a><a href="#memories">Memories</a><a href="#letter">A letter</a><a href="#surprise">Surprise</a>
      </nav>
    </header>
    <section class="hero" aria-labelledby="heroTitle">
      <div class="hero-copy-wrap">
        <div class="eyebrow">December 13 · Together since 2022</div>
        <h1 id="heroTitle">Every day,<br><em>still you.</em></h1>
        <p class="hero-copy">To my favorite person, my sweetest love, and every beautiful chapter still waiting for us.</p>
        <p class="names">Precious Jhulies <span aria-hidden="true">&amp;</span> Juhn Michael</p>
        <button class="primary-button" id="exploreButton" type="button">Explore our memories <span aria-hidden="true">→</span></button>
      </div>
      <div class="hero-art" id="heroArt" aria-label="A heart for our anniversary">
        <span class="hero-heart" aria-hidden="true">♥</span>
        <div class="hero-note">My favorite place is right beside you</div>
      </div>
    </section>
    <section class="section" id="countdown" aria-labelledby="countdownTitle">
      <div class="section-heading">
        <div class="eyebrow">A love that keeps growing</div>
        <h2 id="countdownTitle">Our time, together</h2>
        <p>Every second with you is a little thing worth celebrating.</p>
      </div>
      <div class="countdown-panel">
        <h3 id="nextTitle">Until our next anniversary</h3>
        <div class="timer" aria-live="off">
          <div class="time-unit"><span class="time-value" id="nextDays">0</span><span class="time-label">Days</span></div>
          <div class="time-unit"><span class="time-value" id="nextHours">00</span><span class="time-label">Hours</span></div>
          <div class="time-unit"><span class="time-value" id="nextMinutes">00</span><span class="time-label">Minutes</span></div>
          <div class="time-unit"><span class="time-value" id="nextSeconds">00</span><span class="time-label">Seconds</span></div>
        </div>
        <p class="elapsed">We have shared <strong id="elapsedDays">—</strong> beautiful days since December 13, 2022.</p>
      </div>
    </section>
    <section class="section" id="memories" aria-labelledby="memoriesTitle">
      <div class="section-heading">
        <div class="eyebrow">Little moments, forever ours</div>
        <h2 id="memoriesTitle">A gallery of us</h2>
        <p>Every photo holds a moment I would choose all over again.</p>
      </div>
      <div class="gallery" id="gallery" aria-live="polite"></div>
    </section>
    <section class="section" id="letter" aria-labelledby="letterTitle">
      <div class="section-heading">
        <div class="eyebrow">For you, with all my heart</div>
        <h2 id="letterTitle">A little love letter</h2>
      </div>
      <article class="letter-wrap">
        <div class="letter-top">December 13, always</div>
        <h3>My dearest Precious,</h3>
        <p class="letter-copy" id="letterCopy">Thank you for making ordinary days feel special and for filling my life with warmth, laughter, and so much love. Since December 13, 2022, my favorite memories have had you in them.

I am grateful for every moment we have shared and excited for all the memories still ahead. No matter where life takes us, I will keep choosing you, cheering for you, and loving you with my whole heart.

Happy anniversary, my love. Here is to us, today and always.</p>
        <p class="signature">Forever yours,<br>Juhn Michael</p>
      </article>
    </section>
    <section class="section" id="music" aria-labelledby="musicTitle">
      <div class="section-heading">
        <div class="eyebrow">Press play on a favorite feeling</div>
        <h2 id="musicTitle">Our little soundtrack</h2>
      </div>
      <div class="music-card">
        <div class="music-icon" aria-hidden="true">♫</div>
        <h3>Until I Found You</h3>
        <p id="musicDescription">Stephen Sanchez</p>
        <audio id="songPlayer" controls preload="none" hidden></audio>
        <button class="music-play" id="musicButton" type="button" disabled>Play our song</button>
        <p class="audio-status" id="audioStatus" role="status"></p>
      </div>
    </section>
    <section class="section" id="surprise" aria-labelledby="surpriseTitle">
      <div class="surprise-card">
        <div class="eyebrow">One more thing, my love</div>
        <h2 id="surpriseTitle">A little surprise</h2>
        <p>There is something I want you to know, today and every day.</p>
        <button class="surprise-button" id="surpriseButton" type="button">Open Your Surprise <span aria-hidden="true">♡</span></button>
        <div class="surprise-message" id="surpriseMessage" hidden>You are my favorite hello, my safest place, and the love I will keep choosing. Happy anniversary, Babii. I love you—forever and always. <span aria-hidden="true">♥</span></div>
      </div>
    </section>
    <footer class="footer">
      <span class="footer-heart" aria-hidden="true">♥</span>
      Made with love, just for you.
      <strong>Forever and Always.</strong>
      <span>Precious Jhulies &amp; Juhn Michael · Since December 13, 2022</span>
    </footer>
  </main>
  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="Expanded photograph" tabindex="-1">
    <button class="lightbox-close" id="lightboxClose" type="button" aria-label="Close photograph">×</button>
    <img id="lightboxImage" alt="">
    <div class="lightbox-caption" id="lightboxCaption"></div>
  </div>
  <script>
    "use strict";
    const APP_DATA = /*__APP_DATA__*/;
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const welcome = document.getElementById("welcome");
    const letterCopy = document.getElementById("letterCopy");
    let letterStarted = false;

    function startLetter() {
      if (letterStarted) return;
      letterStarted = true;
      const message = letterCopy.textContent;
      if (reducedMotion) return;
      letterCopy.textContent = "";
      let index = 0;
      const typeNext = function () {
        index += 2;
        letterCopy.textContent = message.slice(0, index);
        if (index < message.length) window.setTimeout(typeNext, 24);
      };
      typeNext();
    }

    function makePetals(count) {
      if (reducedMotion) return;
      for (let i = 0; i < count; i += 1) {
        const petal = document.createElement("span");
        petal.className = "petal";
        petal.textContent = i % 2 ? "♡" : "❀";
        petal.style.left = (Math.random() * 100) + "vw";
        petal.style.setProperty("--drift", ((Math.random() - .5) * 180) + "px");
        petal.style.animationDuration = (5 + Math.random() * 5) + "s";
        petal.style.animationDelay = (Math.random() * 2) + "s";
        petal.style.fontSize = (12 + Math.random() * 13) + "px";
        document.body.appendChild(petal);
        window.setTimeout(function () { petal.remove(); }, 12500);
      }
    }

    document.getElementById("enterButton").addEventListener("click", function () {
      welcome.classList.add("is-leaving");
      window.setTimeout(function () { welcome.style.display = "none"; }, 850);
      startLetter();
      makePetals(16);
    });

    document.getElementById("exploreButton").addEventListener("click", function () {
      document.getElementById("memories").scrollIntoView({ behavior: reducedMotion ? "auto" : "smooth" });
    });

    const gallery = document.getElementById("gallery");
    const heroArt = document.getElementById("heroArt");
    if (APP_DATA.photos.length === 0) {
      const empty = document.createElement("div");
      empty.className = "empty-gallery";
      empty.innerHTML = "<span aria-hidden='true'>♡</span>Your favorite moments will look lovely here.<br>Add photos above to create your gallery.";
      gallery.appendChild(empty);
    } else {
      const heroImage = document.createElement("img");
      heroImage.src = APP_DATA.photos[0].src;
      heroImage.alt = "A favorite photograph of Precious and Juhn";
      heroImage.onload = function () { heroArt.classList.add("has-photo"); };
      heroArt.appendChild(heroImage);
      APP_DATA.photos.forEach(function (photo, index) {
        const caption = photo.caption || ("A moment to treasure " + (index + 1));
        const card = document.createElement("button");
        card.className = "memory-card";
        card.type = "button";
        card.setAttribute("aria-label", "View photograph: " + caption);
        const image = document.createElement("img");
        image.src = photo.src;
        image.alt = caption;
        image.loading = "lazy";
        const label = document.createElement("span");
        label.className = "memory-caption";
        label.textContent = caption;
        card.appendChild(image);
        card.appendChild(label);
        card.addEventListener("click", function () { openLightbox(photo.src, caption); });
        gallery.appendChild(card);
      });
    }

    const lightbox = document.getElementById("lightbox");
    function openLightbox(src, caption) {
      document.getElementById("lightboxImage").src = src;
      document.getElementById("lightboxCaption").textContent = caption;
      lightbox.classList.add("open");
      lightbox.focus();
    }
    function closeLightbox() {
      lightbox.classList.remove("open");
      document.getElementById("lightboxImage").removeAttribute("src");
    }
    document.getElementById("lightboxClose").addEventListener("click", closeLightbox);
    lightbox.addEventListener("click", function (event) {
      if (event.target === lightbox) closeLightbox();
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeLightbox();
    });

    function updateCountdown() {
      const now = new Date();
      const start = new Date(2022, 11, 13, 0, 0, 0);
      const elapsed = Math.max(0, now.getTime() - start.getTime());
      document.getElementById("elapsedDays").textContent = Math.floor(elapsed / 86400000).toLocaleString();
      let next = new Date(now.getFullYear(), 11, 13, 0, 0, 0);
      if (next.getTime() <= now.getTime()) next = new Date(now.getFullYear() + 1, 11, 13, 0, 0, 0);
      let remaining = Math.max(0, next.getTime() - now.getTime());
      const days = Math.floor(remaining / 86400000);
      remaining %= 86400000;
      const hours = Math.floor(remaining / 3600000);
      remaining %= 3600000;
      const minutes = Math.floor(remaining / 60000);
      const seconds = Math.floor((remaining % 60000) / 1000);
      document.getElementById("nextDays").textContent = days;
      document.getElementById("nextHours").textContent = String(hours).padStart(2, "0");
      document.getElementById("nextMinutes").textContent = String(minutes).padStart(2, "0");
      document.getElementById("nextSeconds").textContent = String(seconds).padStart(2, "0");
      document.getElementById("nextTitle").textContent = days === 0 && hours === 0 && minutes === 0 && seconds === 0
        ? "Happy anniversary, my love!"
        : "Until our next anniversary";
    }
    updateCountdown();
    window.setInterval(updateCountdown, 1000);

    if (APP_DATA.audio) {
      const player = document.getElementById("songPlayer");
      const playButton = document.getElementById("musicButton");
      player.src = APP_DATA.audio;
      player.hidden = false;
      playButton.disabled = false;
      document.getElementById("musicDescription").textContent = "Stephen Sanchez · Playback starts when you press play.";
      playButton.addEventListener("click", function () {
        if (player.paused) {
          player.play().then(function () {
            playButton.textContent = "Pause our song";
            document.getElementById("audioStatus").textContent = "";
          }).catch(function () {
            document.getElementById("audioStatus").textContent = "The song could not be played. Try the built-in audio controls.";
          });
        } else {
          player.pause();
          playButton.textContent = "Play our song";
        }
      });
      player.addEventListener("play", function () { playButton.textContent = "Pause our song"; });
      player.addEventListener("pause", function () { playButton.textContent = "Play our song"; });
      player.addEventListener("error", function () {
        document.getElementById("audioStatus").textContent = "This MP3 could not be loaded.";
      });
    }

    document.getElementById("surpriseButton").addEventListener("click", function () {
      const message = document.getElementById("surpriseMessage");
      message.hidden = false;
      this.textContent = "A little promise, always ♥";
      this.disabled = true;
      if (!reducedMotion) {
        for (let i = 0; i < 28; i += 1) {
          const heart = document.createElement("span");
          heart.className = "celebration-heart";
          heart.textContent = i % 3 === 0 ? "♡" : "♥";
          heart.style.left = (Math.random() * 100) + "vw";
          heart.style.setProperty("--drift", ((Math.random() - .5) * 150) + "px");
          heart.style.animationDelay = (Math.random() * .8) + "s";
          heart.style.fontSize = (14 + Math.random() * 24) + "px";
          document.body.appendChild(heart);
          window.setTimeout(function () { heart.remove(); }, 4000);
        }
      }
    });

    if ("IntersectionObserver" in window) {
      const letterObserver = new IntersectionObserver(function (entries) {
        if (entries.some(function (entry) { return entry.isIntersecting; })) {
          startLetter();
          letterObserver.disconnect();
        }
      }, { threshold: .35 });
      letterObserver.observe(letterCopy);
    }
  </script>
</body>
</html>"""


def image_mime(data: bytes) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def valid_mp3(data: bytes) -> bool:
    return data.startswith(b"ID3") or (
        len(data) >= 2 and data[0] == 0xFF and data[1] & 0xE0 == 0xE0
    )


def safe_json(value: object) -> str:
    return (
        json.dumps(value, ensure_ascii=True)
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def load_photos(uploads: list) -> list[dict[str, str]]:
    if len(uploads) > MAX_PHOTOS:
        st.error(f"Please choose no more than {MAX_PHOTOS} photos.")
        return []

    photos = []
    total_bytes = 0
    for upload in uploads:
        data = upload.getvalue()
        mime = image_mime(data)
        if mime is None:
            st.error(f"{html.escape(upload.name)} is not a supported JPEG, PNG, or WebP image.")
            continue
        if len(data) > MAX_PHOTO_BYTES:
            st.error(f"{html.escape(upload.name)} is larger than the 5 MB per-photo limit.")
            continue
        total_bytes += len(data)
        if total_bytes > MAX_TOTAL_PHOTO_BYTES:
            st.error("The selected photos exceed the 20 MB total limit. Remove some files and try again.")
            return []
        photos.append(
            {
                "src": f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}",
                "name": upload.name,
            }
        )
    return photos


def load_audio(upload) -> str | None:
    if upload is None:
        return None
    data = upload.getvalue()
    if len(data) > MAX_AUDIO_BYTES:
        st.error("The MP3 is larger than the 15 MB limit.")
        return None
    if not valid_mp3(data):
        st.error("The audio file does not appear to be a valid MP3.")
        return None
    return f"data:audio/mpeg;base64,{base64.b64encode(data).decode('ascii')}"


def load_local_photos(directory: str) -> list[dict[str, str]]:
    photos = []
    total_bytes = 0

    if not os.path.isdir(directory):
        return photos

    def photo_sort_key(filename: str) -> tuple[int, object]:
        stem, _ = os.path.splitext(filename)
        return (0, int(stem)) if stem.isdigit() else (1, filename.lower())

    for filename in sorted(os.listdir(directory), key=photo_sort_key):
        path = os.path.join(directory, filename)
        if not os.path.isfile(path):
            continue
        with open(path, "rb") as photo_file:
            data = photo_file.read()
        mime = image_mime(data)
        if mime is None:
            continue
        if len(data) > MAX_PHOTO_BYTES:
            continue
        total_bytes += len(data)
        if total_bytes > MAX_TOTAL_PHOTO_BYTES:
            break
        photos.append(
            {
                "src": f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}",
                "name": filename,
            }
        )
        if len(photos) == MAX_PHOTOS:
            break
    return photos


def main() -> None:
    st.set_page_config(
        page_title="Happy Anniversary, Precious & Juhn",
        page_icon="💗",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(
        """
        <style>
          [data-testid="stAppViewContainer"] { background: #fff4f5; }
          [data-testid="stMainBlockContainer"] { max-width: 1240px; padding-top: 1.5rem; }
          #MainMenu, footer, header { visibility: hidden; }
          [data-testid="stExpander"] { border-color: #e8adb7; border-radius: 12px; }
          [data-testid="stFileUploader"] { background: rgba(255,255,255,.65); border-radius: 10px; }
          [data-testid="stFileUploaderDropzone"] svg { display: none; }
          .stCaption { color: #785158; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.title("A little love, made timeless")
    st.caption("A celebration for Precious Jhulies & Juhn Michael · December 13, 2022")

    photos = load_local_photos("assets/photos")
    audio_src = None
    audio_path = "assets/music/until-i-found-you.mp3"
    if os.path.isfile(audio_path):
        with open(audio_path, "rb") as audio_file:
            audio_data = audio_file.read()
        if valid_mp3(audio_data):
            audio_src = f"data:audio/mpeg;base64,{base64.b64encode(audio_data).decode('ascii')}"
    app_data = {"photos": photos, "audio": audio_src}
    page = PAGE.replace("/*__APP_DATA__*/", safe_json(app_data))
    components.html(page, height=3500 + min(len(photos), MAX_PHOTOS) * 115, scrolling=False)


if __name__ == "__main__":
    main()
