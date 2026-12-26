document.addEventListener("DOMContentLoaded", () => {
  const startBtn = document.getElementById("start-mic");
  const stopBtn = document.getElementById("stop-mic");
  const audioElement = document.getElementById("local-audio");

  // 1. Declare both variables in the outer scope
  let localStream = null;
  let audioContext = null;

  startBtn.addEventListener("click", async () => {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      alert(
        "Mic blocked: iPhone requires HTTPS when accessing over a local IP.",
      );
      return;
    }

    try {
      localStream = await navigator.mediaDevices.getUserMedia({
        audio: {
          noiseSuppression: true,
          echoCancellation: true,
          autoGainControl: true,
        },
        video: false,
      });

      audioElement.srcObject = localStream;
      await audioElement.play().catch(() => {});

      startBtn.disabled = true;
      stopBtn.disabled = false;

      // 2. Assign to the outer variable (removed `const`)
      audioContext = new AudioContext();
      await audioContext.audioWorklet.addModule("/src/worklet-processor.js");

      const source = audioContext.createMediaStreamSource(localStream);
      const workletNode = new AudioWorkletNode(
        audioContext,
        "mic-stream-processor",
      );
      source.connect(workletNode);

      const protocol = location.protocol === "https:" ? "wss:" : "ws:";
      const socket = new WebSocket(`${protocol}//${location.host}/ws/audio`);

      workletNode.port.onmessage = (event) => {
        if (socket.readyState === WebSocket.OPEN) {
          socket.send(event.data);
        }
      };
    } catch (err) {
      alert("Mic Error: " + err.name + " - " + err.message);
      console.error("Microphone access denied or unavailable:", err);
    }
  });

  stopBtn.addEventListener("click", () => {
    if (localStream) {
      localStream.getTracks().forEach((track) => track.stop());
      audioElement.srcObject = null;
      localStream = null;
    }

    // 3. Now stopBtn can access and close audioContext
    if (audioContext) {
      audioContext.close();
      audioContext = null;
    }

    startBtn.disabled = false;
    stopBtn.disabled = true;
  });
});
