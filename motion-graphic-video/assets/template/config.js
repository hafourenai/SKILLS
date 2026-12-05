// ===================== EDIT THIS FILE =====================
// Everything the video shows lives here. Times are in seconds.
// Scene `start`/`end` are absolute; every time INSIDE a scene (keys, callouts,
// taps) is LOCAL to that scene's start. Scenes may overlap ~0.5s for a crossfade.
window.CONFIG = {
  video: { w: 1920, h: 1080, duration: 18.3 },   // final fade-out uses the last 0.5s

  theme: {
    bgTop: '#291b2a', bgBottom: '#140e18',        // sample from the product's own screenshots
    accent: '#f0c58d',                             // buttons, highlights, rings, callout borders
    text: '#f6e8da', muted: '#a99aac', panel: 'rgba(34,23,38,.92)', btnText: '#2a1a22',
    serif: "'Lora', serif", sans: "'Poppins', sans-serif", serifStyle: 'italic',
    fonts: [],   // e.g. {family:'Lora', src:'assets/Lora-Italic.ttf', style:'italic', weight:'400 700'}
    blobs: [     // soft drifting colour glows; x,y are fractions of the frame, r in px
      { x: .30, y: .28, r: 760, c: '240,197,141', a: .10 },
      { x: .72, y: .70, r: 820, c: '255,110,150', a: .075 },
      { x: .52, y: .95, r: 700, c: '90,140,230',  a: .06 } ],
    particles: { n: 46, colors: ['240,197,141', '255,140,170', '150,180,255'] },
    vignette: .45, grain: .035
  },

  // 1) INTRO — logo pops in, title words rise, subtitle, button + cursor click
  intro: {
    start: 0, end: 4.8,
    logo: 'assets/logo.png', logoSize: 190, logoRadius: 44,
    title: [{ t: 'hei,' }, { t: 'aku' }, { t: 'Brand.', accent: true }], titleSize: 104,
    sub: 'one calm line that says what the product is for.',
    button: 'mulai'                                  // null = no button / cursor click
  },

  // 2) KINETIC TEXT — 1-2 lines slide up from masks, then orb + hero line with underline
  kinetic: {
    start: 4.4, end: 7.95,
    lines: [[{ t: 'line' }, { t: 'one', }, { t: 'here.', accent: true }],
            [{ t: 'line' }, { t: 'two' }, { t: 'here.', accent: true }]], lineSize: 124,
    orb: 'assets/orb.png', orbSize: 200,
    hero: [{ t: 'big' }, { t: 'closing' }, { t: 'line.', accent: true }], heroSize: 150
  },

  // 3) DEVICE — screenshot floats in 3D; camera visits callouts (coords are in DEVICE px,
  //    i.e. pixel coordinates of the image scaled to `width`)
  device: {
    start: 7.3, end: 15.4,
    src: 'assets/device.png', width: 2200,
    keys: [   // local time, zoom s, camera centre (cx,cy), tilt rx/ry in degrees
      { t: 0,   s: .55, cx: 1100, cy: 780, rx: 28, ry: -16 },
      { t: 1.3, s: .64, cx: 1100, cy: 632, rx: 10, ry: -10 },
      { t: 2.2, s: .98, cx: 1140, cy: 330, rx: 6,  ry: -5 },
      { t: 3.6, s: .98, cx: 1140, cy: 330, rx: 6,  ry: -5 },
      { t: 4.1, s: 1.05, cx: 1290, cy: 790, rx: 5, ry: -4 },
      { t: 7.4, s: 1.05, cx: 1290, cy: 790, rx: 5, ry: -4 },
      { t: 8.0, s: .70, cx: 1100, cy: 632, rx: 14, ry: 8 } ],
    callouts: [   // anchor x,y = the UI element; side = where the card sits
      { in: 2.25, out: 3.6, x: 1120, y: 160, side: 'above', gap: 90, icon: 'shield',
        title: 'Feature one', sub: 'short supporting line' },
      { in: 4.2, out: 5.85, x: 1286, y: 845, side: 'below', gap: 95, icon: 'chat',
        title: 'Feature two', sub: 'short supporting line' } ],
    taps: [       // optional: cursor clicks a UI element (rect centred on x,y)
      { at: 5.5, x: 1121, y: 744, w: 378, h: 56, from: { x: 1620, y: 930 } } ]
  },

  // 4) END CARD
  end: {
    start: 14.8, end: 18.3,
    logo: 'assets/logo.png', logoSize: 170, logoRadius: 40,
    wordmark: 'brand', wordmarkSize: 170,
    tagline: 'the closing line.', url: 'example.com'
  }
};
