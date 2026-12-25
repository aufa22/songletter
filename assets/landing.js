(() => {
  const desk = document.querySelector('.st-key-desk');
  if (!desk || desk.dataset.boundRoom) return;
  desk.dataset.boundRoom = 'yes';
  const meow = new Audio('data:audio/wav;base64,__MEOW__');
  meow.volume = .52;
  let notice;
  // Keep the editor painted beneath the fade, but out of the tab order.
  function pauseLetter(paused) {
    for (const el of desk.children) {
      if (!el.contains(desk.querySelector('.landing'))) el.inert = paused;
    }
  }
  desk.addEventListener('click', event => {
    const root = desk.querySelector('.landing');
    if (!root) return;
    const target = event.target;
    if (target.closest('.back-room')) {
      desk.dataset.visit = 'room';
      pauseLetter(true);
      desk.closest('.stMain')?.scrollTo({top:0, behavior:'instant'});
      root.querySelector('.resume-letter').focus({preventScroll:true});
      return;
    }
    if (target.closest('.resume-letter')) {
      pauseLetter(false);
      delete desk.dataset.visit;
      desk.querySelector('.back-room').focus({preventScroll:true});
      return;
    }
    if (desk.querySelector('.opened') && desk.dataset.visit !== 'room') return;
    if (target.closest('.entry button')) {
      desk.dataset.visit = 'room';
      desk.querySelector('.st-key-start button')?.focus({preventScroll:true});
      return;
    }
    if (!desk.dataset.visit) return;
    if (target.closest('.pet-kitten') && !root.classList.contains('awake')) {
      root.classList.add('awake');
      meow.currentTime = 0;
      meow.play().catch(() => {});
      setTimeout(() => root.classList.remove('awake'), 2200);
    } else if (target.closest('.tune-radio')) {
      const status = root.querySelector('.radio-status');
      status.textContent = root.dataset.lang === 'Indonesia'
        ? 'Lagu segera hadir' : 'Music coming soon';
      clearTimeout(notice);
      notice = setTimeout(() => status.textContent = '', 2600);
    } else if (target.closest('.st-key-start button')) {
      desk.dataset.visit = 'journal';
      // Let the room stay visible until Streamlit has mounted the paper.
      const ready = new MutationObserver(() => {
        if (!desk.querySelector('.opened')) return;
        ready.disconnect();
        setTimeout(() => {
          if (desk.dataset.visit === 'journal') delete desk.dataset.visit;
        }, 740);
      });
      ready.observe(desk, {subtree:true, childList:true});
      setTimeout(() => {
        ready.disconnect();
        if (desk.dataset.visit === 'journal') desk.dataset.visit = 'room';
      }, 8000);
    }
  }, true);
})();
