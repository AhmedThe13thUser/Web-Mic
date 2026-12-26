class MicStreamProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    this.bufferSize = 1024; // ~21ms at 48kHz at 1024
    this.buffer = new Int16Array(this.bufferSize);
    this.offset = 0;
  }

  process(inputs) {
    const input = inputs[0];
    if (!input || !input[0]) return true;

    const channelData = input[0]; // Mono channel (Float32Array)

    for (let i = 0; i < channelData.length; i++) {
      // Clamp and convert Float32 (-1.0 to 1.0) to Int16 (-32768 to 32767)
      const s = Math.max(-1, Math.min(1, channelData[i]));
      this.buffer[this.offset++] = s < 0 ? s * 0x8000 : s * 0x7FFF;

      // Once buffer is full, send it to the main thread
      if (this.offset >= this.bufferSize) {
        // Send a copy of the underlying ArrayBuffer
        this.port.postMessage(this.buffer.buffer.slice(0));
        this.offset = 0;
      }
    }

    return true; // Keep processor alive
  }
}

registerProcessor('mic-stream-processor', MicStreamProcessor);