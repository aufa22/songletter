// Only decode owner-supplied audio. No network requests or visitor file picker.
function prepareRadio(buffer) {
  const rate = buffer.sampleRate;
  // The bundled excerpt already starts at 0:18 and ends at 2:31.
  const start = 0, end = buffer.length;
  if (end < 2 * rate) throw new RangeError("Radio clip too short");
  const fade = Math.round(.65 * rate);
  // Overlap the end with the opening, then continue just after the overlap.
  for (let channel = 0; channel < buffer.numberOfChannels; channel++) {
    const samples = buffer.getChannelData(channel);
    for (let i = 0; i < fade; i++) {
      const mix = .5 - .5 * Math.cos(Math.PI * i / (fade - 1));
      const tail = end - fade + i;
      samples[tail] += (samples[start + i] - samples[tail]) * mix;
    }
  }
  return {offset:0, loopStart:fade / rate, loopEnd:end / rate};
}

function createRadio(desk, data) {
  let context, source, gain, busy = false, observer;
  function stop() {
    observer?.disconnect();
    context?.close().catch(() => {});
    context = source = null;
    delete desk.dataset.playing;
  }
  return async function toggle(root) {
    if (busy) return;
    const status = root.querySelector('span.radio-status');
    const idn = root.dataset.lang === 'Indonesia';
    if (!data) {
      const link = root.querySelector('.track-link');
      link.hidden = !link.hidden;
      return;
    }
    busy = true;
    try {
      if (!context) {
        status.textContent = idn ? 'Menyiapkan lagu...' : 'Loading song...';
        context = new AudioContext();
        await context.resume();
        const bytes = Uint8Array.from(atob(data), c => c.charCodeAt(0));
        const buffer = await context.decodeAudioData(bytes.buffer);
        if (!desk.isConnected) return stop();
        const clip = prepareRadio(buffer);
        source = context.createBufferSource();
        source.buffer = buffer;
        source.loop = true;
        source.loopStart = clip.loopStart;
        source.loopEnd = clip.loopEnd;
        gain = context.createGain();
        gain.gain.setValueAtTime(0, context.currentTime);
        gain.gain.linearRampToValueAtTime(.7, context.currentTime + .18);
        source.connect(gain).connect(context.destination);
        source.start(0, clip.offset);
        observer = new MutationObserver(() => { if (!desk.isConnected) stop(); });
        observer.observe(document.body, {childList:true, subtree:true});
      } else if (context.state === 'running') {
        gain.gain.setTargetAtTime(0, context.currentTime, .012);
        await new Promise(resolve => setTimeout(resolve, 65));
        await context.suspend();
      } else {
        gain.gain.setTargetAtTime(.7, context.currentTime, .02);
        await context.resume();
      }
      const playing = context.state === 'running';
      desk.dataset.playing = String(playing);
      root.querySelector('.tune-radio').setAttribute('aria-pressed', String(playing));
      status.textContent = '';
    } catch {
      stop();
      status.textContent = idn ? 'Lagu belum bisa diputar' : 'Unable to play';
    } finally {
      busy = false;
    }
  };
}
