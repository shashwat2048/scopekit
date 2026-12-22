import assert from 'node:assert/strict';
import { adaptiveMotion } from '../skills/animator/motion.mjs';
import { drawStack } from '../skills/sprite-stacking/sprites.mjs';

function fakeWindow(reduced = false) {
  const listeners = new Map();
  let nextFrame = 0;
  let observer;
  const pending = new Map();
  const events = {
    addEventListener(name, cb) { listeners.set(name, cb); },
    removeEventListener(name, cb) {
      assert.equal(listeners.get(name), cb);
      listeners.delete(name);
    }
  };
  const media = { ...events, matches: reduced };
  globalThis.document = { ...events, hidden: false };
  globalThis.window = {
    matchMedia: () => media,
    requestAnimationFrame(fn) { pending.set(++nextFrame, fn); return nextFrame; },
    cancelAnimationFrame(id) { pending.delete(id); },
    IntersectionObserver: class {
      constructor(fn) { observer = fn; }
      observe() {}
      disconnect() { observer = null; }
    }
  };
  return {
    frame(t) {
      assert.equal(pending.size, 1);
      const [[id, cb]] = pending;
      pending.delete(id);
      cb(t);
    },
    idle() { assert.equal(pending.size, 0); },
    visible(v) { observer([{isIntersecting:v}]); },
    hidden(v) { document.hidden = v; listeners.get('visibilitychange')(); },
    reduce(v) { media.matches = v; listeners.get('change')(); },
    cleaned() {
      assert.equal(pending.size, 0);
      assert.equal(listeners.size, 0);
      assert.equal(observer, null);
    }
  };
}

function simulate() {
  const draws = [], misses = [];
  let stills = 0;
  const loop = adaptiveMotion({}, {
    draw: frame => draws.push(frame),
    still: () => stills++,
    onMiss: sample => misses.push(sample)
  });
  return {loop, draws, misses, stills: () => stills};
}

function timing() {
  const screen = fakeWindow();
  const ui = simulate();
  screen.idle();
  screen.visible(true);
  for (const ms of [0, 16, 32, 82, 132, 182, 232]) screen.frame(ms);
  assert.equal(ui.misses.length, 4);
  assert.equal(ui.draws[3].quality,'full');
  assert.equal(ui.draws[4].quality,'light');
  assert.equal(ui.stills(), 1);
  screen.idle();
  ui.loop.dispose();
  screen.cleaned();
}

function preferences() {
  const screen = fakeWindow(true);
  const ui = simulate();
  screen.visible(true);
  screen.idle();
  assert.ok(ui.stills() > 0);
  screen.reduce(false);
  screen.frame(0);
  screen.frame(16);
  screen.hidden(true);
  screen.idle();
  screen.hidden(false);
  screen.frame(8000);
  assert.equal(ui.draws[2].elapsedMs,16);
  screen.visible(false);
  screen.idle();
  screen.visible(true);
  screen.frame(12000);
  ui.loop.pause();
  screen.idle();
  ui.loop.resume();
  screen.frame(24000);
  screen.reduce(true);
  screen.idle();
  assert.equal(ui.misses.length,0);
  ui.loop.dispose();
  ui.loop.dispose();
  screen.cleaned();
}

function slices() {
  let count = 0;
  const calls = [];
  const ctx = {
    save(){count++;},
    restore(){count--;},
    rotate(angle){calls.push(['r',angle]);},
    translate(x,y){calls.push(['t',x,y]);},
    scale(){},
    drawImage(layer,x,y){calls.push([layer.id,x,y]);}
  };
  const layers = ['base','lid'].map(id => ({id,width:8,height:6}));
  const params = {x:80,y:60,yaw:Math.PI/2,elevation:Math.PI/3,step:2};
  drawStack(ctx,layers,params);
  assert.equal(count,0);
  assert.deepEqual(calls[0],['t',80,60]);
  assert.deepEqual(calls[3],['base',-4,-3]);
  assert.deepEqual(calls[6],['lid',-4,-3]);
  assert.ok(calls[1][2]>calls[4][2]);
  assert.throws(()=>drawStack(ctx,layers,{...params,step:-1}),RangeError);
  assert.throws(()=>drawStack(ctx,[layers[0],{width:4,height:6}],params),RangeError);
  ctx.drawImage=()=>{throw Error('invalid image');};
  assert.throws(()=>drawStack(ctx,layers,params),/invalid image/);
  assert.equal(count,0);
}

({timing,preferences,slices})[process.argv[2]]();
