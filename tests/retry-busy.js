// The live tests open thousands of pages in a row, far faster than a person, and GitHub then answers some requests with
// "busy" (429 or 5xx). Each such file is asked for again, slowly: it leaves the failure list only if it really arrives.
module.exports = async bad => {
  for (let i = bad.length - 1; i >= 0; i--) {
    const m = /^(429|5\d\d) (https:\/\/.+)$/.exec(bad[i]); if (!m) continue;
    for (let t = 0; t < 5; t++) {
      await new Promise(r => setTimeout(r, 3000 + 4000 * t));
      try { const r = await fetch(m[2]); const n = (await r.arrayBuffer()).byteLength; if (r.ok && n > 0) { bad.splice(i, 1); break; } } catch (e) { /* try again */ }
    }
  }
};
