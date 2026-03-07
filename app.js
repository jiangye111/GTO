const POSITIONS = ["UTG", "HJ", "CO", "BTN", "SB", "BB"];
const ACTIONS = ["fold", "call", "raise"];

const DEFAULT_RANGES = {
  UTG: "AA,KK,QQ,JJ,TT,AKs,AQs,AKo",
  HJ: "AA,KK,QQ,JJ,TT,99,AKs,AQs,AJs,KQs,AKo,AQo",
  CO: "AA,KK,QQ,JJ,TT,99,88,AKs,AQs,AJs,ATs,KQs,KJs,QJs,AKo,AQo,AJo,KQo",
  BTN: "AA,KK,QQ,JJ,TT,99,88,77,66,AKs,AQs,AJs,ATs,A9s,KQs,KJs,QJs,JTs,T9s,98s,AKo,AQo,AJo,ATo,KQo",
  SB: "AA,KK,QQ,JJ,TT,99,88,77,AKs,AQs,AJs,ATs,KQs,KJs,QJs,JTs,T9s,AKo,AQo,AJo,KQo",
  BB: "AA,KK,QQ,JJ,TT,99,88,77,66,55,AKs,AQs,AJs,ATs,A9s,KQs,KJs,QJs,JTs,T9s,98s,87s,AKo,AQo,AJo,ATo,KQo,QJo"
};

const state = {
  handsPlayed: 0,
  score: 0,
  currentSpot: null
};

const el = {
  playerCount: document.getElementById("playerCount"),
  heroPosition: document.getElementById("heroPosition"),
  villainLeak: document.getElementById("villainLeak"),
  exploitFactor: document.getElementById("exploitFactor"),
  exploitLabel: document.getElementById("exploitLabel"),
  rangeEditor: document.getElementById("rangeEditor"),
  loadDefaultRanges: document.getElementById("loadDefaultRanges"),
  startSession: document.getElementById("startSession"),
  spotSummary: document.getElementById("spotSummary"),
  feedback: document.getElementById("feedback"),
  gtoMix: document.getElementById("gtoMix"),
  exploitMix: document.getElementById("exploitMix"),
  sessionStats: document.getElementById("sessionStats")
};

function init() {
  for (let i = 2; i <= 6; i++) {
    const opt = document.createElement("option");
    opt.value = String(i);
    opt.textContent = `${i} 人桌`;
    el.playerCount.appendChild(opt);
  }
  el.playerCount.value = "6";

  POSITIONS.forEach((pos) => {
    const opt = document.createElement("option");
    opt.value = pos;
    opt.textContent = pos;
    el.heroPosition.appendChild(opt);
  });
  el.heroPosition.value = "CO";

  renderRangeEditor();
  wireEvents();
  updateStats();
}

function renderRangeEditor() {
  el.rangeEditor.innerHTML = "";
  POSITIONS.forEach((pos) => {
    const row = document.createElement("div");
    row.className = "range-row";

    const label = document.createElement("strong");
    label.textContent = pos;

    const input = document.createElement("textarea");
    input.rows = 2;
    input.dataset.position = pos;
    input.value = DEFAULT_RANGES[pos] ?? "";

    row.appendChild(label);
    row.appendChild(input);
    el.rangeEditor.appendChild(row);
  });
}

function wireEvents() {
  el.exploitFactor.addEventListener("input", () => {
    el.exploitLabel.textContent = `${el.exploitFactor.value}%`;
    if (state.currentSpot) {
      refreshMixDisplays(state.currentSpot);
    }
  });

  el.loadDefaultRanges.addEventListener("click", renderRangeEditor);
  el.startSession.addEventListener("click", generateSpot);

  document.querySelectorAll(".action-buttons button").forEach((btn) => {
    btn.addEventListener("click", () => handleAction(btn.dataset.action));
  });
}

function generateSpot() {
  const heroPosition = el.heroPosition.value;
  const heroRange = getRangeFor(heroPosition);

  if (!heroRange.length) {
    setFeedback("该位置范围为空，请先填写范围。", "bad");
    return;
  }

  const hand = sample(heroRange);
  const stackBb = randomInt(20, 120);
  const openSize = (Math.random() * 2 + 2).toFixed(1);
  const leakType = el.villainLeak.value;

  const gtoMix = buildGtoMix(hand, stackBb);
  const exploitMix = applyExploitAdjustment(gtoMix, leakType, Number(el.exploitFactor.value) / 100);
  const evMap = computeEv(exploitMix, leakType, stackBb);

  state.currentSpot = { hand, heroPosition, stackBb, openSize, leakType, gtoMix, exploitMix, evMap };

  el.spotSummary.innerHTML = `
    <strong>场景</strong><br />
    ${heroPosition} 持有 <strong>${hand}</strong>，有效记分牌 <strong>${stackBb}bb</strong>，
    面对 <strong>${openSize}bb</strong> 进攻机会。<br />
    对手模型：<strong>${leakName(leakType)}</strong>
  `;

  refreshMixDisplays(state.currentSpot);
  setFeedback("请点击 Fold / Call / Raise 作答。", "muted");
}

