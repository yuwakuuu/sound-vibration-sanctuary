/* Sound Vibration Sanctuary: the small bits of behaviour the page needs. Everything still reads and works without it. */
(function () {
  'use strict';

  // Mobile menu
  var header = document.querySelector('.site-header');
  var toggle = document.querySelector('.nav-toggle');
  if (header && toggle) {
    var setOpen = function (open) {
      header.classList.toggle('nav-open', open);
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? 'Close the menu' : 'Open the menu');
    };
    toggle.addEventListener('click', function () { setOpen(!header.classList.contains('nav-open')); });
    header.addEventListener('click', function (e) { if (e.target.closest('.menu a')) setOpen(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setOpen(false); });
  }

  // "Book this" buttons pick the session in the form
  var select = document.getElementById('f-session');
  document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-book]');
    if (!a || !select) return;
    var want = a.getAttribute('data-book');
    for (var i = 0; i < select.options.length; i++) {
      if (select.options[i].text === want) { select.selectedIndex = i; break; }
    }
  });

  // Forms: they open an email to the sanctuary once its address is set, either in data-email on the <form> or once
  // for the whole site as "rsvpEmail" in data/config.json (the same setting the RSVP calendar uses), and offer the
  // same message as a ready-made text to her phone. Until the address is set they offer only the text, so no message
  // is ever silently lost. Linda texts people, so the phone number is required and the email is optional.
  var SHOP_PHONE = '480-265-6136';
  // A US phone number as people type it; returns it as 480-265-6136, or '' when it isn't one. The same rule as
  // B.usPhone in booking.js (keep the two in step; a test checks they match).
  function usPhone(raw) {
    var t = String(raw || '').trim();
    if (!/^\+?[\d\s().-]+$/.test(t)) return '';
    var d = t.replace(/\D/g, '');
    if (d.length === 11 && d.charAt(0) === '1') d = d.slice(1);
    if (!/^[2-9]\d{2}[2-9]\d{6}$/.test(d) || /^(\d)\1{9}$/.test(d) || /^[2-9]11|^\d{3}[2-9]11/.test(d)) return '';
    return d.slice(0, 3) + '-' + d.slice(3, 6) + '-' + d.slice(6);
  }
  var siteEmail = '';
  if (window.fetch) {
    fetch('data/config.json', { cache: 'no-cache' })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        var e = String(j.rsvpEmail || '').trim();
        siteEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e) ? e : '';
      })
      .catch(function () {});
  }
  // The status line under a form, with an optional link at the end (built as elements, so nothing typed becomes HTML)
  function status(form, text, link) {
    var s = form.querySelector('.form-status');
    if (!s) return;
    s.textContent = text;
    if (!link) return;
    var a = document.createElement('a');
    a.href = link.href;
    a.textContent = link.text;
    s.appendChild(a);
    s.appendChild(document.createTextNode('.'));
  }
  function wire(form, subject, body) {
    if (!form) return;
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = form.querySelector('[name=name]');
      if (name && !name.value.trim()) { status(form, 'Please tell us your name.'); name.focus(); return; }
      var phone = form.querySelector('[name=phone]');
      if (phone && !usPhone(phone.value)) {
        status(form, phone.value.trim() ? 'Please check your phone number: 10 digits, area code first.' : 'Please enter your mobile number, so we can text you.');
        phone.focus();
        return;
      }
      var email = form.querySelector('input[type=email]');
      if (email && email.value.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value.trim())) {
        status(form, 'That email address doesn’t look right. Please fix it, or leave it empty: it’s optional.');
        email.focus();
        return;
      }
      var text = body(form);
      var sms = { href: 'sms:+1' + SHOP_PHONE.replace(/\D/g, '') + '?&body=' + encodeURIComponent(text), text: 'text it to ' + SHOP_PHONE };
      var to = (form.getAttribute('data-email') || '').trim() || siteEmail;
      if (!to) {
        status(form, 'Thank you! Online messages are not connected yet, so please ', sms);
        return;
      }
      window.location.href = 'mailto:' + to + '?subject=' + encodeURIComponent(subject(form)) + '&body=' + encodeURIComponent(text);
      status(form, 'Thank you! Your email app is opening with your message ready to send. Or ', sms);
    });
  }
  var val = function (form, n) { var f = form.querySelector('[name=' + n + ']'); return f ? f.value.trim() : ''; };
  var line = function (label, v) { return v ? '\n' + label + ': ' + v : ''; };   // left out when empty (the email is optional)
  var texts = function (form) { var c = form.querySelector('[name=texts]'); return c && c.checked; };
  wire(document.getElementById('book-form'),
    function (f) { return 'Booking request: ' + val(f, 'session'); },
    function (f) {
      return 'Name: ' + val(f, 'name') + '\nPhone: ' + usPhone(val(f, 'phone')) + line('Email', val(f, 'email')) +
        '\nInterested in: ' + val(f, 'session') +
        '\nAnnouncement texts: ' + (texts(f) ? 'yes, agreed on the website' : 'no') + '\n\n' + val(f, 'message');
    });
  wire(document.getElementById('news-form'),
    function () { return 'Please add me to the text list'; },
    function (f) {
      return 'Please add me to the Sound Vibration Sanctuary text list for announcements.\nPhone: ' + usPhone(val(f, 'phone')) +
        line('Email', val(f, 'email')) + '\nI agreed on the website to receive text messages and announcements from ' +
        'Sound Vibration Sanctuary (message and data rates may apply; reply STOP to opt out).';
    });

  // "Hear a singing bowl": a soft bowl tone made in the browser (no sound files), only when asked
  var bowl = document.getElementById('bowl');
  var ctx = null;
  if (bowl) {
    bowl.addEventListener('click', function () {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      ctx = ctx || new AC();
      if (ctx.state === 'suspended') ctx.resume();
      var now = ctx.currentTime, base = 262;
      var out = ctx.createGain();
      out.gain.setValueAtTime(0.0001, now);
      out.gain.exponentialRampToValueAtTime(0.32, now + 0.04);
      out.gain.exponentialRampToValueAtTime(0.0001, now + 9);
      out.connect(ctx.destination);
      [[1, 1], [1.004, 0.6], [2.71, 0.35], [5.15, 0.12]].forEach(function (p) {
        var o = ctx.createOscillator(), g = ctx.createGain();
        o.type = 'sine';
        o.frequency.value = base * p[0];
        g.gain.value = p[1] * 0.4;
        o.connect(g); g.connect(out);
        o.start(now); o.stop(now + 9.2);
      });
      bowl.classList.remove('ringing');
      void bowl.offsetWidth;
      bowl.classList.add('ringing');
    });
  }
})();
