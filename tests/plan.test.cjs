// From the repository root, run node --test tests/plan.test.cjs
'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { validate, csv, prompt } = require('../web/plan.js');

function shot(start = 0, end = 3) {
  return {
    name: 'Pier', start, end, lens: 35.5,
    from: [0, 0, 1.5], to: [2, 0, 1.5],
    aim_from: [0, 5, 1.5], aim_to: [2, 5, 1.5],
    note: 'Follow the waterline.'
  };
}

function plan() {
  return { version: 1, title: 'Harbor', fps: 24, seconds: 3, shots: [shot()] };
}

test('offline script exposes only window.ShotPlan with no imports or DOM', () => {
  const scope = { window: {} };
  vm.runInNewContext(fs.readFileSync(require.resolve('../web/plan.js'), 'utf8'), scope);
  assert.deepEqual(Object.keys(scope), ['window']);
  assert.deepEqual(Object.keys(scope.window), ['ShotPlan']);
  const api = scope.window.ShotPlan;
  assert.deepEqual(Object.keys(api).sort(), ['csv', 'prompt', 'validate']);
  const p = plan();
  assert.equal(api.validate(p), p);
  assert.equal(api.csv(p), csv(p));
});

test('all four supplied plans work unchanged in both languages', () => {
  for (const name of ['taipei', 'jiufen', 'zhengbin', 'yehliu']) {
    const file = path.join(__dirname, '..', 'examples', name + '.json');
    const p = JSON.parse(fs.readFileSync(file, 'utf8'));
    const before = JSON.stringify(p);
    assert.equal(validate(p), p);
    for (const zh of [false, true]) {
      const data = csv(p, zh);
      assert.equal(data.split('\r\n').length, p.shots.length + 2);
      assert.ok(data.includes(zh ? p.shots[0].name_zh : p.shots[0].name));
    }
    assert.equal(JSON.stringify(p), before);
  }
});

test('plan and shot shapes reject missing keys, unknown keys and malformed containers', () => {
  for (const p of [null, [], 1, 'plan', ...[[], null, {}, [null], Array(2)].map(shots => ({ ...plan(), shots }))]) {
    assert.throws(() => validate(p));
  }
  for (const select of [p => p, p => p.shots[0]]) {
    for (const key of Object.keys(select(plan()))) {
      const p = plan();
      delete select(p)[key];
      assert.throws(() => validate(p), /missing/);
    }
    const p = plan();
    select(p).typo = 'extra';
    assert.throws(() => validate(p), /unknown fields typo/);
  }
});

test('required and optional single-line text counts code points and rejects lone surrogates', () => {
  for (const key of ['title', 'title_zh', 'name', 'name_zh', 'note', 'note_zh']) {
    const p = plan();
    const obj = key.startsWith('title') ? p : p.shots[0];
    obj[key] = '🌊'.repeat(400);
    validate(p);
    for (const value of [null, '', ' 　', 'a\nb', 'a\t', '\u007f', '\u0085', '\u2028', 'a\u2029b',
      '\ud800', 'x\udfff', '🌊'.repeat(401)]) {
      obj[key] = value;
      assert.throws(() => validate(p), /one line/);
    }
  }
});

test('settings and optics require bounded numbers with no coercion', () => {
  for (const [key, values] of Object.entries({
    version: [0, 2, true, '1'], fps: [0, 121, 23.98, '24', null], seconds: [0, 601, 3.5, true],
    lens: [7.99, 400.01, '35', true, Infinity, NaN]
  })) {
    for (const value of values) {
      const p = plan();
      (key === 'lens' ? p.shots[0] : p)[key] = value;
      assert.throws(() => validate(p), new RegExp(key));
    }
  }
  for (const [seconds, fps, lens] of [[1, 2, 8], [2, 1, 35.5], [600, 120, 400]]) {
    validate({ ...plan(), seconds, fps, shots: [{ ...shot(0, seconds), lens }] });
  }
});

test('all four positions require exactly three finite numbers', () => {
  for (const key of ['from', 'to', 'aim_from', 'aim_to']) {
    const p = plan();
    p.shots[0][key] = [100000, -100000, 0];
    validate(p);
    for (const v of [null, '123', [0, 0], Array(3), [0, 0, 0, 0], [true, 0, 0], [0, '1', 0],
      [0, 0, Infinity], [NaN, 0, 0], [-100001, 0, 0], [0, 0, 100001]]) {
      p.shots[0][key] = v;
      assert.throws(() => validate(p), /metres/);
    }
  }
});

