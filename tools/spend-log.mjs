#!/usr/bin/env node
// Checks spend_log.json, the list of purchases made with the owner's "Reinvestment" card.
// Reads only. Exits 1 with plain words if a rule in .claude/rules/money.md ("Reinvestment card") is broken.
//   node tools/spend-log.mjs            check the file
//   node tools/spend-log.mjs --can 12.50   say whether a payment of £12.50 is allowed right now
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');

export function checkLog(raw) {
  const faults = [];
  // Nothing that looks like card details: a run of 12 or more digits (spaces or dashes allowed), or the words for them.
  if (/(?:\d[ -]?){12,}/.test(raw)) faults.push('The file holds a long run of digits that could be a card number. Take it out.');
  if (/"[^"]*(cvv|cvc|security_code|card_number|expiry)[^"]*"\s*:/i.test(raw)) faults.push('The file has a field for card details. Card details never go in this file.');
  let log;
  try { log = JSON.parse(raw); } catch (e) { return ['spend_log.json is not valid JSON: ' + e.message]; }
  const limit = log.rules && log.rules.ask_first_above_gbp;
  if (limit !== 100) faults.push('rules.ask_first_above_gbp must be 100 (the owner\'s rule). Only his own words change it.');
  const bal = log.pot ? log.pot.balance_gbp : undefined;
  if (!(bal === null || (typeof bal === 'number' && bal >= 0))) faults.push('pot.balance_gbp must be a figure the owner gave, or null while it is not known.');
  if (!Array.isArray(log.entries)) return faults.concat('entries must be a list.');
  log.entries.forEach((e, i) => {
    const n = 'Line ' + (i + 1);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(e.date || '')) faults.push(n + ': date must look like 2026-12-03.');
    if (!e.merchant) faults.push(n + ': merchant is missing.');
    if (!e.what_for) faults.push(n + ': what_for is missing.');
    if (!e.venture) faults.push(n + ': venture is missing.');
    if (!(typeof e.amount_gbp === 'number' && e.amount_gbp > 0)) faults.push(n + ': amount_gbp must be a figure above 0.');
    if (!(typeof e.pot_balance_after_gbp === 'number')) faults.push(n + ': pot_balance_after_gbp is missing.');
    else if (e.pot_balance_after_gbp < 0) faults.push(n + ': the pot went below £0.00. A payment may never be bigger than the pot.');
    if (e.amount_gbp > 100 && !e.approved_by_owner) faults.push(n + ': over £100.00 with no approved_by_owner. The owner must say yes first.');
  });
  return faults;
}

// Is a payment of this size allowed right now? Returns { ok, why }.
export function canSpend(log, amount) {
  if (!(amount > 0)) return { ok: false, why: 'Give the whole price as a figure above 0.' };
  const bal = log.pot && log.pot.balance_gbp;
  if (typeof bal !== 'number') return { ok: false, why: 'The pot balance is not known. Ask the owner for it before buying anything with this card.' };
  if (amount > bal) return { ok: false, why: `£${amount.toFixed(2)} is more than the £${bal.toFixed(2)} in the pot. Do not buy it, and do not split it up.` };
  if (amount > 100) return { ok: true, needs_yes: true, why: `£${amount.toFixed(2)} fits the pot (£${bal.toFixed(2)}) but is over £100.00: ask the owner and wait for his yes first.` };
  return { ok: true, needs_yes: false, why: `£${amount.toFixed(2)} fits the pot (£${bal.toFixed(2)}) and is £100.00 or less. Pay with a payment method the owner has already saved on a lab account, or he types the card details at the checkout. Never type them yourself.` };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const raw = readFileSync(join(root, 'spend_log.json'), 'utf8');
  const faults = checkLog(raw);
  if (faults.length) { console.error('Spend log check failed:\n- ' + faults.join('\n- ')); process.exit(1); }
  const log = JSON.parse(raw);
  const i = process.argv.indexOf('--can');
  if (i > -1) {
    const r = canSpend(log, Number(process.argv[i + 1]));
    console.log((r.ok ? (r.needs_yes ? 'ASK FIRST: ' : 'ALLOWED: ') : 'NOT ALLOWED: ') + r.why);
    process.exit(r.ok ? 0 : 1);
  }
  const bal = log.pot.balance_gbp;
  console.log(`Spend log: ${log.entries.length} payments. Reinvestment pot: ${typeof bal === 'number' ? '£' + bal.toFixed(2) + ' (as of ' + log.pot.balance_as_of + ')' : 'balance not known yet, so nothing may be bought with the card'}.`);
}
