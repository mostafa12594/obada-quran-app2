import { MediaSession } from '@jofr/capacitor-media-session';
import { App } from '@capacitor/app';

const audio = document.getElementById('audio');
const titleEl = document.getElementById('fName');
const iconUrl = new URL('./icon.webp', window.location.href).href;
let sessionReady = false;

const call = (fn, ...args) => {
  try {
    const result = fn(...args);
    if (result && typeof result.catch === 'function') result.catch(() => {});
    return result;
  } catch (_) {}
};

function setState(state) {
  call(MediaSession.setPlaybackState, { playbackState: state });
}

function updateMetadata() {
  const title = (titleEl?.textContent || 'القرآن الكريم').trim();
  call(MediaSession.setMetadata, {
    title,
    artist: 'القارئ محمد عبادة',
    album: 'تلاوات القرآن الكريم',
    artwork: [{ src: iconUrl, type: 'image/webp', sizes: '512x512' }]
  });
}

function updatePosition() {
  if (!Number.isFinite(audio.duration) || audio.duration <= 0) return;
  call(MediaSession.setPositionState, {
    position: Math.max(0, Math.min(audio.currentTime, audio.duration)),
    duration: audio.duration,
    playbackRate: audio.playbackRate || 1
  });
}

audio.addEventListener('play', () => {
  sessionReady = true;
  updateMetadata();
  setState('playing');
  updatePosition();
});
audio.addEventListener('pause', () => {
  if (sessionReady && audio.currentTime > 0) setState('paused');
  updatePosition();
});
audio.addEventListener('loadedmetadata', updatePosition);
audio.addEventListener('durationchange', updatePosition);
audio.addEventListener('seeked', updatePosition);
audio.addEventListener('ratechange', updatePosition);
audio.addEventListener('timeupdate', updatePosition);
audio.addEventListener('emptied', () => {
  if (!audio.src) { sessionReady = false; setState('none'); }
});
audio.addEventListener('error', () => setState('none'));

call(MediaSession.setActionHandler, { action: 'play' }, () => audio.play());
call(MediaSession.setActionHandler, { action: 'pause' }, () => audio.pause());
call(MediaSession.setActionHandler, { action: 'previoustrack' }, () => document.getElementById('prev')?.click());
call(MediaSession.setActionHandler, { action: 'nexttrack' }, () => document.getElementById('next')?.click());
call(MediaSession.setActionHandler, { action: 'seekto' }, details => {
  if (Number.isFinite(details.seekTime)) audio.currentTime = Math.max(0, Math.min(details.seekTime, audio.duration || details.seekTime));
});
call(MediaSession.setActionHandler, { action: 'seekforward' }, details => {
  audio.currentTime = Math.min(audio.duration || Infinity, audio.currentTime + (details.seekOffset || 10));
});
call(MediaSession.setActionHandler, { action: 'seekbackward' }, details => {
  audio.currentTime = Math.max(0, audio.currentTime - (details.seekOffset || 10));
});
call(MediaSession.setActionHandler, { action: 'stop' }, () => {
  audio.pause();
  audio.currentTime = 0;
  sessionReady = false;
  setState('none');
});

// Handle Android's hardware Back button as one navigation step at a time.
App.addListener('backButton', ({ canGoBack }) => {
  const state = history.state;
  if (state?.obadaNav && (state.depth || 0) > 0) {
    history.back();
  } else if (canGoBack) {
    history.back();
  } else {
    App.exitApp();
  }
});
