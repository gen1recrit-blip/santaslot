/** One sound machine for the studio intro and the game behind it (two scripts, so it hangs on the window), and the question whether this page may be heard yet. */
const G = globalThis as any;
/** the one AudioContext. Only to be asked for inside a touch, or after mayHear() said yes: made too early, some browsers complain in the console */
export const ears = (): AudioContext | null => { if (G.EARS) return G.EARS; const C = window.AudioContext ?? G.webkitAudioContext; if (!C) return null; try { return G.EARS = new C({ latencyHint: 'interactive' }); } catch { return null; } };
export const canHear = () => !!(window.AudioContext ?? G.webkitAudioContext);
/** a phone wants a first small sound inside the touch itself, then it lets the others through */
export function wakeEars(): Promise<boolean> { const c = ears(); if (!c) return Promise.resolve(false); try { const s = c.createBufferSource(); s.buffer = c.createBuffer(1, 1, 44100); s.connect(c.destination); s.start(); if (c.state === 'running') return Promise.resolve(true); return Promise.race([c.resume().then(() => c.state === 'running', () => false), new Promise<boolean>(r => setTimeout(() => r(c.state === 'running'), 900))]); } catch { return Promise.resolve(false); } }
/** May this page be heard before the first touch? It asks with an empty sound, so a no leaves nothing in the console. And a yes counts only when the sound machine really runs: an iPhone says "touched before" and still keeps it shut. */
export async function mayHear(url = './a/snd/hush.mp3'): Promise<boolean> {
  if (!canHear()) return false; if (G.EARS?.state === 'running') return true; const N = navigator as any; let yes = !!G.EARS || !!N.userActivation?.hasBeenActive;
  if (!yes) try { if (N.getAutoplayPolicy) yes = N.getAutoplayPolicy('audiocontext') === 'allowed'; else { const a = new Audio(url); a.volume = .01; await a.play(); a.pause(); yes = true; } } catch { /* not before a touch */ } return yes ? wakeEars() : false;
}
