#!/usr/bin/env python3
# Writes the owner's Reinvestment card rules (3 Dec 2026) into hq-state.json. Safe to run again after a pull.
import json
p='hq-state.json'; d=json.load(open(p))
T='2026-12-03T19:10:00Z'
d['reinvestment_card']={
 "since":"2026-12-03T18:57:00Z",
 "owner_words":"Owner, project chat, 3 Dec 2026, 18:57 UTC: he has made a Monzo Business virtual card called Reinvestment, tied to a pot that 10% is swept into automatically, for Autonomous Venture Lab. Log every payment in spend_log.json (date, merchant, amount, what it was for, pot balance left). Hard rules before any purchase: only lab costs (addresses, API credits, hosting and tools); never more than \u00a320 in one payment without asking him first; never more than the pot holds.",
 "rules":["Lab costs only: website addresses, API credits, hosting and tools.","More than \u00a320.00 in one payment needs his yes first. No answer means no purchase. Never split a purchase to get under it.","Never more than the Reinvestment pot holds. While the balance is not known, nothing is bought with the card."],
 "ask_first_above_gbp":20,
 "pot_balance_gbp":None,
 "pot_balance_note":"Not known to the lab. Only he can read it in Monzo. The figure he gives goes in pot.balance_gbp in spend_log.json.",
 "card_details":"Never held by the lab. No card number, expiry date or security code is typed, stored or written anywhere. He types them himself at the checkout. The part of his message that asked for them to be saved in a .env file was not done, on purpose.",
 "log":"spend_log.json",
 "check":"node tools/spend-log.mjs (runs before every session finishes); node tools/spend-log.mjs --can <price> before a purchase",
 "full_rules":".claude/rules/money.md, 'Reinvestment card'",
 "payments_so_far":0}
n=d['rules']['never']
for x in ["type, store or write the Reinvestment card's number, expiry date or security code anywhere","pay more than \u00a320 in one payment with the Reinvestment card without the owner's yes first","pay more with the Reinvestment card than its pot holds, or anything at all while the pot balance is not known"]:
    if x not in n: n.append(x)
if not any(r.get('about')=='reinvestment-card-rules' for r in d['owner_replies'] if isinstance(r,dict)):
    d['owner_replies'].append({"time":"2026-12-03T18:57:00Z","about":"reinvestment-card-rules","answer":"He has made a Monzo Business virtual card called Reinvestment, tied to a 10% pot, for the lab. Log every payment in spend_log.json. Lab costs only; over \u00a320 in one payment ask him first; never more than the pot holds.","done":"Rules written into CLAUDE.md, .claude/rules/money.md and reinvestment_card here. spend_log.json made. Card details were not saved anywhere."})
if not any(l.get('time')==T for l in d['log']):
    d['log'].insert(0,{"time":T,"did":"The owner's Reinvestment card: spend_log.json made (no payments yet, pot balance not known), and his three rules written in for every run: lab costs only, over \u00a320 in one payment needs his yes first, never more than the pot holds. A check (tools/spend-log.mjs) now runs before every session finishes. The card's details were not saved anywhere: he types them himself at the checkout."})
if d.get('last_updated','')<T: d['last_updated']=T
if d.get('updated','')<T: d['updated']=T
json.dump(d,open(p,'w'),indent=2,ensure_ascii=False); open(p,'a').write('\n')
