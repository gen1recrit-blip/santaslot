// Garden Stash - the one place to tweak timings, volumes and effect intensities (owner, 2026-11-24 final pass:
// "keep all timings, volumes and effect intensities in one config file"). Loaded before everything else; the game,
// specialfx.js and scenefx.js read these at startup. Colours are 0xRRGGBB, times are milliseconds unless noted,
// "turbo" means the Rapid button (or a skipped round): effects then run at turboFactor of their length or are skipped.
window.GAME_CONFIG = {
  turboFactor: 1 / 3,

  // ---------------------------------------------------------------- special symbols (specialfx.js)
  specials: {
    symbols: ["BS", "DS", "ZP", "ST", "GT", "GP"],   // math: scatters BS DS (tokens), features ZP ST GT GP
    // sparks: the landing / trigger burst's colours; life: the symbol's own small idle life (specialfx.js LIFE)
    perSymbol: {
      BS: { glow: 0x5FE04A, rays: 0xEAFFB8, shake: true,  sparks: [0x5FE04A, 0xB6FF7A, 0xFFFFFF, 0xFFD23C], life: "flutter" },   // Lucky Clover: clover green, gold glints
      DS: { glow: 0x7FB4FF, rays: 0xDCEBFF, shake: true,  sparks: [0xFFFFFF, 0xBFD8FF, 0x7FB4FF], life: "stars" },              // Moonlight House: blue-white
      ZP: { glow: 0x4FC3FF, rays: null, shake: false, sparks: [0x4FC3FF, 0xFFFFFF, 0xC9ECFF] },                                  // Magic Shovel: electric blue
      ST: { glow: 0xC48A4A, rays: null, shake: false, sparks: [0x7A4E2B, 0xA06B3C, 0xD9A66B] },                                  // Hungry Mole: dirt
      GT: { glow: 0xFFD23C, rays: 0xFFF1A8, shake: false, sparks: [0xFFD23C, 0xFFF1A8, 0xFFFFFF, 0xF5A623] },                    // Golden Mole: gold
      GP: { glow: 0xFF5A3C, rays: null, shake: false, sparks: [0x6DCC3A, 0x3E9A22, 0xB6FF7A] },                                  // Mean Mower: red glow, grass
    },
    // the clover's leaves flutter: a slow sway, a quick shiver now and then, and a small leaf drifting off
    life: { flutter: { swayDeg: 2.4, swayMs: 1900, shiverEvery: [2600, 5200], shiverDeg: 7, shiverMs: 420, leafEvery: [1800, 3600], leafColours: [0x5FE04A, 0x8BEF5A, 0x3FAF2E] } },
    dim: { others: .4, inMs: 220, outMs: 320 },   // a trigger: everything that is not a triggering symbol dims to this
    idle: {
      glowColour: 0xFFC83C, glowScale: 1.25, glowAlpha: [.32, .62], pulseSeconds: 2.2,
      rays: true, rayColour: 0xFFE08A, rayAlpha: .42, rayCount: 12, raySpin: .22, rayScale: 1.45,
      shine: true, shineEvery: [4.5, 7.5], shineSeconds: .55, shineAlpha: .75, shineWidth: .32,
    },
    land: {
      squash: [1.25, .9, 1], ms: 520,
      sparks: 18, sparkColours: [0xFFD23C, 0xFFF1A8, 0xFFFFFF, 0xF5A623], sparkSpeed: [3.2, 7.5], sparkLife: [380, 700],
      shakePx: 3, shakeMs: 130, sound: null,
    },
    anticipation: { pulseMul: 2.6, sound: "anticRiser" },
    trigger: { scale: 1.22, ms: 1500, glowAlpha: .95, rayAlpha: .6, sparks: 46, sparkSpeed: [5, 12], sparkLife: [600, 1100] },
  },

  // ---------------------------------------------------------------- each paying symbol's own win (specialfx.js win())
  // motion: bounce | flap | rumble | tilt | float | pulse   particles: puffs | feathers | straw | bits | zap | rings | bubbles
  wins: {
    highScale: 1.6,     // high-pays throw this many more particles, bigger
    perCell: 6,         // particles per winning cell (a low-pay), before highScale
    ms: 700,
    H1: { motion: "float",  particles: "bubbles",  colours: [0x9FF0FF, 0xFFFFFF, 0x3FD0E8] },   // Space Cow
    H2: { motion: "float",  particles: "rings",    colours: [0x8EDB1E, 0xE2FFB0] },             // Alien
    H3: { motion: "rumble", particles: "zap",      colours: [0xFF2E9A, 0x4FE8FF, 0xFFFFFF] },   // Ray Gun
    H4: { motion: "pulse",  particles: "rings",    colours: [0xA64DF0, 0xE3C2FF] },             // Alien Cow
    L1: { motion: "flap",   particles: "feathers", colours: [0xE8342A, 0xFFD23C, 0x3FA9F5, 0x5FD12A] },   // Tinfoil Rooster
    L2: { motion: "bounce", particles: "puffs",    colours: [0xFFFFFF, 0xF1EEE6] },             // Sheep
    L3: { motion: "rumble", particles: "straw",    colours: [0xF2C14E, 0xFFE08A] },             // Wheelbarrow
    L4: { motion: "tilt",   particles: "straw",    colours: [0xF2C14E, 0xE0A93A, 0xFFE08A] },   // Hay Bale
    L5: { motion: "bounce", particles: "bits",     colours: [0xFF8A1F, 0xFFB15C, 0x3E9A22] },   // Pumpkin
  },

  particles: { max: 180 },   // every burst together; the oldest give way

  // ---------------------------------------------------------------- win tiers (x the bet; index.html WIN_TIERS reads these)
  tiers: [
    { at: 10,  label: "BIG WIN" },
    { at: 25,  label: "MEGA WIN" },
    { at: 50,  label: "EPIC WIN" },
    { at: 100, label: "GNOME-TASTIC!" },
  ],

  // ---------------------------------------------------------------- audio (index.html applies these over its tables)
  audio: {
    duckDb: -9,             // the music under a big-win screen or a bonus trigger
    duckInMs: 180, duckOutMs: 900,
    pitchJitter: .05,       // +-5% on every repeated sound (reel stops, symbol wins, ticks)
    reelStopSteps: [0, 1, 2, 3, 5, 6, 7],   // semitones, reel 1..7: a gentle rising step left to right
    maxSameSound: 3,        // copies of one sound alive at once
    levels: {               // in-game level overrides (0..1), from the audio audit (wins up, clicks down)
      line: .62, winText: .7, glowPulse: .5, sparkle: .5, glint: .5, countTick: .55, reels: .55, uiClick: .2, uiHover: .35,
      multSlam: .4, symVanish: .5,
    },
  },

  // ---------------------------------------------------------------- the gnome's sounds (index.html charVoice): chuckles and hoo-hoo, no words
  voice: { enabled: true, cooldownSec: 60, chance: .8, lines: { /* big_win: ["gnomeChuckle"], bonus: ["gnomeHooHoo"] - add when recorded */ } },   // big wins and bonus triggers only

  // ---------------------------------------------------------------- the farm behind the board (scenefx.js)
  scene: {
    grassSway: true,                  // a few tufts on the grassy left of the yard sway in the breeze
  },
};
