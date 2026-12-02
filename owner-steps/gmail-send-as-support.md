# Let Gmail send from the support@ addresses

**Why this is yours:** Gmail will only send from another address if it is given a password for sending. That password is yours to make and type. The lab never handles a password.

**What is already done:** mail sent to support@ at each of the five addresses already arrives in your Gmail inbox. This step only changes what customers see when a reply goes out: support@ and the site's name, not your own Gmail address. Until it is done, the hourly run does not reply to customers. It lists their emails under "Things that need you" for you to answer.

It takes about ten minutes. Do part 1 once, then part 2 five times.

## Part 1: make one app password (once)

1. Open https://myaccount.google.com/apppasswords in the Gmail account the support mail arrives in. Google asks you to sign in again.
2. If Google says app passwords are not available, turn on 2-Step Verification first at https://myaccount.google.com/signinoptions/two-step-verification , then come back.
3. Type a name, such as `Support send-as`, and press Create.
4. Google shows a 16-letter password once. Keep that tab open until part 2 is finished. Do not paste it into Claude, the app or any file.

## Part 2: add each address in Gmail (five times)

The five addresses:

- support@fairnoticecheck.co.uk (name to show: Fair Notice support)
- support@jobrightscheck.co.uk (Job Rights Check support)
- support@hostrulescheck.co.uk (Host Rules Check support)
- support@lifeukcoach.co.uk (Life UK Coach support)
- support@autonomousventurelab.co.uk (Autonomous Venture Lab support)

For each one:

1. Open https://mail.google.com/mail/u/0/#settings/accounts and, under "Send mail as", press "Add another email address".
2. Type the name to show and the support@ address. Leave "Treat as an alias" ticked. Press Next Step.
3. SMTP Server: `smtp.gmail.com`. Port: `587`. Username: your own Gmail address. Password: the 16-letter app password from part 1. Leave "Secured connection using TLS" chosen. Press Add Account.
4. Gmail sends a confirmation email to the support@ address, which arrives in your own inbox a moment later. Open it and press the link, or type its code into the box.

## Then

In the same Gmail settings, under "When replying to a message", choose "Reply from the same address the message was sent to". Then press "Mark as done" in the app. From the next hourly run, general questions are answered from the right support@ address.

**Done on 2 December 2026.** All five addresses are added and confirmed. If one ever has to be added again: in Gmail's window the Username must be your own Gmail address. Gmail fills in the support@ address there by itself, and that gives "Authentication error".
