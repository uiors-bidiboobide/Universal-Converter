async function loadBackends() {
  const el = document.getElementById("backends");
  try {
    const r = await fetch("/api/backends");
    const j = await r.json();
    el.textContent = JSON.stringify(j, null, 2);
  } catch (e) {
    el.textContent = "无法加载 /api/backends: " + (e && e.message ? e.message : e);
  }
}

document.getElementById("form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const err = document.getElementById("err");
  err.hidden = true;
  err.textContent = "";
  const form = ev.currentTarget;
  const fd = new FormData(form);
  const target = (fd.get("target_format") || "").toString().trim();
  if (!target) {
    err.textContent = "请填写目标格式";
    err.hidden = false;
    return;
  }
  fd.set("target_format", target);
  const srcFmt = (fd.get("source_format") || "").toString().trim();
  if (!srcFmt) fd.delete("source_format");
  fd.delete("magic_check");
  if (form.querySelector('input[name="magic_check"]')?.checked) fd.set("magic_check", "true");

  try {
    const res = await fetch("/api/convert", { method: "POST", body: fd });
    if (!res.ok) {
      let msg = res.statusText;
      try {
        const j = await res.json();
        if (j.detail) msg = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail);
      } catch (_) {}
      throw new Error(msg);
    }
    const blob = await res.blob();
    const cd = res.headers.get("Content-Disposition") || "";
    let name = "converted.bin";
    const m = /filename\*=UTF-8''([^;\n]+)|filename="([^"]+)"/i.exec(cd);
    if (m) name = decodeURIComponent(m[1] || m[2] || name);
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    a.click();
    URL.revokeObjectURL(url);
  } catch (e) {
    err.textContent = e && e.message ? e.message : String(e);
    err.hidden = false;
  }
});

loadBackends();
