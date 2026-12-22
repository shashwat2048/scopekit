// Draw already-decoded, equal-size horizontal slices in bottom-to-top order.
// The caller owns the canvas, scale, clear pass and any animation loop.
// All lengths are canvas units, yaw and elevation are radians.
export function drawStack(ctx, layers, { x, y, yaw = 0, elevation = Math.PI / 5,
                                        step = 1, scale = 1 } = {}) {
  if (!layers.length) return;
  if (![x, y, yaw, elevation, step, scale].every(Number.isFinite) ||
      elevation < 0 || elevation > Math.PI / 2 || step <= 0 || scale <= 0) {
    throw new RangeError('Check center, angle, layer step and scale.');
  }
  const width = layers[0].naturalWidth ?? layers[0].width;
  const height = layers[0].naturalHeight ?? layers[0].height;
  if (!width || !height || layers.some(layer =>
    (layer.naturalWidth ?? layer.width) !== width ||
    (layer.naturalHeight ?? layer.height) !== height)) {
    throw new RangeError('Decode equal-size slices before drawing.');
  }

  ctx.save();
  try {
    ctx.imageSmoothingEnabled = false;
    ctx.translate(x, y);
    ctx.scale(scale, scale);
    const stride = step * Math.cos(elevation);
    const depth = Math.max(Math.sin(elevation), Math.min(1, step / height));
    for (let i = 0; i < layers.length; i++) {
      ctx.save();
      try {
        ctx.translate(0, ((layers.length - 1) / 2 - i) * stride);
        ctx.scale(1, depth);
        ctx.rotate(yaw);
        ctx.drawImage(layers[i], -width / 2, -height / 2, width, height);
      } finally {
        ctx.restore();
      }
    }
  } finally {
    ctx.restore();
  }
}
