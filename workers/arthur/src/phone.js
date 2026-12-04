// Arthur's real phone calls, through Twilio Programmable Voice and ConversationRelay.
// Twilio rings the owner's mobile, does the listening and the speaking, and sends each thing he says
// as text over a WebSocket to this Worker. A Durable Object (ArthurCall) holds that WebSocket for the
// length of the call and answers each line with Gemini's text model.
//
// Secrets (repository secrets, handed to Cloudflare by deploy-arthur.yml):
//   TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER (the Twilio +44 number), MY_MOBILE_NUMBER

export function phoneReady(env) {
  return !!(env.TWILIO_ACCOUNT_SID && env.TWILIO_AUTH_TOKEN && env.TWILIO_FROM_NUMBER && env.MY_MOBILE_NUMBER && env.CALLS);
}

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

// The instructions Twilio follows when he answers: connect the call to Arthur's WebSocket.
export function callTwiml({ relay, greeting }) {
  return '<?xml version="1.0" encoding="UTF-8"?><Response><Connect><ConversationRelay url="' + esc(relay) +
    '" welcomeGreeting="' + esc(greeting) + '" language="en-GB" ttsProvider="Google" transcriptionProvider="Google" interruptible="any"/></Connect></Response>';
}

export function greetingFor(item) {
  if (!item) return "Tom, it's Arthur. This is a test call. Say anything and I'll answer.";
  if (item.kind !== "question") return "Tom, it's Arthur. Something you should know: " + String(item.title).replace(/[*_`#]/g, "").slice(0, 120) + ". Want the details?";
  return "Tom, it's Arthur. One matter needs your answer: " + String(item.title).replace(/[*_`#]/g, "").slice(0, 120) + ". Shall I go through it?";
}

// Rings his mobile. Returns Twilio's call id, never a key.
export async function placeCall(env, { origin, number, greeting }) {
  const t = Array.from(crypto.getRandomValues(new Uint8Array(24)), (b) => b.toString(16).padStart(2, "0")).join("");
  await env.STORE.put("relay:" + t, String(number || 0), { expirationTtl: 900 });
  const relay = origin.replace(/^http/, "ws") + "/twilio/relay?t=" + t;
  const m = Array.from(crypto.getRandomValues(new Uint8Array(24)), (b) => b.toString(16).padStart(2, "0")).join("");
  await env.STORE.put("miss:" + m, String(number || 0), { expirationTtl: 86400 });
  const body = new URLSearchParams({ StatusCallback: origin + "/twilio/status?t=" + m, StatusCallbackMethod: "POST", To: env.MY_MOBILE_NUMBER, From: env.TWILIO_FROM_NUMBER, Twiml: callTwiml({ relay, greeting: greeting || "Tom, it's Arthur." }), Timeout: "40" });
  const res = await fetch("https://api.twilio.com/2010-04-01/Accounts/" + encodeURIComponent(env.TWILIO_ACCOUNT_SID) + "/Calls.json", {
    method: "POST",
    headers: { authorization: "Basic " + btoa(env.TWILIO_ACCOUNT_SID + ":" + env.TWILIO_AUTH_TOKEN), "content-type": "application/x-www-form-urlencoded" },
    body,
  });
  const d = await res.json().catch(() => ({}));
  if (!res.ok) { const e = new Error("Twilio would not place the call (" + res.status + (d.code ? ", code " + d.code : "") + ")"); e.status = 502; throw e; }
  return d.sid || "placed";
}

// One reply from Gemini's text model, with the same post_reply tool as the voice call in the app.
export function textRequest({ system, history, tools, thinking }) {
  const g = { maxOutputTokens: 800, temperature: 0.4 };
  if (thinking === "level") g.thinkingConfig = { thinkingLevel: "low" };
  else if (thinking !== "none") g.thinkingConfig = { thinkingBudget: 0 };
  return { systemInstruction: { parts: [{ text: system }] }, contents: history, tools, generationConfig: g };
}

export function phoneRules() {
  return "This call is on an ordinary phone line: everything you write is read aloud by a text-to-speech voice. Write only plain spoken sentences, no symbols, lists, markdown or web addresses. The greeting has already been spoken. When everything is dealt with or he says goodbye, say a short goodbye and call end_call.";
}
