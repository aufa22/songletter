// Begin the motion on the click itself, before Streamlit's server round trip.
(() => {
  const desk = document.querySelector(".st-key-desk");
  if (!desk || desk.dataset.mailBound) return;
  desk.dataset.mailBound = "true";
  const field = () => desk.querySelector(".st-key-letter textarea");
  // Use the native setter so the controlled textarea also receives input events.
  function putText(input, text) {
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, "value").set.call(input, text);
    input.dispatchEvent(new Event("input", {bubbles:true}));
  }
  let observer;
  function watch(done) {
    observer?.disconnect();
    observer = new MutationObserver(() => {
      if (done()) observer.disconnect();
    });
    observer.observe(desk.closest(".stMainBlockContainer"), {subtree:true, childList:true});
  }
  desk.addEventListener("click", event => {
    const input = field();
    if (!input || !desk.querySelector(".opened")) return;
    if (event.target.closest(".st-key-send button")) {
      if (!/\p{L}/u.test(input.value)) return;
      desk.dataset.mail = "sending";
      watch(() => {
        if (!desk.querySelector(".preview") &&
            !document.querySelector('[data-testid="stAlert"],[data-testid="stException"]')) return false;
        delete desk.dataset.mail;
        return true;
      });
    } else if (event.target.closest(".st-key-start button") && desk.querySelector(".preview")) {
      desk.dataset.mail = "opening";
      // Keep early keystrokes if the server clears the prior letter after typing starts.
      let draft = "";
      const remember = e => { if (e.target === field()) draft = e.target.value; };
      desk.addEventListener("input", remember);
      putText(input, "");
      input.focus({preventScroll:true});
      watch(() => {
        if (desk.querySelector(".preview") || document.getElementById("songs")) return false;
        delete desk.dataset.mail;
        requestAnimationFrame(() => {
          desk.removeEventListener("input", remember);
          const current = field();
          if (!current) return;
          if (draft && !current.value) putText(current, draft);
          if (document.activeElement === document.body) current.focus({preventScroll:true});
        });
        return true;
      });
    }
  }, true);
})();
