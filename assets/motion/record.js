/* Record the stage frame by frame.

   Not a screen capture: the page is told what time it is, the frame is
   photographed, and only then does the clock move. Nothing can drop a
   frame, the result is identical on every run, and the machine can take
   as long as it likes over a frame the browser would have had 33ms for. */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const FPS = 30;
const DUR = 12;
const W = 1600, H = 1000;
const OUT = path.join(__dirname, 'frames');

(async () => {
  fs.rmSync(OUT, { recursive: true, force: true });
  fs.mkdirSync(OUT, { recursive: true });

  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await pg.goto('file://' + path.join(__dirname, 'stage.html'), { waitUntil: 'networkidle' });
  await pg.evaluate(() => document.fonts.ready);
  await pg.waitForTimeout(400);

  const total = FPS * DUR;
  for (let i = 0; i < total; i++) {
    await pg.evaluate(t => window.setFrame(t), i / FPS);
    await pg.screenshot({ path: path.join(OUT, String(i).padStart(4, '0') + '.png') });
    if (i % 60 === 0) process.stdout.write(`${i}/${total} `);
  }
  console.log('\nframes done');
  await b.close();
})();
