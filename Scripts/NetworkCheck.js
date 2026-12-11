// Quantumult X manual network check. No identifiers, credentials, or request bodies collected.
const checks = [
  ["GitHub resource", "https://raw.githubusercontent.com/BeynonGou/QuantumultX-Ultimate/main/README.md"],
  ["HTTP response", "https://www.gstatic.com/generate_204"]
];
async function probe(item) {
  const start = Date.now();
  try {
    const r = await $task.fetch({url:item[1],method:"GET",opts:{"auto-cookie":false,"redirection":false,"skip-cert-verify":false}});
    return item[0] + ": HTTP " + r.statusCode + ", " + (Date.now()-start) + " ms";
  } catch (_) { return item[0] + ": request failed"; }
}
Promise.all(checks.map(probe)).then(lines => {
  $notify("Ultimate 网络检测", "手动 HTTP 检测（非节点测速）", lines.join("\n")); $done();
}, () => { $notify("Ultimate 网络检测", "", "检测失败"); $done(); });
