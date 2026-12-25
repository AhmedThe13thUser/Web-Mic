const statusElement = document.getElementById("status");
const listen_btn = document.getElementById("listen-btn");

let audioCtx = null;

let chunkCount = 0;
let safeDelay = 0.015;
let nextStartTime = 0;

function playChunk(float32Data) {
  const buffer = audioCtx.createBuffer(
    1,
    float32Data.length,
    audioCtx.sampleRate,
  );
  buffer.getChannelData(0).set(float32Data);

  const source = audioCtx.createBufferSource();
  source.buffer = buffer;
  source.connect(audioCtx.destination);

  // If behind real-time, jump ahead slightly (10ms) to avoid choppy audio
  if (nextStartTime < audioCtx.currentTime) {
    nextStartTime = audioCtx.currentTime + safeDelay;
  }
  source.start(nextStartTime);
  nextStartTime += buffer.duration;
}

listen_btn.addEventListener("click", () => {
  audioCtx = new AudioContext({ sampleRate: 48000 });
  const protocol = location.protocol === "https:" ? "wss:" : "ws:";
  const socket = new WebSocket(`${protocol}//${location.host}/ws/listen`);
  socket.binaryType = "arraybuffer";
  if (socket) {
    socket.onopen = () => {
      statusElement.textContent = `Listening to audio... chunk num ${chunkCount}`;
    };
  } else {
    statusElement.textContent = "Error: WebSocket connection failed";
  }

  //512 is our buffer size for audio chunks
  socket.onmessage = (event) => {
    chunkCount++;
    statusElement.textContent = `Listening to audio... chunk num ${chunkCount}`;
    const int16 = new Int16Array(event.data);
    const float32 = new Float32Array(int16.length);
    for (let i = 0; i < int16.length; i++) {
      float32[i] = int16[i] / 32768.0;
    }
    playChunk(float32);
  };
  socket.onerror = (err) => {
    statusElement.textContent = "Error: WebSocket connection failed";
  };
});
