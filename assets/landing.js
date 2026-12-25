(() => {
  const root = document.querySelector('.st-key-desk .landing');
  if (!root || root.dataset.ready) return;
  root.dataset.ready = '1';
  const id = root.dataset.lang === 'Indonesia';
  const pet = root.querySelector('.pet-kitten');
  const meow = new Audio('data:audio/wav;base64,__MEOW__');
  meow.volume = .52;
  let snooze;
  pet.onclick = () => {
    if (root.classList.contains('awake')) return;
    root.classList.add('awake');
    meow.currentTime = 0;
    meow.play().catch(() => {});
    snooze = setTimeout(() => root.classList.remove('awake'), 2200);
  };

  // Audio stays in this browser and lasts only for this visit to the desk.
  const radio = root.querySelector('.tune-radio');
  const change = root.querySelector('.change-track');
  const text = root.querySelector('.speech');
  const status = root.querySelector('.radio-status');
  const player = new Audio();
  const picker = document.createElement('input');
  picker.type = 'file';
  picker.accept = 'audio/*';
  let url, track;
  function update() {
    const playing = !player.paused;
    root.classList.toggle('playing', playing);
    text.textContent = playing ? (id ? 'Jeda' : 'Pause') : (id ? 'Putar' : 'Play');
    change.hidden = false;
    status.textContent = track;
  }
  player.onplay = player.onpause = player.onended = update;
  function play() {
    player.play().catch(() => {
      update();
      status.textContent = id ? 'Pilih file audio lain' : 'Choose another audio file';
    });
  }
  picker.onchange = () => {
    const file = picker.files[0];
    if (!file || !root.isConnected) return;
    if (url) URL.revokeObjectURL(url);
    track = file.name;
    player.src = url = URL.createObjectURL(file);
    picker.value = '';
    play();
  };
  radio.onclick = () => {
    if (!url) picker.click();
    else if (player.paused) play();
    else player.pause();
  };
  change.onclick = () => picker.click();
  const cleanup = new MutationObserver(() => {
    if (root.isConnected) return;
    cleanup.disconnect();
    clearTimeout(snooze);
    player.pause();
    meow.pause();
    if (url) URL.revokeObjectURL(url);
  });
  cleanup.observe(document.body, {childList:true, subtree:true});
})();
