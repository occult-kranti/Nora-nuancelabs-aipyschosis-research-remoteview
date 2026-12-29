/* Offline motion card exporters. renderCard(item, phase) supplies trusted,
   self-contained SVG. Both exports sample the same 2.4-second cycle. */
(() => {
  'use strict';
  const W = 360, H = 240, COUNT = 24, STEP = 100;
  const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

  async function prepare(item) {
    if (!item || item.category !== 'motion') throw new Error('Choose a motion card to export.');
    const surface = document.createElement('canvas');
    surface.width = W;
    surface.height = H;
    const context = surface.getContext('2d', {alpha: false, willReadFrequently: true});
    if (!context) throw new Error('Canvas rendering is unavailable in this browser.');
    const images = await Promise.all(Array.from({length: COUNT}, (_, i) => new Promise((resolve, reject) => {
      const image = new Image(W, H);
      image.onload = () => resolve(image);
      image.onerror = () => reject(new Error('Could not load animation frame ' + (i + 1) + '.'));
      image.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(renderCard(item, i / COUNT));
    })));
    function draw(i) {
      context.fillStyle = '#ffffff';
      context.fillRect(0, 0, W, H);
      context.drawImage(images[i], 0, 0, W, H);
    }
    return {surface, context, draw};
  }

  // Use one color table for the whole cycle to avoid frame-to-frame color shifts.
  // Accumulating at six bits per channel bounds memory even with many gradients.
  function colorKey(p, i) {
    return ((p[i] >> 2) << 12) | ((p[i+1] >> 2) << 6) | (p[i+2] >> 2);
  }

  function quantize(frames) {
    const bins = new Map();
    for (const p of frames) {
      for (let i = 0; i < p.length; i += 4) {
        const key = colorKey(p, i);
        let b = bins.get(key);
        if (!b) {
          b = {key, r: 0, g: 0, b: 0, n: 0};
          bins.set(key, b);
        }
        b.r += p[i];
        b.g += p[i+1];
        b.b += p[i+2];
        b.n++;
      }
    }
    const colors = Array.from(bins.values());
    for (const b of colors) {
      b.r /= b.n;
      b.g /= b.n;
      b.b /= b.n;
    }
    function box(list) {
      let channel = 'r', range = 0, weight = 0;
      for (const x of list) weight += x.n;
      for (const c of ['r', 'g', 'b']) {
        let min = 255, max = 0;
        for (const x of list) {
          min = Math.min(min, x[c]);
          max = Math.max(max, x[c]);
        }
        if (max - min > range) {
          channel = c;
          range = max - min;
        }
      }
      return {list, channel, weight, priority: range * Math.sqrt(weight)};
    }
    // Split a box at its weighted median along the widest color channel.
    const boxes = [box(colors)];
    while (boxes.length < 256) {
      let j = 0;
      for (let k = 1; k < boxes.length; k++) {
        if (boxes[k].priority > boxes[j].priority) j = k;
      }
      if (!boxes[j].priority) break;
      const {list, channel, weight} = boxes[j];
      list.sort((a, b) => a[channel] - b[channel]);
      let split = 0, mass = 0;
      while (split < list.length - 1 && mass < weight / 2) mass += list[split++].n;
      boxes[j] = box(list.slice(0, split));
      boxes.push(box(list.slice(split)));
    }
    const palette = new Uint8Array(768);
    const index = new Uint8Array(1 << 18);
    boxes.forEach(({list, weight}, slot) => {
      let r = 0, g = 0, b = 0;
      for (const x of list) {
        index[x.key] = slot;
        r += x.r * x.n;
        g += x.g * x.n;
        b += x.b * x.n;
      }
      palette.set([Math.round(r / weight), Math.round(g / weight), Math.round(b / weight)], slot * 3);
    });
    return {palette, index};
  }

  // GIF89a LZW, least significant bit first, written in 255-byte sub-blocks.
  function lzw(pixels, bytes) {
    const clear = 256, end = 257, dict = new Map();
    let next = 258, width = 9, pending = 0, bits = 0, block = -1;
    bytes.push(8);
    function byte(value) {
      if (block < 0 || bytes[block] === 255) {
        block = bytes.length;
        bytes.push(0);
      }
      bytes[block]++;
      bytes.push(value & 255);
    }
    function emit(code) {
      pending |= code << bits;
      bits += width;
      while (bits >= 8) {
        byte(pending);
        pending >>>= 8;
        bits -= 8;
      }
      if (next === (1 << width) && width < 12) width++;
    }
    emit(clear);
    let prefix = pixels[0];
    for (let i = 1; i < pixels.length; i++) {
      const suffix = pixels[i], pair = (prefix << 8) | suffix;
      const code = dict.get(pair);
      if (code !== undefined) {
        prefix = code;
      } else {
        emit(prefix);
        if (next < 4096) dict.set(pair, next++);
        else {
          emit(clear);
          dict.clear();
          next = 258;
          width = 9;
        }
        prefix = suffix;
      }
    }
    emit(prefix);
    emit(end);
    if (bits) byte(pending);
    bytes.push(0);
  }

  async function cardGif(item) {
    const {context, draw} = await prepare(item);
    const frames = [];
    for (let i = 0; i < COUNT; i++) {
      draw(i);
      frames.push(context.getImageData(0, 0, W, H).data);
    }
    await sleep(0);
    const {palette, index} = quantize(frames);
    const bytes = [];
    const word = n => bytes.push(n & 255, n >>> 8);
    const ascii = s => { for (const c of s) bytes.push(c.charCodeAt(0)); };
    ascii('GIF89a');
    word(W);
    word(H);
    bytes.push(0xf7, 0, 0, ...palette, 0x21, 0xff, 11);
    ascii('NETSCAPE2.0');
    bytes.push(3, 1, 0, 0, 0);
    let previous;
    for (let f = 0; f < COUNT; f++) {
      const pixels = new Uint8Array(W * H), p = frames[f];
      let left = W, right = -1, top = H, bottom = -1;
      for (let i = 0; i < pixels.length; i++) {
        pixels[i] = index[colorKey(p, 4 * i)];
        if (!previous || pixels[i] !== previous[i]) {
          const x = i % W, y = (i / W) | 0;
          if (x < left) left = x;
          if (x > right) right = x;
          if (y < top) top = y;
          if (y > bottom) bottom = y;
        }
      }
      // Keep the previous frame and redraw only the changed rectangle.
      if (right < 0) left = right = top = bottom = 0;
      const width = right - left + 1, height = bottom - top + 1;
      const crop = new Uint8Array(width * height);
      for (let y = top; y <= bottom; y++) {
        crop.set(pixels.subarray(y * W + left, y * W + right + 1), (y - top) * width);
      }
      bytes.push(0x21, 0xf9, 4, 4);
      word(STEP / 10);
      bytes.push(0, 0, 0x2c);
      word(left);
      word(top);
      word(width);
      word(height);
      bytes.push(0);
      lzw(crop, bytes);
      previous = pixels;
      if (f % 8 === 0) await sleep(0);
    }
    bytes.push(0x3b);
    return new Blob([Uint8Array.from(bytes)], {type: 'image/gif'});
  }

  async function cardVideo(item) {
    const unsupported = 'This browser cannot record WebM. Download the GIF instead.';
    if (typeof MediaRecorder !== 'function' || !MediaRecorder.isTypeSupported) throw new Error(unsupported);
    const mimeType = ['video/webm;codecs=vp8', 'video/webm;codecs=vp9', 'video/webm']
      .find(type => MediaRecorder.isTypeSupported(type));
    if (!mimeType) throw new Error(unsupported);
    const {surface, draw} = await prepare(item);
    if (!surface.captureStream) throw new Error(unsupported);
    draw(0);
    const stream = surface.captureStream(30);
    let recorder, timeout;
    try {
      recorder = new MediaRecorder(stream, {mimeType, videoBitsPerSecond: 1500000});
      const chunks = [];
      let finish, failure;
      const stopped = new Promise(resolve => { finish = resolve; });
      recorder.ondataavailable = e => { if (e.data.size) chunks.push(e.data); };
      recorder.onstop = () => finish();
      recorder.onerror = e => { failure = e.error || new Error(unsupported); finish(); };
      recorder.start();
      const start = performance.now();
      for (let i = 0; i < COUNT; i++) {
        if (failure) throw failure;
        if (document.hidden) throw new Error('Keep this tab visible while exporting video. Please try again.');
        draw(i);
        await sleep(Math.max(1, start + (i + 1) * STEP - performance.now()));
      }
      if (failure) throw failure;
      if (recorder.state !== 'recording') throw new Error(unsupported);
      recorder.stop();
      timeout = setTimeout(() => { failure = new Error('Video export timed out. Please try again.'); finish(); }, 10000);
      await stopped;
      if (failure) throw failure;
      if (!chunks.length) throw new Error(unsupported);
      return new Blob(chunks, {type: 'video/webm'});
    } finally {
      clearTimeout(timeout);
      if (recorder && recorder.state !== 'inactive') recorder.stop();
      stream.getTracks().forEach(track => track.stop());
    }
  }
  globalThis.cardGif = cardGif;
  globalThis.cardVideo = cardVideo;
})();