test('timeline covers exactly the runtime with whole-second cuts and two or more frames per shot', () => {
  for (const shots of [[shot(1, 3)], [shot(false, 3)], [shot(0, '3')], [shot(0, 4)], [shot(0, 2)],
    [shot(0, 1.5), shot(1.5, 3)], [shot(0, 1), shot(2, 3)], [shot(0, 2), shot(1, 3)],
    [shot(0, 2), shot(2, 2), shot(2, 3)]]) {
    assert.throws(() => validate({ ...plan(), shots }), /start at|last cut/);
  }
  const shots = Array.from({ length: 100 }, (_, i) => shot(i, i + 1));
  validate({ ...plan(), shots, seconds: 100 });
  assert.throws(() => validate({ ...plan(), shots, seconds: 100, fps: 1 }), /two frames/);
  shots.push(shot(100, 101));
  assert.throws(() => validate({ ...plan(), shots, seconds: 101 }), /1–100 shots/);
});

test('target separation includes endpoints, an off-center crossing and the 1e-10 tolerance', () => {
  const p = { ...plan(), seconds: 1, fps: 2, shots: [shot(0, 1)] };
  const s = p.shots[0];
  for (const [a, b] of [[0, 5], [5, 0], [1, -3], [5, 5], [1, 2], [2, 1]]) {
    s.aim_from = [0, a, 1.5];
    s.aim_to = [2, b, 1.5];
    if (a * b <= 0) assert.throws(() => validate(p), /target/);
    else validate(p);
  }
  // At t=1/4 the camera and target have identical X positions, between both frames.
  for (const y of [0.00999, 0.01 - 2e-10, 0.01 - 5e-11, 0.01, 0.02]) {
    s.aim_from = [1, y, 1.5];
    s.aim_to = [-1, y, 1.5];
    if (y < 0.01 - 1e-10) assert.throws(() => validate(p), /target/);
    else validate(p);
  }
  s.from = s.to = [99999, 0, 0];
  s.aim_from = s.aim_to = [99999.01, 0, 0];
  validate(p);
});

test('CSV matches Python header, BOM, JSON vectors, CRLFs and one-based inclusive frames', () => {
  const p = { ...plan(), shots: [shot(0, 1), shot(1, 3)] };
  p.shots[1].to = [-0.00001, 0, 1.5];
  assert.equal(csv(p),
    '\uFEFFshot,name,start_s,end_s,first_frame,last_frame,lens_mm,from,to,aim_from,aim_to,note\r\n' +
    '1,Pier,0,1,1,24,35.5,"[0, 0, 1.5]","[2, 0, 1.5]","[0, 5, 1.5]","[2, 5, 1.5]",Follow the waterline.\r\n' +
    '2,Pier,1,3,25,72,35.5,"[0, 0, 1.5]","[-1e-05, 0, 1.5]","[0, 5, 1.5]","[2, 5, 1.5]",Follow the waterline.\r\n');
  p.shots[1].start = 0;
  assert.throws(() => csv(p), /shot 2/);
});

test('CSV quotes commas and double quotes, guards spreadsheet formulas and falls back per field', () => {
  for (const prefix of '=+-@') {
    const p = plan();
    const s = p.shots[0];
    s.name = prefix + '1';
    s.note = '  ' + prefix + 'Pier, "A"';
    assert.ok(csv(p).includes("1,'" + prefix + '1,'));
    assert.ok(csv(p).endsWith(',"\'  ' + prefix + 'Pier, ""A"""\r\n'));
    assert.equal(csv(p, true), csv(p));
    s.name_zh = '　' + prefix + '港';
    assert.ok(csv(p, true).includes("1,'　" + prefix + '港,'));
    assert.ok(csv(p, true).includes('Pier, ""A""'));
    s.note_zh = prefix + '港, "水線"';
    assert.ok(csv(p, true).endsWith(',"\'' + prefix + '港, ""水線"""\r\n'));
    assert.ok(!csv(p).includes('水線'));
  }
});

test('both prompt languages quote free text and provide a valid self-contained example', () => {
  const place = 'Pier "A"\n入口';
  const mood = 'Blue hour\nGlass "roof"';
  for (const zh of [false, true]) {
    const output = prompt({ place, seconds: 17, fps: 25, mood, zh });
    assert.ok(output.includes(JSON.stringify(place)));
    assert.ok(output.includes(JSON.stringify(mood)));
    assert.ok(output.includes(zh ? '只輸出' : 'Return only'));
    for (const token of ['425', '0.01', 'shotplan.json', '1 MiB', 'Blender', '3840 × 2160']) {
      assert.ok(output.includes(token));
    }
    const lines = output.split('\n').filter(line => line.startsWith('{'));
    assert.equal(lines.length, 1);
    const sample = validate(JSON.parse(lines[0]));
    assert.equal(sample.seconds, 17);
    assert.equal(sample.fps, 25);
    assert.ok(sample.title_zh && sample.shots[0].note_zh && sample.shots[0].name_zh);
  }
});

test('prompt accepts an omitted mood and checks whether a plan is possible', () => {
  const settings = { place: 'Jiufen', seconds: 1, fps: 2 };
  assert.ok(!prompt(settings).includes('undefined'));
  for (const invalid of [{ place: '   ' }, { fps: 1 }, { fps: 121 }, { seconds: 0 }, { seconds: 601 }]) {
    assert.throws(() => prompt({ ...settings, ...invalid }));
  }
});
