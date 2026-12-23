const $ = (selector) => document.querySelector(selector);
const fileInput = $('#file-input');
const dropzone = $('#dropzone');
const uploadProgress = $('#upload-progress');
const uploadMessage = $('#upload-message');
const messageList = $('#messages');
const chatScroll = $('#chat-scroll');
const questionInput = $('#question-input');
const sendButton = $('#send-button');
const toast = $('#toast');
const voiceButton = $('#voice-button');
let liveSocket = null;
let liveAudioContext = null;
let liveMediaStream = null;
let liveProcessor = null;
let liveRecording = false;
let liveTranscript = '';
function encodePcm16Base64(floatSamples) {
  const inputRate = liveAudioContext.sampleRate;
  const ratio = inputRate / 16000;
  const outputLength = Math.floor(floatSamples.length / ratio);
  const pcm = new Int16Array(outputLength);

  for (let i = 0; i < outputLength; i++) {
    const start = Math.floor(i * ratio);
    const end = Math.floor((i + 1) * ratio);

    let sum = 0;
    for (let j = start; j < end; j++) {
      sum += floatSamples[j];
    }

    const sample = Math.max(-1, Math.min(1, sum / (end - start)));
    pcm[i] = sample < 0 ? sample * 0x8000 : sample * 0x7fff;
  }

  const bytes = new Uint8Array(pcm.buffer);
  return btoa(String.fromCharCode(...bytes));
}
function connectLiveStt() {
  return new Promise((resolve, reject) => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const socket = new WebSocket(
      `${protocol}//${window.location.host}/api/v1/voice/stream`
    );

    socket.onopen = () => resolve(socket);
    socket.onerror = () => reject(new Error('Could not connect to live STT.'));

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);

      if (data.event === 'transcript.partial') {
        questionInput.value = liveTranscript + data.text;
      }

      if (data.event === 'transcript.final') {
        liveTranscript += (liveTranscript ? ' ' : '') + data.text;
        questionInput.value = liveTranscript;
      }

      if (data.event === 'error') {
        showToast(data.message || 'Live transcription error.');
      }

      if (data.event === 'session.ended') {
        finishLiveStt();
      }

      questionInput.dispatchEvent(new Event('input'));
    };

    socket.onclose = () => {
      liveSocket = null;
    };
  });
}

async function startLiveStt() {
  try {
    if (!navigator.mediaDevices?.getUserMedia) {
      throw new Error('Microphone access is not supported.');
    }

    liveMediaStream = await navigator.mediaDevices.getUserMedia({
      audio: {
        channelCount: 1,
        echoCancellation: true,
        noiseSuppression: true
      }
    });

    liveSocket = await connectLiveStt();

    liveTranscript = questionInput.value.trim();
    if (liveTranscript) liveTranscript += ' ';

    liveAudioContext = new AudioContext({ sampleRate: 16000 });

    const source = liveAudioContext.createMediaStreamSource(liveMediaStream);
    liveProcessor = liveAudioContext.createScriptProcessor(4096, 1, 1);

    liveProcessor.onaudioprocess = (event) => {
      if (!liveRecording || liveSocket?.readyState !== WebSocket.OPEN) return;

      const samples = event.inputBuffer.getChannelData(0);
      const audio = encodePcm16Base64(samples);

      liveSocket.send(JSON.stringify({
        event: 'audio',
        audio
      }));
    };

    source.connect(liveProcessor);
    liveProcessor.connect(liveAudioContext.destination);

    liveRecording = true;
    voiceButton.classList.add('recording');
    voiceButton.setAttribute('aria-pressed', 'true');
    voiceButton.title = 'Stop voice input';
    voiceButton.setAttribute('aria-label', 'Stop voice input');
    $('#voice-label').textContent = 'Listening…';
    $('#voice-icon').textContent = '●';
    voiceStatus.hidden = false;
    voiceStatus.textContent = 'Listening. Select Voice again to stop, then send your question.';
    questionInput.focus();

  } catch (error) {
    stopLiveStt();
    showToast(error.message || 'Could not start live transcription.');
  }
}

function stopLiveStt() {
  liveRecording = false;

  if (liveProcessor) {
    liveProcessor.disconnect();
    liveProcessor = null;
  }

  if (liveMediaStream) {
    liveMediaStream.getTracks().forEach(track => track.stop());
    liveMediaStream = null;
  }

  if (liveAudioContext) {
    liveAudioContext.close();
    liveAudioContext = null;
  }

  if (liveSocket?.readyState === WebSocket.OPEN) {
    liveSocket.send(JSON.stringify({ event: 'end' }));
  }

  finishLiveStt();
}
function finishLiveStt() {
  voiceButton.classList.remove('recording');
  voiceButton.setAttribute('aria-pressed', 'false');
  voiceButton.title = 'Start voice input';
  voiceButton.setAttribute('aria-label', 'Start voice input');
  $('#voice-label').textContent = 'Voice';
  $('#voice-icon').textContent = '◖';
  if (questionInput.value.trim()) {
    voiceStatus.hidden = false;
    voiceStatus.textContent = 'Transcript ready. Select the arrow to send your question.';
  }
}
voiceButton.addEventListener('click', () => {
  if (liveRecording) {
    stopLiveStt();
  } else {
    startLiveStt();
  }
});

