// Puts text files in one .zip, uncompressed, so a single download can hold every piece. files: [[name, text]]
const TABLE = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
export const crc32 = b => { let c = 0xFFFFFFFF; for (const x of b) c = TABLE[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
export function zip(files, now = new Date()) {
  const enc = new TextEncoder(), parts = [], list = []; let at = 0;
  const nums = (...v) => { const b = new DataView(new ArrayBuffer(v.reduce((s, [n]) => s + n, 0))); let i = 0; for (const [n, x] of v) { n === 2 ? b.setUint16(i, x, true) : b.setUint32(i, x, true); i += n; } return new Uint8Array(b.buffer); };
  const time = now.getHours() << 11 | now.getMinutes() << 5 | now.getSeconds() >> 1, day = now.getFullYear() - 1980 << 9 | now.getMonth() + 1 << 5 | now.getDate();
  for (const [name, text] of files) {
    const n = enc.encode(name), d = enc.encode(text), about = [[2, 20], [2, 0x800], [2, 0], [2, time], [2, day], [4, crc32(d)], [4, d.length], [4, d.length], [2, n.length], [2, 0]]; // 0x800: names are UTF-8
    const head = nums([4, 0x04034b50], ...about); parts.push(head, n, d); list.push(nums([4, 0x02014b50], [2, 20], ...about, [2, 0], [2, 0], [2, 0], [4, 0], [4, at]), n); at += head.length + n.length + d.length;
  }
  const size = list.reduce((s, b) => s + b.length, 0);
  return new Blob([...parts, ...list, nums([4, 0x06054b50], [2, 0], [2, 0], [2, files.length], [2, files.length], [4, size], [4, at], [2, 0])], { type: 'application/zip' });
}
