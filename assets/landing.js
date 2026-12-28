(() => {
  const desk = document.querySelector('.st-key-desk');
  if (!desk) return;
  // Keep the animated layers with the room script, including across Streamlit
  // rerenders that replace the localized buttons while retaining the desk.
  function mountScene(room) {
    if (!room || room.querySelector('.journal-art')) return;
    room.querySelector('.room-lamp')?.setAttribute('aria-pressed', String(!desk.hasAttribute('data-lamp-off')));
    const lake = room.querySelector('.lakeside');
    if (!lake) return;
    // Older cloud sessions may still supply the original decorative layers.
    room.querySelectorAll('.sleep-letters,.kitten-head,.sunbeam,.ripples,.cup-background').forEach(el => el.remove());
    function layer(classes, children = []) {
      const el = document.createElement('span');
      el.className = classes;
      el.setAttribute('aria-hidden', 'true');
      for (const name of children) {
        const child = document.createElement('i');
        child.className = name;
        el.append(child);
      }
      return el;
    }
    lake.after(
      layer('room-logo'), layer('rowboat'),
      layer('window-light', ['sunbeam', 'room-rays', 'table-light']),
      layer('ripples'), layer('steam', ['', '', '']),
      layer('cat kitten-head', ['kitten-eye left', 'kitten-eye right', 'mew-mouth']),
      layer('journal-art')
    );
  }
  mountScene(desk.querySelector('.landing'));
  if (desk.dataset.boundRoom) return;
  new MutationObserver(() => mountScene(desk.querySelector('.landing')))
    .observe(desk, {childList:true, subtree:true});
  desk.dataset.boundRoom = 'yes';
  const meow = new Audio('data:audio/wav;base64,__MEOW__');
  meow.volume = .52;
  const sip = new Audio('data:audio/wav;base64,__SIP__');
  sip.volume = .42;
  function drinkCoffee() {
    if (desk.dataset.sipping || desk.dataset.coffee === 'empty') return;
    desk.dataset.sipping = 'true';
    desk.dataset.coffee = desk.dataset.coffee === 'half' ? 'empty' : 'half';
    sip.currentTime = 0;
    sip.play().catch(() => {});
    setTimeout(() => delete desk.dataset.sipping, 850);
    if (desk.dataset.coffee === 'empty') {
      setTimeout(() => {
        desk.dataset.coffee = 'refilled';
        setTimeout(() => {
          if (desk.dataset.coffee === 'refilled') delete desk.dataset.coffee;
        }, 1200);
      }, 1450);
    }
  }
  __RADIO_CODE__
  const toggleRadio = createRadio(desk, "__RADIO_DATA__");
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
    if (target.closest('.room-lamp')) {
      const off = desk.toggleAttribute('data-lamp-off');
      target.closest('.room-lamp').setAttribute('aria-pressed', String(!off));
    } else if (target.closest('.sip-coffee')) {
      drinkCoffee();
    } else if (target.closest('.pet-kitten') && !root.classList.contains('awake')) {
      root.classList.add('awake');
      meow.currentTime = 0;
      meow.play().catch(() => {});
      setTimeout(() => root.classList.remove('awake'), 2200);
    } else if (target.closest('.tune-radio')) {
      toggleRadio(root);
    } else if (target.closest('.st-key-start button')) {
      desk.dataset.visit = 'journal';
      // Let the room stay visible until Streamlit has mounted the paper.
      const ready = new MutationObserver(() => {
        if (!desk.querySelector('.opened')) return;
        ready.disconnect();
        setTimeout(() => {
          if (desk.dataset.visit === 'journal') delete desk.dataset.visit;
        }, 760);
      });
      ready.observe(desk, {subtree:true, childList:true});
      setTimeout(() => {
        ready.disconnect();
        if (desk.dataset.visit === 'journal') desk.dataset.visit = 'room';
      }, 8000);
    }
  }, true);
})();
