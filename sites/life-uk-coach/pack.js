/* Opens the Pass Pack for a buyer. The link a buyer is sent to after paying ends in ?k= and a key. The key
   unlocks the tests in this browser and is remembered here, so the page opens again later. Nothing is sent anywhere. */
(function () {
  'use strict';
  var P = window.LUC_PACK, box = document.getElementById('open'), quiz = document.getElementById('quiz');
  if (!P || !box) return;
  var esc = window.LUC.esc;
  function show(h) { box.innerHTML = h; }
  function hex(h) { var a = new Uint8Array(h.length / 2); for (var i = 0; i < a.length; i++) a[i] = parseInt(h.substr(i * 2, 2), 16); return a; }
  var HELP = '<p>If you have paid and cannot open your pack, reply to your payment receipt email and we will put it right or give you your money back.</p>';
  var m = /[?&#]k=([0-9a-fA-F]{64})(?![0-9a-fA-F])/.exec(location.search + location.hash), k = m ? m[1].toLowerCase() : null, fresh = !!k;
  try { if (!k) k = localStorage.getItem(P.store); } catch (x) { }
  if (!k || !P.bank) { show('<div class="result warn"><p class="big">This page opens after you pay</p><p>You are sent here straight after paying, by a link that unlocks your tests. This visit did not come from that link.</p>' + HELP + '<p><a href="../">See what is in the Pass Pack</a></p></div>'); return; }
  if (!window.crypto || !crypto.subtle || !window.fetch) { show('<div class="result warn"><p class="big">This browser is too old to open the pack</p><p>Please open this same link in an up-to-date browser, such as Chrome, Edge, Safari or Firefox.</p>' + HELP + '</div>'); return; }
  show('<p>Opening your pack. This takes a few seconds.</p>');
  function get(file, key) {
    return fetch(file, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw new Error('net'); return r.arrayBuffer(); }).then(function (buf) {
      return crypto.subtle.decrypt({ name: 'AES-GCM', iv: new Uint8Array(buf, 0, 12) }, key, new Uint8Array(buf, 12)).catch(function () { throw new Error('key'); });
    });
  }
  crypto.subtle.importKey('raw', hex(k), 'AES-GCM', false, ['decrypt']).then(function (key) {
    return Promise.all([get(P.bank, key), P.notes && P.notes.file ? get(P.notes.file, key) : null]);
  }).then(function (got) {
    try { localStorage.setItem(P.store, k); } catch (x) { }
    var bank = JSON.parse(new TextDecoder().decode(got[0]));
    var notes = got[1] ? URL.createObjectURL(new Blob([got[1]], { type: 'application/pdf' })) : null;
    function menu() {
      quiz.innerHTML = '';
      var h = '<div class="result"><p class="big">Thank you. Your Pass Pack is open.</p><p><b>Bookmark this page now.</b> It is your way back in, on any phone or computer. Please do not share the link.</p></div>';
      h += '<h2>Your practice tests</h2><div class="cards">';
      bank.tests.forEach(function (t, i) {
        var b = null; try { b = localStorage.getItem('luc-best-pack-' + (i + 1)); } catch (x) { }
        h += '<a class="card" href="#" data-t="' + i + '"><b>Pass Pack test ' + (i + 1) + '</b><span>24 questions' + (b !== null ? '. Best so far: ' + esc(b) + ' out of 24' : '') + '</span></a>';
      });
      h += '</div>';
      if (notes) h += '<h2>Your revision notes</h2><p><a class="btn" href="' + notes + '" download="' + esc(P.notes.name) + '">Save the revision notes (PDF)</a></p><p class="small">' + esc(String(P.notes.pages)) + ' pages to read or print.</p>';
      h += HELP;
      show(h);
      [].forEach.call(box.querySelectorAll('a[data-t]'), function (a) {
        a.onclick = function (ev) {
          ev.preventDefault();
          var i = +a.getAttribute('data-t');
          show('<p><a href="#" id="back">Back to all my tests</a></p>');
          document.getElementById('back').onclick = function (e2) { e2.preventDefault(); menu(); };
          window.LUC.start(quiz, { id: 'pack-' + (i + 1), title: 'Pass Pack test ' + (i + 1), pass: P.pass, minutes: P.minutes, qs: bank.tests[i] });
        };
      });
    }
    menu();
  }).catch(function (err) {
    if (err && err.message === 'key') { try { if (!fresh) localStorage.removeItem(P.store); } catch (x) { } show('<div class="result bad"><p class="big">This link did not open the pack</p><p>The address may have been cut short when it was copied. Open the page again from the link you were given after paying.</p>' + HELP + '</div>'); }
    else show('<div class="result warn"><p class="big">The pack did not load</p><p>Check your internet connection and load this page again.</p>' + HELP + '</div>');
  });
})();