const voiceStatus = $('#voice-status');
const docs = [];
let toastTimer;
let currentAudio = null;
let currentSpeechButton = null;
let conversationId = null;

function showToast(message) {
  toast.textContent = message;
  toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), 3200);
}
function formatSize(bytes) {
  return bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} KB` : `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}
function safeText(value) { return String(value ?? '').replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char])); }
function documentStatus(status) {
  if (status === 'completed') return 'Ready';
  if (status === 'failed') return 'Processing failed';
  if (status === 'processing') return 'Processing';
  return 'Uploaded';
}
function renderDocuments() {
  const recentDocs = docs.slice().sort((a, b) => String(b.uploaded_at || '').localeCompare(String(a.uploaded_at || '')));
  $('#doc-count').textContent = docs.length;
  $('#sidebar-documents').innerHTML = docs.length ? recentDocs.map((doc) => `<div class="sidebar-document" title="${safeText(doc.filename)} · ${safeText(documentStatus(doc.status))}"><span class="pdf-mini">PDF</span><span class="doc-name">${safeText(doc.filename)}</span>${doc.status === 'failed' ? '<span class="doc-state failed" title="Processing failed">!</span>' : ''}</div>`).join('') : '<div class="empty-sidebar">Your documents will<br />appear here.</div>';
}
async function loadExistingDocuments() {
  try {
    const response = await fetch('/local-api/documents');
    if (!response.ok) throw new Error('Could not load saved documents.');
    const savedDocuments = await response.json();
    docs.splice(0, docs.length, ...savedDocuments);
    renderDocuments();
  } catch (error) {
    showToast(error.message || 'Could not load saved documents.');
  }
}
async function uploadFile(file) {
  if (!file) return;
  if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) return showToast('Please choose a PDF file.');
  if (file.size > 20 * 1024 * 1024) return showToast('This PDF is larger than 20 MB.');
  uploadProgress.hidden = false;
  uploadMessage.textContent = 'Adding your document…';
  fileInput.disabled = true;
  const body = new FormData(); body.append('file', file);
  try {
    const response = await fetch('/api/v1/documents/upload', { method: 'POST', body });
    const result = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(result.detail || `Upload failed (${response.status}).`);
    docs.push(result);
    renderDocuments();
    uploadMessage.textContent = `${result.filename} is ready to explore.`;
    showToast('Your document is ready. Ask away.');
    setTimeout(() => { uploadProgress.hidden = true; }, 2200);
  } catch (error) {
    uploadMessage.textContent = error.message || 'Could not upload this file.';
    showToast(error.message || 'Could not reach the document service.');
  } finally { fileInput.disabled = false; fileInput.value = ''; }
}
function stopAnswerAudio() {
  if (currentAudio) {
    currentAudio.pause();
    currentAudio.currentTime = 0;
    currentAudio = null;
  }
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
  if (currentSpeechButton) {
    currentSpeechButton.classList.remove('playing');
    currentSpeechButton.innerHTML = '<span aria-hidden="true">◖</span> Listen to answer';
    currentSpeechButton = null;
  }
}
function audioDataUrl(base64) {
  const prefix = atob(base64.slice(0, 32));
  if (prefix.startsWith('RIFF')) return `data:audio/wav;base64,${base64}`;
  if (prefix.startsWith('ID3') || (prefix.charCodeAt(0) === 0xff && (prefix.charCodeAt(1) & 0xe0) === 0xe0)) return `data:audio/mpeg;base64,${base64}`;
  if (prefix.startsWith('OggS')) return `data:audio/ogg;base64,${base64}`;
  return `data:audio/wav;base64,${base64}`;
}
function addMessage(role, content, sources = [], audioBase64 = null) {
  const wrapper = document.createElement('div'); wrapper.className = `message ${role}`;
  const bubble = document.createElement('div'); bubble.className = 'message-bubble';
  if (role === 'assistant') {
    const avatar = document.createElement('span'); avatar.className = 'message-avatar'; avatar.textContent = '✳'; wrapper.append(avatar);
  }
  const text = document.createElement('div'); text.className = role === 'assistant' ? 'answer-text' : ''; text.textContent = content; bubble.append(text);
  if (sources.length) {
    const list = document.createElement('div'); list.className = 'source-list';
    const label = document.createElement('div'); label.className = 'source-label'; label.textContent = `SOURCES · ${sources.length}`; list.append(label);
    sources.forEach((source) => {
      const item = document.createElement('div'); item.className = 'source-item';
      const name = document.createElement('strong'); name.textContent = `${source.filename || 'Document'}${source.page_number ? ` · Page ${source.page_number}` : ''}`;
      const excerpt = document.createElement('span'); excerpt.textContent = source.content;
      item.append(name, excerpt); list.append(item);
    });
    bubble.append(list);
  }
  if (role === 'assistant' && content) {
    const listenButton = document.createElement('button');
    listenButton.type = 'button';
    listenButton.className = 'listen-button';
    listenButton.innerHTML = '<span aria-hidden="true">◖</span> Listen to answer';
    listenButton.setAttribute('aria-label', 'Listen to answer');
    listenButton.addEventListener('click', () => {
      if (currentSpeechButton === listenButton) {
        stopAnswerAudio();
        return;
      }
      stopAnswerAudio();
      currentSpeechButton = listenButton;
      listenButton.classList.add('playing');
      listenButton.innerHTML = '<span aria-hidden="true">■</span> Stop listening';
      if (audioBase64) {
        currentAudio = new Audio(audioDataUrl(audioBase64));
        currentAudio.addEventListener('ended', stopAnswerAudio, { once: true });
        currentAudio.addEventListener('error', () => {
          stopAnswerAudio();
          showToast('The generated audio could not be played.');
        }, { once: true });
        currentAudio.play().catch(() => {
          stopAnswerAudio();
          showToast('The generated audio could not be played.');
        });
      } else if ('speechSynthesis' in window) {
        const utterance = new SpeechSynthesisUtterance(content);
        utterance.addEventListener('end', stopAnswerAudio, { once: true });
        utterance.addEventListener('error', stopAnswerAudio, { once: true });
        window.speechSynthesis.speak(utterance);
      } else {
        stopAnswerAudio();
        showToast('Speech playback is not supported in this browser.');
      }
    });
    bubble.append(listenButton);
  }
  wrapper.append(bubble); messageList.append(wrapper); chatScroll.scrollTop = chatScroll.scrollHeight;
}
function addLoading() {
  const wrapper = document.createElement('div'); wrapper.className = 'message assistant'; wrapper.dataset.loading = 'true';
  wrapper.innerHTML = '<span class="message-avatar">✳</span><div class="message-bubble loading-dots">Thinking through your documents…</div>';
  messageList.append(wrapper); chatScroll.scrollTop = chatScroll.scrollHeight; return wrapper;
}
async function askQuestion(question) {
  const value = question.trim(); if (!value || sendButton.disabled) return;
  $('#welcome').hidden = true; addMessage('user', value); questionInput.value = ''; questionInput.style.height = 'auto';
  sendButton.disabled = true; const loading = addLoading();
  try {
    const requestBody = { question: value };
    if (conversationId) requestBody.conversation_id = conversationId;
    const response = await fetch('/api/v1/questions/', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(requestBody) });
    const result = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(result.detail || `Question failed (${response.status}).`);
    if (result.conversation_id) conversationId = result.conversation_id;
    loading.remove(); addMessage('assistant', result.answer, result.sources || []);
  } catch (error) { loading.remove(); addMessage('assistant', error.message || 'I could not reach the document service. Please try again.'); }
  finally { sendButton.disabled = false; questionInput.focus(); }
}
$('#question-form').addEventListener('submit', (event) => { event.preventDefault(); askQuestion(questionInput.value); });
questionInput.addEventListener('input', () => { questionInput.style.height = 'auto'; questionInput.style.height = `${Math.min(questionInput.scrollHeight, 110)}px`; });
questionInput.addEventListener('keydown', (event) => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); $('#question-form').requestSubmit(); } });
document.querySelectorAll('.suggestion').forEach((button) => button.addEventListener('click', () => askQuestion(button.dataset.question)));
fileInput.addEventListener('change', () => uploadFile(fileInput.files?.[0]));
$('#sidebar-add').addEventListener('click', () => fileInput.click());
$('#library-add').addEventListener('click', () => fileInput.click());
dropzone.addEventListener('dragover', (event) => { event.preventDefault(); dropzone.classList.add('dragging'); });
dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragging'));
dropzone.addEventListener('drop', (event) => { event.preventDefault(); dropzone.classList.remove('dragging'); uploadFile(event.dataTransfer.files?.[0]); });
$('#nav-library').addEventListener('click', () => fileInput.click());
$('#nav-chat').addEventListener('click', () => {
  conversationId = null;
  messageList.replaceChildren();
  $('#welcome').hidden = false;
  $('#suggestions').hidden = false;
  questionInput.value = '';
  questionInput.focus();
  $('#sidebar').classList.remove('open');
  $('#sidebar-backdrop').classList.remove('show');
});
$('#sidebar-toggle').addEventListener('click', () => {
  if (window.matchMedia('(max-width: 650px)').matches) {
    $('#sidebar').classList.remove('open');
    $('#sidebar-backdrop').classList.remove('show');
  } else {
    $('#sidebar').classList.toggle('collapsed');
  }
});
$('#mobile-menu').addEventListener('click', () => {
  $('#sidebar').classList.add('open');
  $('#sidebar-backdrop').classList.add('show');
});
$('#sidebar-backdrop').addEventListener('click', () => {
  $('#sidebar').classList.remove('open');
  $('#sidebar-backdrop').classList.remove('show');
});
loadExistingDocuments();
document.addEventListener('keydown', (event) => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault();
    $('#nav-chat').click();
  }
});

