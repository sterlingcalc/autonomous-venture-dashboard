/* The test engine for Life UK Coach. No cookies, nothing is sent anywhere: scores stay in this browser.
   A page sets window.LUC_TEST = {id, title, pass, minutes, qs:[{q,o,a,why,c}], next:{href,label}, pack:{href,on,price}}
   and has <div id="quiz">. The Pass Pack page calls LUC.start(el, test) itself. */
(function () {
  'use strict';
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function same(a, b) { return a.length === b.length && a.every(function (v, i) { return v === b[i]; }); }
  function best(id, score) {
    try {
      var k = 'luc-best-' + id, old = parseInt(localStorage.getItem(k), 10);
      if (score !== undefined && (isNaN(old) || score > old)) { localStorage.setItem(k, String(score)); return score; }
      return isNaN(old) ? null : old;
    } catch (e) { return null; }
  }

  function start(el, T) {
    var qs = T.qs, n = qs.length, mode, i, picks, timer, left, shown;
    var plain = document.getElementById('plain');

    function intro() {
      clearInterval(timer);
      var b = best(T.id), h = '<p class="qtext">' + esc(T.title) + ': ' + n + ' questions</p>';
      if (b !== null) h += '<p class="small">Your best score here so far: ' + b + ' out of ' + n + '.</p>';
      h += '<div class="row"><button class="btn" data-m="practice">Practice mode</button>';
      if (T.minutes) h += '<button class="btn alt" data-m="exam">Exam mode (' + T.minutes + ' minutes)</button>';
      h += '</div><p class="small">Practice mode shows the answer and why after each question.' + (T.minutes ? ' Exam mode is like the real test: a clock, and your result at the end.' : '') + '</p>';
      el.innerHTML = h;
      [].forEach.call(el.querySelectorAll('button[data-m]'), function (btn) {
        btn.onclick = function () { begin(btn.getAttribute('data-m')); };
      });
    }

    function begin(m) {
      mode = m; i = 0; picks = qs.map(function () { return []; }); shown = false;
      if (plain) plain.style.display = 'none';
      if (mode === 'exam') {
        left = T.minutes * 60;
        timer = setInterval(function () {
          left--;
          var c = el.querySelector('.clock');
          if (c) c.textContent = clock();
          if (left <= 0) finish(true);
        }, 1000);
      }
      draw();
      try { el.scrollIntoView({ block: 'start' }); } catch (e) { }
    }

    function clock() { var m = Math.floor(left / 60), s = left % 60; return m + ':' + (s < 10 ? '0' : '') + s + ' left'; }

    function draw() {
      var Q = qs[i], multi = Q.a.length > 1, done = shown && mode === 'practice';
      var h = '<div class="qtop"><span>Question ' + (i + 1) + ' of ' + n + '</span><span class="clock">' + (mode === 'exam' ? clock() : esc(Q.c || '')) + '</span></div>';
      h += '<div class="bar"><i style="width:' + Math.round(i / n * 100) + '%"></i></div>';
      h += '<p class="qtext">' + esc(Q.q) + '</p>';
      Q.o.forEach(function (o, k) {
        var cls = 'opt';
        if (done) { if (Q.a.indexOf(k) >= 0) cls += ' right'; else if (picks[i].indexOf(k) >= 0) cls += ' wrong'; }
        else if (picks[i].indexOf(k) >= 0) cls += ' sel';
        h += '<button class="' + cls + '" data-k="' + k + '"' + (done ? ' disabled' : '') + '>' + esc(o) + '</button>';
      });
      if (done) {
        var ok = same(picks[i].slice().sort(), Q.a);
        h += '<div class="why ' + (ok ? 'ok' : 'no') + '"><b>' + (ok ? 'Correct.' : 'Not quite.') + '</b> ' + esc(Q.why) + '</div>';
        h += '<div class="row"><button class="btn" data-go="next">' + (i + 1 < n ? 'Next question' : 'See my result') + '</button></div>';
      } else {
        h += '<div class="row">';
        if (mode === 'exam' && i > 0) h += '<button class="btn alt" data-go="back">Back</button>';
        if (multi || mode === 'exam') h += '<button class="btn" data-go="ok"' + (picks[i].length === Q.a.length ? '' : ' disabled style="opacity:.5"') + '>' + (mode === 'exam' ? (i + 1 < n ? 'Next question' : 'Finish the test') : 'Check my answer') + '</button>';
        h += '</div>';
        if (multi) h += '<p class="small">Choose two answers.</p>';
      }
      el.innerHTML = h;
      [].forEach.call(el.querySelectorAll('button[data-k]'), function (btn) {
        btn.onclick = function () {
          var k = +btn.getAttribute('data-k'), p = picks[i], at = p.indexOf(k);
          if (multi) { if (at >= 0) p.splice(at, 1); else if (p.length < Q.a.length) p.push(k); }
          else picks[i] = [k];
          if (!multi && mode === 'practice') { shown = true; }
          draw();
        };
      });
      [].forEach.call(el.querySelectorAll('button[data-go]'), function (btn) {
        btn.onclick = function () {
          var g = btn.getAttribute('data-go');
          if (g === 'back') { i--; draw(); return; }
          if (g === 'ok' && mode === 'practice') { shown = true; draw(); return; }
          shown = false;
          if (i + 1 < n) { i++; draw(); } else finish(false);
        };
      });
    }

    function finish(timeUp) {
      clearInterval(timer);
      var score = 0, wrong = [];
      qs.forEach(function (Q, k) { if (same(picks[k].slice().sort(), Q.a)) score++; else wrong.push(k); });
      best(T.id, score);
      var h = '';
      if (timeUp) h += '<p class="why no"><b>Time is up.</b></p>';
      if (T.pass) {
        var ok = score >= T.pass;
        h += '<p class="score ' + (ok ? 'pass' : 'fail') + '">' + score + ' out of ' + n + ': ' + (ok ? 'a pass' : 'not a pass yet') + '</p>';
        h += '<p>The pass mark is ' + T.pass + ' out of ' + n + ' (75%). ' + (ok ? 'Well done. Try another test to make sure it was not luck.' : 'Read the explanations below, then try again.') + '</p>';
      } else h += '<p class="score">' + score + ' out of ' + n + '</p>';
      h += '<div class="row"><button class="btn alt" data-go="again">Try this one again</button>';
      if (T.next) h += '<a class="btn" href="' + esc(T.next.href) + '">' + esc(T.next.label) + '</a>';
      h += '</div>';
      if (T.pack && T.pack.on) h += '<div class="packbox"><h3>' + (T.pass && score >= T.pass ? 'Passed this one? Make sure it was not luck.' : 'Want more practice before the real test?') + '</h3><p>The free tests on this site are a start. <b>The Pass Pack adds ' + esc(T.pack.adds || 'more full practice tests and printable revision notes') + '</b></p><p><a class="btn" data-count="result-pack" href="' + esc(T.pack.href) + '">See the Pass Pack, ' + esc(T.pack.price) + '</a></p><p class="small">One payment. No subscription.</p></div>';
      if (wrong.length) {
        h += '<h3>The ones to look at again</h3><ol class="review">';
        wrong.forEach(function (k) {
          var Q = qs[k];
          h += '<li><b>' + esc(Q.q) + '</b><br>Answer: ' + Q.a.map(function (x) { return esc(Q.o[x]); }).join(' and ') + '.<br><span class="small">' + esc(Q.why) + '</span></li>';
        });
        h += '</ol>';
      } else h += '<p>Every answer right.</p>';
      el.innerHTML = h;
      var again = el.querySelector('button[data-go="again"]');
      if (again) again.onclick = intro;
      try { el.scrollIntoView({ block: 'start' }); } catch (e) { }
    }

    intro();
  }

  window.LUC = { start: start, esc: esc };
  var el = document.getElementById('quiz');
  if (el && window.LUC_TEST) start(el, window.LUC_TEST);
})();
