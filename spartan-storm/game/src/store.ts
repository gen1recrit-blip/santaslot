/** What may be remembered between visits: sound, music, turbo, the space bar. Never the bet, never the boost. */
export interface Set_ { sound: number; music: number; mute: boolean; turbo: boolean; space: boolean }
const K = 'spartan-storm', D: Set_ = { sound: .7, music: .4, mute: false, turbo: false, space: true };
export const set: Set_ = (() => { try { return { ...D, ...JSON.parse(localStorage.getItem(K) || '{}') }; } catch { return { ...D }; } })();
export const keepSet = () => { try { localStorage.setItem(K, JSON.stringify(set)); } catch { /* no store in this window */ } };
