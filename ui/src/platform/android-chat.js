// Android chat page overrides: no Ready chip, centred mood bar, slim bottom bar, one-row composer.
const P = "html.aone-android.aone-android.aone-android .aone-app";
const C = `${P} .aone-chat-main .aone-composer`;
const CSS = `
${P} .aone-chat-toolbar .aone-ready{display:none!important}
${P} .aone-android-mood{width:min(190px,52%);margin:0 auto 6px!important}
${P} .layout>.aone-side{padding-top:2px!important;padding-bottom:2px!important;height:48px!important;min-height:48px!important;max-height:48px!important}
html.aone-android.aone-android.aone-android:not(.aone-keyboard-open) .aone-app .layout.aone-ref-layout{grid-template-rows:minmax(0,1fr) 58px!important}
${P} .layout>.aone-side>button{min-height:42px!important;height:42px!important;max-height:42px!important;padding:2px!important;gap:0!important;font-size:.68rem!important}
${P} .layout>.aone-side>button svg{width:18px;height:18px}
${C}{grid-template-columns:34px minmax(0,1fr) 150px 34px!important;grid-template-rows:auto!important}
${C}>.aone-composer-attach{grid-area:1/1!important}
${C}>textarea{grid-area:1/2!important;min-height:36px!important;padding:8px 4px!important}
${C}>.aone-effort:not([hidden]){grid-area:1/3!important}
${C}>.aone-android-mic,${C}>.aone-send-button{grid-area:1/4!important}
${C}:has(textarea:not(:placeholder-shown))>.aone-android-mic,${C}:has(>.aone-send-button.is-stop)>.aone-android-mic{display:none!important}
`;

export function installAndroidChat(doc = document) {
  const style = doc.createElement("style");
  style.textContent = CSS;
  doc.head.append(style);
  let tries = 0, last = 0;
  const sync = () => {
    const box = doc.querySelector(".aone-chat-main .aone-composer");
    const input = box?.querySelector("textarea");
    if (input && input.placeholder !== "Say anything") input.placeholder = "Say anything";
    // The model list is empty when it was read before Core was ready: ask again.
    const models = box?.querySelector(".aone-effort select");
    if (models && models.options.length < 2 && tries < 20 && Date.now() - last > 1500) {
      tries += 1;
      last = Date.now();
      models.dispatchEvent(new Event("focus"));
    }
  };
  new MutationObserver(sync).observe(doc.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["placeholder"] });
  setInterval(sync, 2000);
}
