// Begin the motion on the click itself, before Streamlit's server round trip.
(() => {
  const desk = document.querySelector(".st-key-desk");
  if (!desk || desk.dataset.mailBound) return;
  desk.dataset.mailBound = "true";
  const field = () => desk.querySelector(".st-key-letter textarea");
  // Streamlit removes the result on rerun. Keep a short-lived, inert visual
  // copy so the exit can finish independently of the network response.
  function unfoldLetter() {
    const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const page = desk.closest(".stMain");
    if (page?.scrollTop > 0) page.scrollTo({top:0, behavior:reduced ? "instant" : "smooth"});
    if (reduced) return;
    const card = desk.querySelector(".kitty-post");
    if (!card) return;
    const bounds = card.getBoundingClientRect();
    const origin = desk.getBoundingClientRect();
    const ghost = card.cloneNode(true);
    ghost.removeAttribute("aria-live");
    ghost.setAttribute("aria-hidden", "true");
    ghost.inert = true;
    const copies = [ghost, ...ghost.querySelectorAll("*")];
    [card, ...card.querySelectorAll("*")].forEach((node, i) => {
      const style = getComputedStyle(node);
      const copy = copies[i];
      copy.removeAttribute("class");
      for (const key of ["display","position","left","top","width","height","font",
                         "color","textAlign","flexDirection","alignItems","justifyContent",
                         "flexWrap","gap","gridTemplateColumns","whiteSpace","opacity"]) {
        copy.style[key] = style[key];
      }
    });
    Object.assign(ghost.style, {
      position:"absolute", left:bounds.left-origin.left+"px", top:bounds.top-origin.top+"px",
      background:getComputedStyle(card).background, pointerEvents:"none", zIndex:3
    });
    desk.append(ghost);
    for (const row of ghost.children) {
      row.animate([{opacity:1}, {opacity:0}], {duration:135, fill:"forwards"});
    }
    const exit = ghost.animate([
      {opacity:1, transform:"none"},
      {opacity:.23, transform:"translateY(18%) scale(.85,.73)", offset:.62},
      {opacity:0, transform:"translateY(30%) scale(.75,.55) rotate(2deg)"}
    ], {duration:310, easing:"cubic-bezier(.3,0,.45,1)", fill:"forwards"});
    exit.onfinish = exit.oncancel = () => ghost.remove();
    desk.dataset.unfold = "true";
    // Keep the animation independent of the opening flag cleared by the server.
    setTimeout(() => delete desk.dataset.unfold, 850);
  }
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
      delete desk.dataset.unfold;
      desk.dataset.mail = "sending";
      watch(() => {
        if (!desk.querySelector(".preview") &&
            !document.querySelector('[data-testid="stAlert"],[data-testid="stException"]')) return false;
        delete desk.dataset.mail;
        return true;
      });
    } else if (event.target.closest(".st-key-start button") && desk.querySelector(".preview")) {
      unfoldLetter();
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
