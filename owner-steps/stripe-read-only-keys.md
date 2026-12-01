# Letting the dashboard see sales in the two Stripe accounts

Written 1 December 2026. About 5 minutes for both. Free.

## Why

The dashboard checks for sales every 15 minutes, but it cannot see inside the lab's two Stripe accounts until each one has a "read-only key". Until then the lab can only look in Stripe when your laptop is on.

**About the key.** A read-only key can look at payments and nothing else. It cannot take money, send money, refund anyone or change anything. GitHub hides it once it is saved: nobody can read it back, not even the lab. You can delete it in Stripe at any time.

**Never type a key into the Venture Tracker app or the Claude chat.** Paste it only into the GitHub box in the steps below.

## Who does this

You do. The lab does not copy, paste or type keys, so it cannot do this one for you (an earlier copy of this page said it could: that was wrong). Until the keys are saved, the lab looks in Stripe itself whenever your laptop is on, so no sale is missed.

## The steps

Best done in Chrome on your laptop. Do steps 1 to 8 once for each account.

**In Stripe**

1. Open <https://dashboard.stripe.com/apikeys>. In the top left corner, check the account says **Fair Notice** (under Autonomous Venture Lab). If it shows a different account, press the name and choose Fair Notice. Never use one of your other businesses' accounts for this.
2. Press **Create restricted key**. If Stripe asks how the key will be used, choose the option for giving the key to another website or service.
3. In the name box type `venture-lab-sales-check`.
4. Find the line called **Charges** and set it to **Read**. Leave every other line on **None**.
5. Press **Create key**. Stripe may ask for your password or a code first.
6. Press the copy button beside the new key. It starts with `rk_live_`.

**In GitHub**

7. Open <https://github.com/sterlingcalc/autonomous-venture-dashboard/settings/secrets/actions/new>.
8. In **Name** type `STRIPE_KEY_FAIR_NOTICE`. Click in **Secret** and paste. Press **Add secret**.

**Then the second account**

Do steps 1 to 8 again with the account **Job Rights Check**, and in step 8 use the name `STRIPE_KEY_JOB_RIGHTS_CHECK`.

**Last step**

Press "Mark as done" on this item in the app, or say "done" in Claude. The lab then runs the sales check and reads its result to see that both accounts answer.

The button names are as the lab understands Stripe's pages. They have not been checked on the day, and Stripe moves things now and then. If a button is not where this page says, tell the lab in Claude and it will look with you.
