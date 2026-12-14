const fields = {
  characters: document.querySelector("#characters"),
  lore: document.querySelector("#lore"),
  constraints: document.querySelector("#constraints"),
  concept: document.querySelector("#concept"),
  tone: document.querySelector("#tone"),
};
const status = document.querySelector("#status");
const ideasContainer = document.querySelector("#ideas");
const result = document.querySelector("#result");
let latestPackage = null;

const storageKeys = ["characters", "lore", "constraints"];
for (const key of storageKeys) {
  try {
    fields[key].value = localStorage.getItem(`mae-${key}`) || fields[key].value;
  } catch {
    // Storage may be disabled in private browsing; the form still works for this session.
  }
  fields[key].addEventListener("input", () => {
    try {
      localStorage.setItem(`mae-${key}`, fields[key].value);
    } catch {
      status.textContent = "Tarayıcı yerel kayda izin vermiyor; bilgiler sayfayı kapatana kadar kullanılabilir.";
    }
  });
}

function requestData() {
  return {
    characters: fields.characters.value,
    lore: fields.lore.value,
    constraints: fields.constraints.value,
    concept: fields.concept.value,
    tone: fields.tone.value,
  };
}

function setBusy(busy, message) {
  for (const id of ["ideas-button", "generate-button"]) {
    document.getElementById(id).disabled = busy;
  }
  if (message !== undefined) {
    status.classList.remove("error");
    status.textContent = message;
  }
}

async function post(path) {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(requestData()),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "İstek tamamlanamadı.");
  return data;
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

document.querySelector("#ideas-button").addEventListener("click", async () => {
  setBusy(true, "MAE için fikirler hazırlanıyor…");
  ideasContainer.replaceChildren();
  try {
    const data = await post("/api/ideas");
    for (const idea of data.ideas) {
      const card = element("button", "idea-card");
      card.type = "button";
      card.append(element("strong", "", idea.title), element("span", "", idea.summary));
      card.addEventListener("click", () => {
        fields.concept.value = idea.title;
        status.textContent = "Fikir seçildi. Bölüm taslağını hazırlayabilirsin.";
      });
      ideasContainer.append(card);
    }
    status.textContent = data.continuity_note || "Fikirler hazır.";
  } catch (error) {
    status.textContent = error.message;
    status.classList.add("error");
  } finally {
    setBusy(false);
  }
});

document.querySelector("#generate-button").addEventListener("click", async () => {
  setBusy(true, "MAE bölüm planı hazırlanıyor…");
  try {
    latestPackage = await post("/api/generate");
    renderPackage(latestPackage);
    result.hidden = false;
    status.textContent = "Taslak hazır. Kanon ve sahne ayrıntılarını yayın öncesi gözden geçir.";
    result.scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (error) {
    status.textContent = error.message;
    status.classList.add("error");
  } finally {
    setBusy(false);
  }
});

function renderPackage(data) {
  document.querySelector("#result-title").textContent = data.title;
  document.querySelector("#logline").textContent = data.logline;
  document.querySelector("#continuity-note").textContent = data.continuity_note;
  document.querySelector("#voiceover").textContent = data.voiceover;

  const report = data.automation;
  const reportBox = document.querySelector("#agent-report");
  const stages = document.querySelector("#agent-stages");
  stages.replaceChildren();
  if (report && Array.isArray(report.agents)) {
    reportBox.hidden = false;
    for (const agent of report.agents) {
      const item = element("div", "agent-stage");
      item.append(element("strong", "", agent.name), element("span", "", `${agent.task} · ${agent.status === "completed" ? "Tamamlandı" : "Kontrol gerekli"}`));
      stages.append(item);
    }
    const warnings = report.quality?.warnings || [];
    document.querySelector("#agent-quality").textContent = warnings.length
      ? `Kalite kontrolü: ${warnings.length} uyarı. ${warnings.join(" ")}`
      : "Kalite kontrolü: Yapısal kontroller başarılı. Yayın öncesi insan onayı yine gereklidir.";
    const caps = report.capabilities || {};
    document.querySelector("#agent-capabilities").textContent = `Bu sürüm: senaryo ${caps.script ? "✓" : "—"}, sahne komutları ${caps.scene_prompts ? "✓" : "—"}, ses metni ${caps.voiceover_text ? "✓" : "—"}, video render ${caps.video_rendering ? "✓" : "henüz yok"}, ses üretimi ${caps.audio_synthesis ? "✓" : "henüz yok"}, otomatik yayın ${caps.auto_publishing ? "✓" : "henüz yok"}.`;
  } else {
    reportBox.hidden = true;
  }

  const sceneList = document.querySelector("#scenes");
  sceneList.replaceChildren();
  for (const scene of data.scenes) {
    const card = element("article", "scene");
    const top = element("div", "scene-top");
    top.append(element("span", "scene-time", scene.time), element("h4", "", scene.purpose));
    card.append(top);
    for (const [label, value] of [
      ["Olay", scene.action],
      ["Görsel komutu", scene.visual_prompt],
      ["Animasyon komutu", scene.animation_prompt],
    ]) {
      const line = element("p");
      line.append(element("strong", "", `${label}: `), document.createTextNode(value));
      card.append(line);
    }
    sceneList.append(card);
  }

  const social = document.querySelector("#social");
  social.replaceChildren();
  for (const [platform, content] of Object.entries(data.social)) {
    const card = element("article", "social-card");
    card.append(
      element("h4", "", platform[0].toLocaleUpperCase("tr-TR") + platform.slice(1)),
      element("p", "social-title", content.title),
      element("p", "", content.description),
    );
    social.append(card);
  }
}

document.querySelector("#download-button").addEventListener("click", () => {
  if (!latestPackage) return;
  const data = latestPackage;
  const lines = [
    `# ${data.title}`,
    "",
    data.logline,
    "",
    `> Süreklilik: ${data.continuity_note}`,
    "",
    "## Sahne planı",
    ...data.scenes.flatMap((scene) => [
      `### ${scene.time} — ${scene.purpose}`,
      `- Olay: ${scene.action}`,
      `- Görsel komutu: ${scene.visual_prompt}`,
      `- Animasyon komutu: ${scene.animation_prompt}`,
      `- Seslendirme: ${scene.voiceover}`,
      "",
    ]),
    "## Seslendirme",
    data.voiceover,
    "",
    "## Sosyal medya",
    ...Object.entries(data.social).flatMap(([platform, content]) => [
      `### ${platform}`,
      `**${content.title}**`,
      "",
      content.description,
      "",
    ]),
  ];
  const blob = new Blob([lines.join("\n")], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = element("a");
  link.href = url;
  link.download = "mae-bolum-taslagi.md";
  link.click();
  URL.revokeObjectURL(url);
});
