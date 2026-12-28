// which picture is thrown away while something still holds it
(() => { const w = console.warn; window.W_ = {}; console.warn = (...a) => { if (String(a[1] ?? a[0]).includes('BindGroup')) { const s = (new Error()).stack.split('\n').slice(2, 9).map(x => x.trim().split(' ')[1]).join('<'); W_[s] = (W_[s] || 0) + 1; } else w(...a); }; return 'watching'; })()