function refreshMixDisplays(spot) {
  const gtoText = ACTIONS.map((a) => `${capitalize(a)} ${(spot.gtoMix[a] * 100).toFixed(0)}%`).join(" · ");
  const exploitMix = applyExploitAdjustment(
    spot.gtoMix,
    spot.leakType,
    Number(el.exploitFactor.value) / 100
  );
  spot.exploitMix = exploitMix;
  spot.evMap = computeEv(exploitMix, spot.leakType, spot.stackBb);

  const exploitText = ACTIONS.map((a) => `${capitalize(a)} ${(exploitMix[a] * 100).toFixed(0)}%`).join(" · ");

  el.gtoMix.innerHTML = `<strong>GTO 建议频率</strong><br />${gtoText}`;
  el.exploitMix.innerHTML = `<strong>剥削后频率</strong><br />${exploitText}`;
}

function handleAction(action) {
  if (!state.currentSpot) {
    setFeedback("请先生成题目。", "bad");
    return;
  }

  const { evMap } = state.currentSpot;
  const bestAction = Object.entries(evMap).sort((a, b) => b[1] - a[1])[0][0];
  const pickedEv = evMap[action];
  const bestEv = evMap[bestAction];
  const loss = bestEv - pickedEv;

  state.handsPlayed += 1;
  if (action === bestAction || loss < 0.06) {
    state.score += 1;
  }

  const message = `
    你选择了 <strong>${capitalize(action)}</strong>。<br />
    最优动作：<strong>${capitalize(bestAction)}</strong><br />
    你的 EV: <strong>${pickedEv.toFixed(2)}</strong>，最优 EV: <strong>${bestEv.toFixed(2)}</strong>，
    EV 损失：<strong>${loss.toFixed(2)}</strong>
  `;

  setFeedback(message, action === bestAction || loss < 0.06 ? "good" : "bad");
  updateStats();
}

function updateStats() {
  const acc = state.handsPlayed ? ((state.score / state.handsPlayed) * 100).toFixed(1) : "0.0";
  el.sessionStats.innerHTML = `
    <strong>本局统计</strong><br />
    已作答：${state.handsPlayed} 手<br />
    得分：${state.score}<br />
    近似正确率：${acc}%
  `;
}

function setFeedback(text, cls) {
  el.feedback.className = `feedback ${cls}`;
  el.feedback.innerHTML = text;
}

function getRangeFor(position) {
  const input = [...el.rangeEditor.querySelectorAll("textarea")].find((item) => item.dataset.position === position);
  if (!input) return [];
  return input.value
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

function buildGtoMix(hand, stackBb) {
  const premium = ["AA", "KK", "QQ", "AKs", "AKo", "JJ"];
  const playable = ["TT", "99", "AQs", "AQo", "AJs", "KQs", "AJo", "KQo"];
  const suitedConnector = /[2-9TJQKA]{2}s/.test(hand) && !premium.includes(hand);

  let raise = 0.45;
  let call = 0.35;

  if (premium.includes(hand)) {
    raise = 0.78;
    call = 0.18;
  } else if (playable.includes(hand)) {
    raise = 0.56;
    call = 0.31;
  } else if (suitedConnector) {
    raise = 0.4;
    call = 0.42;
  }

  if (stackBb < 35) {
    raise += 0.08;
    call -= 0.05;
  }

  const fold = clamp01(1 - raise - call);
  return normalize({ fold, call: clamp01(call), raise: clamp01(raise) });
}

function applyExploitAdjustment(baseMix, leakType, factor) {
  const mix = { ...baseMix };

  if (leakType === "foldTooMuch") {
    mix.raise += 0.2 * factor;
    mix.call -= 0.12 * factor;
    mix.fold -= 0.08 * factor;
  } else if (leakType === "callTooMuch") {
    mix.raise -= 0.15 * factor;
    mix.call += 0.12 * factor;
    mix.fold += 0.03 * factor;
  } else if (leakType === "overBluff") {
    mix.call += 0.18 * factor;
    mix.raise -= 0.06 * factor;
    mix.fold -= 0.12 * factor;
  }

  return normalize({
    fold: clamp01(mix.fold),
    call: clamp01(mix.call),
    raise: clamp01(mix.raise)
  });
}

function computeEv(mix, leakType, stackBb) {
  const baseline = {
    fold: -0.1,
    call: 0.22,
    raise: 0.3
  };

  const depthScale = stackBb < 40 ? 0.9 : stackBb > 90 ? 1.1 : 1;

  if (leakType === "foldTooMuch") baseline.raise += 0.2;
  if (leakType === "callTooMuch") baseline.call += 0.16;
  if (leakType === "overBluff") baseline.call += 0.12;

  return {
    fold: baseline.fold * depthScale + mix.fold * 0.04,
    call: baseline.call * depthScale + mix.call * 0.12,
    raise: baseline.raise * depthScale + mix.raise * 0.15
  };
}

function normalize(freq) {
  const sum = ACTIONS.reduce((acc, a) => acc + freq[a], 0) || 1;
  const out = {};
  ACTIONS.forEach((a) => {
    out[a] = Math.max(0, freq[a] / sum);
  });
  return out;
}

function leakName(type) {
  return {
    balanced: "平衡型",
    foldTooMuch: "过度弃牌",
    callTooMuch: "过度跟注",
    overBluff: "过度诈唬"
  }[type];
}

function sample(arr) {
  return arr[Math.floor(Math.random() * arr.length)];
}

function randomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

function clamp01(n) {
  return Math.min(1, Math.max(0, n));
}

function capitalize(s) {
  return s.charAt(0).toUpperCase() + s.slice(1);
}

init();
