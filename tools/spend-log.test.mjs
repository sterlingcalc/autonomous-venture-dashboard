import { test } from 'node:test';
import assert from 'node:assert/strict';
import { checkLog, canSpend } from './spend-log.mjs';

const base = (entries = [], balance = null) => ({ rules: { ask_first_above_gbp: 20 }, pot: { balance_gbp: balance }, entries });
const line = (o = {}) => ({ date: '2026-12-04', merchant: 'Shop', amount_gbp: 5, what_for: 'an address', venture: 'lab', pot_balance_after_gbp: 10, ...o });
const check = (o) => checkLog(JSON.stringify(o));

test('an empty log with an unknown balance passes', () => assert.deepEqual(check(base()), []));
test('a good line passes', () => assert.deepEqual(check(base([line()], 10)), []));
test('over £20 with no yes fails', () => assert.equal(check(base([line({ amount_gbp: 20.01 })], 10)).length, 1));
test('exactly £20 needs no yes', () => assert.deepEqual(check(base([line({ amount_gbp: 20 })], 10)), []));
test('over £20 with a yes passes', () => assert.deepEqual(check(base([line({ amount_gbp: 30, approved_by_owner: '2026-12-04T10:00:00Z' })], 10)), []));
test('a pot below zero fails', () => assert.equal(check(base([line({ pot_balance_after_gbp: -1 })], 0)).length, 1));
test('a long run of digits fails', () => assert.ok(check(base([line({ what_for: 'card 1234 5678 9012 3456' })], 10)).length >= 1));
test('a field for card details fails', () => assert.ok(check({ ...base(), card_number: 'x' }).length >= 1));
test('a changed limit fails', () => assert.equal(check({ ...base(), rules: { ask_first_above_gbp: 50 } }).length, 1));
test('nothing may be bought while the balance is unknown', () => assert.equal(canSpend(base(), 5).ok, false));
test('more than the pot is refused', () => assert.equal(canSpend(base([], 10), 10.01).ok, false));
test('over £20 inside the pot needs a yes', () => assert.deepEqual([canSpend(base([], 50), 25).ok, canSpend(base([], 50), 25).needs_yes], [true, true]));
test('£20 or less inside the pot is allowed', () => assert.equal(canSpend(base([], 50), 20).needs_yes, false));
