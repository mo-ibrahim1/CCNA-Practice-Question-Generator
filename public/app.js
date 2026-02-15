const els = {
  lang: document.getElementById("lang"),
  count: document.getElementById("count"),
  seed: document.getElementById("seed"),
  startId: document.getElementById("startId"),
  order: document.getElementById("order"),
  mode: document.getElementById("mode"),
  generate: document.getElementById("generate"),
  status: document.getElementById("status"),
  summary: document.getElementById("summary"),
  download: document.getElementById("download"),
  printQuestions: document.getElementById("printQuestions"),
  preview: document.getElementById("preview"),
  toggleAnswers: document.getElementById("toggleAnswers"),
  domains: document.getElementById("domains"),
  difficulties: document.getElementById("difficulties"),
  previewCount: document.getElementById("previewCount"),
  search: document.getElementById("search"),
  resultDomain: document.getElementById("resultDomain"),
  resultDifficulty: document.getElementById("resultDifficulty"),
  examSize: document.getElementById("examSize"),
  startExam: document.getElementById("startExam"),
  resumeExam: document.getElementById("resumeExam"),
  submitExam: document.getElementById("submitExam"),
  resetExam: document.getElementById("resetExam"),
  retakeIncorrect: document.getElementById("retakeIncorrect"),
  exportExam: document.getElementById("exportExam"),
  exportResults: document.getElementById("exportResults"),
  printExam: document.getElementById("printExam"),
  examInfo: document.getElementById("examInfo"),
  resultsInfo: document.getElementById("resultsInfo"),
  includeAnswers: document.getElementById("includeAnswers"),
  examView: document.getElementById("examView"),
  examJump: document.getElementById("examJump"),
  goJump: document.getElementById("goJump"),
  examProgress: document.getElementById("examProgress"),
  examProgressText: document.getElementById("examProgressText"),
  timerText: document.getElementById("timerText"),
  timerMinutes: document.getElementById("timerMinutes"),
  pauseTimer: document.getElementById("pauseTimer"),
  prevQ: document.getElementById("prevQ"),
  nextQ: document.getElementById("nextQ"),
  previewTitle: document.getElementById("previewTitle")
};

let lastQuestions = null;
let filteredQuestions = null;
let showAnswers = false;

const exam = {
  active: false,
  submitted: false,
  baseQuestions: [],
  view: "all", // all | incorrect | unanswered | flagged
  answers: new Map(), // id -> "A"/"B"/"C"/"D"
  flags: new Set(), // id
  notes: new Map(), // id -> string
  index: 0,
  timer: {
    enabled: false,
    endAtMs: 0,
    paused: false,
    remainingSec: 0
  }
};

let timerIntervalId = null;
const EXAM_STORAGE_KEY = "ccna_exam_state_v1";
const SETTINGS_STORAGE_KEY = "ccna_ui_settings_v1";

let currentLang = "en";
const I18N = {
  en: {
    title: "CCNA Practice Question Generator",
    subtitle: "Generates original, exam-style practice questions aligned to CCNA (200-301) domains.",
    language: "Language",
    lang_en: "English",
    lang_ar: "Arabic",
    mode: "Mode",
    mode_study: "Study",
    mode_exam: "Exam",
    count: "Count",
    seed: "Seed (optional)",
    seed_ph: "e.g. feb15",
    start_id: "Start ID",
    order: "Order",
    order_sorted: "Easy -> Hard",
    order_random: "Random",
    generate: "Generate",
    show_answers: "Show Answers",
    hide_answers: "Hide Answers",
    download_json: "Download JSON",
    print_pdf: "Print/PDF",
    domains: "Domains",
    difficulty: "Difficulty",
    preview: "Preview",
    show: "Show",
    all: "All",
    search_filter: "Search & Filter (Results)",
    search: "Search",
    search_ph: "Search question text, options, CLI...",
    result_domains: "Result Domains",
    result_difficulty: "Result Difficulty",
    exam_size: "Exam size",
    start_exam: "Start Exam",
    resume: "Resume",
    submit: "Submit",
    reset: "Reset",
    retake_incorrect: "Retake Incorrect",
    export_exam: "Export Exam",
    export_results: "Export Results",
    include_answers: "Include answers",
    no: "No",
    yes: "Yes",
    review: "Review",
    incorrect: "Incorrect",
    unanswered: "Unanswered",
    flagged: "Flagged",
    jump_to: "Jump to",
    go: "Go",
    progress: "Progress",
    timer_min: "Timer (min)",
    pause: "Pause",
    resume_timer: "Resume",
    preview_title: "Preview",
    exam_title: "Exam",
    prev: "Prev",
    next: "Next",
    no_questions: "No questions generated yet.",
    tip: "Tip: Use a seed to reproduce the same set for retakes.",
    start_exam_hint: "Start an exam to begin.",
    no_match_filters: "No questions match the current Review filter.",
    no_results_filters: "No results match the filters.",
    popup_blocked: "Popup blocked. Allow popups to use Print/PDF.",
    flag: "Flag",
    unflag: "Unflag",
    notes: "Notes",
    notes_ph: "Optional notes for review..."
  },
  ar: {
    title: "مولد أسئلة CCNA التدريبية",
    subtitle: "ينشئ أسئلة تدريبية أصلية بمحاكاة الامتحان وفق مجالات CCNA (200-301).",
    language: "اللغة",
    lang_en: "English",
    lang_ar: "العربية",
    mode: "الوضع",
    mode_study: "مذاكرة",
    mode_exam: "اختبار",
    count: "العدد",
    seed: "البذرة (اختياري)",
    seed_ph: "مثال: feb15",
    start_id: "بداية الترقيم",
    order: "الترتيب",
    order_sorted: "سهل -> صعب",
    order_random: "عشوائي",
    generate: "توليد",
    show_answers: "إظهار الإجابات",
    hide_answers: "إخفاء الإجابات",
    download_json: "تنزيل JSON",
    print_pdf: "طباعة/PDF",
    domains: "المجالات",
    difficulty: "الصعوبة",
    preview: "المعاينة",
    show: "عرض",
    all: "الكل",
    search_filter: "بحث وفلترة (النتائج)",
    search: "بحث",
    search_ph: "ابحث في نص السؤال، الخيارات، CLI...",
    result_domains: "مجال النتائج",
    result_difficulty: "صعوبة النتائج",
    exam_size: "حجم الاختبار",
    start_exam: "بدء الاختبار",
    resume: "استئناف",
    submit: "تسليم",
    reset: "إعادة ضبط",
    retake_incorrect: "إعادة أسئلة الخطأ",
    export_exam: "تصدير الاختبار",
    export_results: "تصدير النتائج",
    include_answers: "تضمين الإجابات",
    no: "لا",
    yes: "نعم",
    review: "مراجعة",
    incorrect: "خاطئة",
    unanswered: "غير مجابة",
    flagged: "معلّمة",
    jump_to: "اذهب إلى",
    go: "اذهب",
    progress: "التقدم",
    timer_min: "المؤقت (دقيقة)",
    pause: "إيقاف",
    resume_timer: "متابعة",
    preview_title: "المعاينة",
    exam_title: "الاختبار",
    prev: "السابق",
    next: "التالي",
    no_questions: "لم يتم توليد أسئلة بعد.",
    tip: "نصيحة: استخدم Seed لإعادة نفس المجموعة للمراجعة.",
    start_exam_hint: "ابدأ اختباراً للبدء.",
    no_match_filters: "لا توجد أسئلة مطابقة لفلتر المراجعة.",
    no_results_filters: "لا توجد نتائج مطابقة للفلترة.",
    popup_blocked: "تم حظر النافذة المنبثقة. فعّل النوافذ المنبثقة للطباعة/PDF.",
    flag: "تعليم",
    unflag: "إلغاء التعليم",
    notes: "ملاحظات",
    notes_ph: "ملاحظات اختيارية للمراجعة..."
  }
};

function t(key) {
  return (I18N[currentLang] && I18N[currentLang][key]) || (I18N.en && I18N.en[key]) || key;
}

function applyI18n() {
  document.documentElement.lang = currentLang;
  document.documentElement.dir = currentLang === "ar" ? "rtl" : "ltr";

  for (const el of document.querySelectorAll("[data-i18n]")) {
    const key = el.getAttribute("data-i18n");
    if (!key) continue;
    el.textContent = t(key);
  }
  for (const el of document.querySelectorAll("[data-i18n-placeholder]")) {
    const key = el.getAttribute("data-i18n-placeholder");
    if (!key) continue;
    el.setAttribute("placeholder", t(key));
  }

  // Translate domain/difficulty chips and select options without changing their values.
  const domainMapAr = {
    "Network Fundamentals": "أساسيات الشبكات",
    "Network Access": "الوصول للشبكة",
    "IP Connectivity": "اتصال IP",
    "IP Services": "خدمات IP",
    "Security Fundamentals": "أساسيات الأمان",
    "Automation and Programmability": "الأتمتة والبرمجة"
  };
  const diffMapAr = { easy: "سهل", medium: "متوسط", hard: "صعب" };

  if (els.domains) {
    for (const lbl of els.domains.querySelectorAll("label.chip")) {
      const cb = lbl.querySelector("input");
      if (!cb) continue;
      const val = cb.value;
      const txt = currentLang === "ar" ? (domainMapAr[val] || val) : val === "Automation and Programmability" ? "Automation" : val;
      const input = cb;
      lbl.textContent = "";
      lbl.appendChild(input);
      lbl.append(" " + txt);
    }
  }

  if (els.difficulties) {
    for (const lbl of els.difficulties.querySelectorAll("label.chip")) {
      const cb = lbl.querySelector("input");
      if (!cb) continue;
      const val = cb.value;
      const txt = currentLang === "ar" ? (diffMapAr[val] || val) : val;
      const input = cb;
      lbl.textContent = "";
      lbl.appendChild(input);
      lbl.append(" " + txt);
    }
  }

  if (els.resultDomain) {
    for (const opt of els.resultDomain.querySelectorAll("option")) {
      if (opt.value === "all") continue;
      opt.textContent = currentLang === "ar" ? (domainMapAr[opt.value] || opt.value) : opt.value;
    }
  }
  if (els.resultDifficulty) {
    for (const opt of els.resultDifficulty.querySelectorAll("option")) {
      if (opt.value === "all") continue;
      opt.textContent = currentLang === "ar" ? (diffMapAr[opt.value] || opt.value) : opt.value;
    }
  }

  els.toggleAnswers.textContent = showAnswers ? t("hide_answers") : t("show_answers");
  els.pauseTimer.textContent = exam.timer.paused ? t("resume_timer") : t("pause");
  els.previewTitle.textContent = (els.mode.value || "study") === "exam" ? t("exam_title") : t("preview_title");
}

function setLanguage(lang) {
  currentLang = lang === "ar" ? "ar" : "en";
  if (els.lang) els.lang.value = currentLang;
  applyI18n();
}

async function renderAppVersion() {
  const el = document.getElementById("appVersion");
  if (!el) return;
  try {
    const res = await fetch("/healthz", { cache: "no-store" });
    if (!res.ok) return;
    const data = await res.json();
    if (data && data.version) el.textContent = `v${data.version}`;
  } catch (_e) {
    // ignore
  }
}

function escapeHtml(s) {
  return String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll("\"", "&quot;")
    .replaceAll("'", "&#39;");
}

function renderInlineCode(text) {
  const escaped = escapeHtml(text ?? "");
  return escaped.replace(/`([^`]+)`/g, "<code>$1</code>");
}

function setStatus(msg, isError = false) {
  els.status.textContent = msg;
  els.status.classList.toggle("error", isError);
}

function safeJsonParse(s) {
  try {
    return JSON.parse(s);
  } catch (_e) {
    return null;
  }
}

function saveSettings() {
  const domainVals = Array.from(els.domains.querySelectorAll("input[type=checkbox]")).map((x) => ({ v: x.value, c: x.checked }));
  const diffVals = Array.from(els.difficulties.querySelectorAll("input[type=checkbox]")).map((x) => ({ v: x.value, c: x.checked }));

  const payload = {
    lang: els.lang ? els.lang.value : "en",
    mode: els.mode.value,
    count: els.count.value,
    seed: els.seed.value,
    startId: els.startId.value,
    order: els.order.value,
    previewCount: els.previewCount.value,
    resultDomain: els.resultDomain.value,
    resultDifficulty: els.resultDifficulty.value,
    examSize: els.examSize.value,
    timerMinutes: els.timerMinutes.value,
    includeAnswers: els.includeAnswers ? els.includeAnswers.value : "no",
    domainVals,
    diffVals
  };
  try {
    localStorage.setItem(SETTINGS_STORAGE_KEY, JSON.stringify(payload));
  } catch (_e) {
    // ignore
  }
}

function restoreSettings() {
  let raw = null;
  try {
    raw = localStorage.getItem(SETTINGS_STORAGE_KEY);
  } catch (_e) {
    raw = null;
  }
  if (!raw) return;
  const data = safeJsonParse(raw);
  if (!data) return;

  if (els.lang && typeof data.lang === "string") els.lang.value = data.lang;
  if (typeof data.mode === "string") els.mode.value = data.mode;
  if (data.count !== undefined) els.count.value = data.count;
  if (data.seed !== undefined) els.seed.value = data.seed;
  if (data.startId !== undefined) els.startId.value = data.startId;
  if (typeof data.order === "string") els.order.value = data.order;
  if (typeof data.previewCount === "string") els.previewCount.value = data.previewCount;
  if (typeof data.resultDomain === "string") els.resultDomain.value = data.resultDomain;
  if (typeof data.resultDifficulty === "string") els.resultDifficulty.value = data.resultDifficulty;
  if (data.examSize !== undefined) els.examSize.value = data.examSize;
  if (data.timerMinutes !== undefined) els.timerMinutes.value = data.timerMinutes;
  if (els.includeAnswers && typeof data.includeAnswers === "string") els.includeAnswers.value = data.includeAnswers;

  if (Array.isArray(data.domainVals)) {
    const map = new Map(data.domainVals.map((x) => [x.v, !!x.c]));
    for (const cb of els.domains.querySelectorAll("input[type=checkbox]")) {
      if (map.has(cb.value)) cb.checked = map.get(cb.value);
    }
  }
  if (Array.isArray(data.diffVals)) {
    const map = new Map(data.diffVals.map((x) => [x.v, !!x.c]));
    for (const cb of els.difficulties.querySelectorAll("input[type=checkbox]")) {
      if (map.has(cb.value)) cb.checked = map.get(cb.value);
    }
  }
}

function formatMmSs(totalSec) {
  const sec = Math.max(0, Math.floor(totalSec));
  const m = Math.floor(sec / 60);
  const s = sec % 60;
  return `${m}:${String(s).padStart(2, "0")}`;
}

function computeRemainingSec() {
  if (!exam.timer.enabled) return null;
  if (exam.timer.paused) return Math.max(0, exam.timer.remainingSec || 0);
  const msLeft = (exam.timer.endAtMs || 0) - Date.now();
  return Math.max(0, Math.ceil(msLeft / 1000));
}

function stopTimerInterval() {
  if (timerIntervalId) {
    clearInterval(timerIntervalId);
    timerIntervalId = null;
  }
}

function ensureTimerInterval() {
  if (timerIntervalId) return;
  timerIntervalId = setInterval(() => {
    if (!exam.active || !exam.timer.enabled) {
      stopTimerInterval();
      return;
    }
    if (!exam.timer.paused && !exam.submitted) {
      const rem = computeRemainingSec();
      if (rem !== null && rem <= 0) {
        submitExam(true);
      }
    }
    updateExamInfo();
  }, 500);
}

function hasSavedExam() {
  let raw = null;
  try {
    raw = sessionStorage.getItem(EXAM_STORAGE_KEY);
  } catch (_e) {
    raw = null;
  }
  if (!raw) return false;
  const data = safeJsonParse(raw);
  return !!(data && Array.isArray(data.baseQuestions) && data.baseQuestions.length > 0);
}

function saveExamState() {
  if (!exam.active) return;
  const answersObj = Object.fromEntries(exam.answers.entries());
  const flagsArr = Array.from(exam.flags.values());
  const notesObj = Object.fromEntries(exam.notes.entries());
  const payload = {
    v: 2,
    savedAtMs: Date.now(),
    baseQuestions: exam.baseQuestions,
    view: exam.view,
    submitted: exam.submitted,
    index: exam.index,
    answers: answersObj,
    flags: flagsArr,
    notes: notesObj,
    timer: exam.timer
  };
  try {
    sessionStorage.setItem(EXAM_STORAGE_KEY, JSON.stringify(payload));
  } catch (_e) {
    // ignore
  }
}

function clearSavedExam() {
  try {
    sessionStorage.removeItem(EXAM_STORAGE_KEY);
  } catch (_e) {
    // ignore
  }
}

function loadSavedExam() {
  let raw = null;
  try {
    raw = sessionStorage.getItem(EXAM_STORAGE_KEY);
  } catch (_e) {
    raw = null;
  }
  if (!raw) return null;
  const data = safeJsonParse(raw);
  if (!data || !Array.isArray(data.baseQuestions) || data.baseQuestions.length === 0) return null;

  const answers = new Map();
  if (data.answers && typeof data.answers === "object") {
    for (const [k, v] of Object.entries(data.answers)) {
      const id = Number(k);
      if (Number.isFinite(id) && ["A", "B", "C", "D"].includes(v)) answers.set(id, v);
    }
  }

  const flags = new Set();
  if (Array.isArray(data.flags)) {
    for (const x of data.flags) {
      const id = Number(x);
      if (Number.isFinite(id)) flags.add(id);
    }
  }

  const notes = new Map();
  if (data.notes && typeof data.notes === "object") {
    for (const [k, v] of Object.entries(data.notes)) {
      const id = Number(k);
      if (!Number.isFinite(id)) continue;
      if (typeof v === "string" && v.trim().length > 0) notes.set(id, v);
    }
  }

  const timer = data.timer && typeof data.timer === "object" ? data.timer : {};
  return {
    baseQuestions: data.baseQuestions,
    view: ["all", "incorrect", "unanswered", "flagged"].includes(data.view) ? data.view : "all",
    submitted: !!data.submitted,
    index: Number.isFinite(Number(data.index)) ? Math.max(0, Math.trunc(Number(data.index))) : 0,
    answers,
    flags,
    notes,
    timer: {
      enabled: !!timer.enabled,
      endAtMs: Number.isFinite(Number(timer.endAtMs)) ? Number(timer.endAtMs) : 0,
      paused: !!timer.paused,
      remainingSec: Number.isFinite(Number(timer.remainingSec)) ? Number(timer.remainingSec) : 0
    }
  };
}

function setButtonsEnabled(_enabled) {
  updateControls();
}

function questionMatchesSearch(q, needleLower) {
  if (!needleLower) return true;
  const hay = [
    q.question,
    q.options?.A,
    q.options?.B,
    q.options?.C,
    q.options?.D,
    q.category,
    q.difficulty
  ]
    .filter(Boolean)
    .join("\n")
    .toLowerCase();
  return hay.includes(needleLower);
}

function applyResultFilters() {
  if (!lastQuestions) {
    filteredQuestions = null;
    els.resultsInfo.textContent = "";
    return;
  }
  const needle = (els.search.value || "").trim().toLowerCase();
  const domain = els.resultDomain.value || "all";
  const difficulty = els.resultDifficulty.value || "all";

  filteredQuestions = lastQuestions.filter((q) => {
    if (domain !== "all" && q.category !== domain) return false;
    if (difficulty !== "all" && q.difficulty !== difficulty) return false;
    if (!questionMatchesSearch(q, needle)) return false;
    return true;
  });

  els.resultsInfo.textContent = `Results: ${filteredQuestions.length}/${lastQuestions.length}`;
}

function renderStudy(questions) {
  if (!questions || questions.length === 0) {
    els.preview.classList.add("muted");
    els.preview.textContent = lastQuestions ? t("no_results_filters") : t("no_questions");
    return;
  }

  els.preview.classList.remove("muted");
  els.preview.innerHTML = "";

  const previewLimit = els.previewCount.value === "all" ? questions.length : Number(els.previewCount.value || 25);
  const subset = questions.slice(0, Math.max(0, previewLimit));

  for (const q of subset) {
    const wrap = document.createElement("div");
    wrap.className = "q";

    const meta = document.createElement("div");
    meta.className = "meta";
    meta.innerHTML = `
      <span class="badge">ID ${q.id}</span>
      <span class="badge">${escapeHtml(q.category)}</span>
      <span class="badge">${escapeHtml(q.difficulty)}</span>
    `;

    const text = document.createElement("div");
    text.className = "text";
    text.innerHTML = renderInlineCode(q.question);

    const opts = document.createElement("div");
    opts.className = "opts";
    for (const letter of ["A", "B", "C", "D"]) {
      const div = document.createElement("div");
      const isCorrect = showAnswers && q.correct_answer === letter;
      div.className = isCorrect ? "opt correct" : "opt";
      const optText = q.options?.[letter] ?? "";
      div.innerHTML = `<span class="opt-letter">${letter}.</span> <span class="opt-text">${renderInlineCode(optText)}</span>`;
      opts.appendChild(div);
    }

    wrap.appendChild(meta);
    wrap.appendChild(text);
    wrap.appendChild(opts);

    if (showAnswers) {
      const ans = document.createElement("div");
      ans.className = "answer";
      ans.textContent = `Correct answer: ${q.correct_answer}`;
      wrap.appendChild(ans);
    }

    els.preview.appendChild(wrap);
  }

  if (subset.length < questions.length) {
    const more = document.createElement("div");
    more.className = "muted";
    more.style.fontSize = "12px";
    more.textContent = `Preview shows ${subset.length} of ${questions.length}. Change Preview to show more.`;
    els.preview.appendChild(more);
  }
}

function getExamQuestions() {
  const base = exam.baseQuestions || [];
  if (exam.view === "incorrect") {
    if (!exam.submitted) return base;
    return base.filter((q) => {
      const a = exam.answers.get(q.id);
      return a && a !== q.correct_answer;
    });
  }
  if (exam.view === "unanswered") {
    return base.filter((q) => !exam.answers.get(q.id));
  }
  if (exam.view === "flagged") {
    return base.filter((q) => exam.flags.has(q.id));
  }
  return base;
}

function countIncorrect() {
  if (!exam.submitted) return 0;
  let n = 0;
  for (const q of exam.baseQuestions) {
    const a = exam.answers.get(q.id);
    if (a && a !== q.correct_answer) n++;
  }
  return n;
}

function updateControls() {
  const hasQuestions = Array.isArray(lastQuestions) && lastQuestions.length > 0;
  const hasResults = Array.isArray(filteredQuestions) && filteredQuestions.length > 0;

  els.download.disabled = !hasQuestions;
  if (els.printQuestions) els.printQuestions.disabled = !hasQuestions;
  els.toggleAnswers.disabled = !hasQuestions || els.mode.value === "exam";

  els.startExam.disabled = !hasQuestions || !hasResults;
  els.resumeExam.disabled = exam.active || !hasSavedExam();

  const isExamMode = els.mode.value === "exam";
  els.submitExam.disabled = !isExamMode || !exam.active || exam.submitted;
  els.resetExam.disabled = !isExamMode || !exam.active;
  if (els.exportExam) els.exportExam.disabled = !isExamMode || !exam.active;
  els.exportResults.disabled = !isExamMode || !exam.active;
  if (els.printExam) els.printExam.disabled = !isExamMode || !exam.active;

  const incorrect = countIncorrect();
  els.retakeIncorrect.disabled = !isExamMode || !exam.submitted || incorrect === 0;

  els.pauseTimer.disabled = !isExamMode || !exam.active || !exam.timer.enabled || exam.submitted;
  els.pauseTimer.textContent = exam.timer.paused ? t("resume_timer") : t("pause");
  els.timerMinutes.disabled = isExamMode && exam.active;

  const qList = getExamQuestions();
  els.prevQ.disabled = !isExamMode || !exam.active || exam.index <= 0;
  els.nextQ.disabled = !isExamMode || !exam.active || exam.index >= Math.max(0, qList.length - 1);
}

function updateExamInfo() {
  if (!exam.active) {
    els.examInfo.textContent = "";
    els.examView.disabled = true;
    els.examJump.disabled = true;
    els.goJump.disabled = true;
    els.examProgress.value = 0;
    els.examProgressText.textContent = "";
    els.timerText.textContent = "";
    return;
  }
  const total = exam.baseQuestions.length;
  const answered = exam.answers.size;
  const pending = total - answered;

  const progressPct = total > 0 ? Math.round((answered / total) * 100) : 0;
  els.examProgress.value = progressPct;
  els.examProgressText.textContent = `${answered}/${total} answered`;

  els.examView.disabled = false;
  els.examJump.disabled = false;
  els.goJump.disabled = false;
  els.examJump.max = String(Math.max(1, getExamQuestions().length));
  const incorrectOpt = els.examView.querySelector('option[value="incorrect"]');
  if (incorrectOpt) incorrectOpt.disabled = !exam.submitted;
  const flaggedOpt = els.examView.querySelector('option[value="flagged"]');
  if (flaggedOpt) flaggedOpt.disabled = exam.flags.size === 0;

  if (exam.timer.enabled) {
    ensureTimerInterval();
    const rem = computeRemainingSec();
    const label = rem === null ? "" : `Time left: ${formatMmSs(rem)}`;
    els.timerText.textContent = exam.timer.paused ? `${label} (paused)` : label;
  } else {
    stopTimerInterval();
    els.timerText.textContent = "";
  }
  if (!exam.submitted) {
    const flagged = exam.flags.size;
    els.examInfo.textContent = `Exam in progress - answered: ${answered}/${total} (remaining: ${pending})${flagged ? ` | flagged: ${flagged}` : ""}`;
    updateControls();
    return;
  }
  let correct = 0;
  for (const q of exam.baseQuestions) {
    const a = exam.answers.get(q.id);
    if (a && a === q.correct_answer) correct++;
  }
  const pct = Math.round((correct / total) * 100);
  els.examInfo.textContent = `Exam submitted - score: ${correct}/${total} (${pct}%)`;
  updateControls();
}

function renderExam() {
  const questions = getExamQuestions();
  if (!exam.active || !exam.baseQuestions || exam.baseQuestions.length === 0) {
    els.preview.classList.add("muted");
    els.preview.textContent = t("start_exam_hint");
    els.prevQ.disabled = true;
    els.nextQ.disabled = true;
    return;
  }
  if (!questions || questions.length === 0) {
    els.preview.classList.add("muted");
    els.preview.textContent = t("no_match_filters");
    els.prevQ.disabled = true;
    els.nextQ.disabled = true;
    return;
  }

  if (exam.index < 0) exam.index = 0;
  if (exam.index >= questions.length) exam.index = questions.length - 1;

  const q = questions[exam.index];
  els.examJump.value = String(exam.index + 1);
  els.preview.classList.remove("muted");
  els.preview.innerHTML = "";

  const wrap = document.createElement("div");
  wrap.className = "q";

  const meta = document.createElement("div");
  meta.className = "meta";
  const answered = exam.answers.has(q.id);
  const flagged = exam.flags.has(q.id);
  meta.innerHTML = `
      <span class="badge">Q ${exam.index + 1}/${questions.length}</span>
      <span class="badge">of ${exam.baseQuestions.length}</span>
      <span class="badge">view: ${escapeHtml(exam.view)}</span>
      <span class="badge">ID ${q.id}</span>
      <span class="badge">${escapeHtml(q.category)}</span>
      <span class="badge">${escapeHtml(q.difficulty)}</span>
      <span class="badge">${answered ? "answered" : "unanswered"}</span>
      ${flagged ? '<span class="badge warn">flagged</span>' : ""}
    `;

  const text = document.createElement("div");
  text.className = "text";
  text.innerHTML = renderInlineCode(q.question);

  const opts = document.createElement("div");
  opts.className = "opts";
  const groupName = `q_${q.id}`;
  const current = exam.answers.get(q.id);

  for (const letter of ["A", "B", "C", "D"]) {
    const div = document.createElement("div");
    const isCorrect = exam.submitted && q.correct_answer === letter;
    div.className = isCorrect ? "opt correct" : "opt";
    const optText = q.options?.[letter] ?? "";
    const id = `${groupName}_${letter}`;
    const disabled = exam.submitted ? "disabled" : "";
    const checked = current === letter ? "checked" : "";
    div.innerHTML = `
      <input type="radio" name="${groupName}" id="${id}" value="${letter}" ${checked} ${disabled} />
      <label for="${id}"><span class="opt-letter">${letter}.</span> <span class="opt-text">${renderInlineCode(optText)}</span></label>
    `;
    const input = div.querySelector("input");
    input.addEventListener("change", () => {
      exam.answers.set(q.id, letter);
      updateExamInfo();
      saveExamState();
      renderExam();
    });
    opts.appendChild(div);
  }

  wrap.appendChild(meta);
  wrap.appendChild(text);
  wrap.appendChild(opts);

  const tools = document.createElement("div");
  tools.className = "q-tools";

  const flagBtn = document.createElement("button");
  flagBtn.className = flagged ? "secondary flagged" : "secondary";
  flagBtn.type = "button";
  flagBtn.textContent = flagged ? t("unflag") : t("flag");
  flagBtn.addEventListener("click", () => {
    if (exam.flags.has(q.id)) exam.flags.delete(q.id);
    else exam.flags.add(q.id);
    updateExamInfo();
    saveExamState();
    renderExam();
  });

  const notesWrap = document.createElement("div");
  notesWrap.className = "notes";
  const notesLabel = document.createElement("div");
  notesLabel.className = "muted";
  notesLabel.textContent = t("notes");
  const notes = document.createElement("textarea");
  notes.rows = 3;
  notes.placeholder = t("notes_ph");
  notes.value = exam.notes.get(q.id) || "";
  notes.addEventListener("input", () => {
    const v = (notes.value || "").trimEnd();
    if (v.trim().length === 0) exam.notes.delete(q.id);
    else exam.notes.set(q.id, v);
    saveExamState();
  });
  notesWrap.appendChild(notesLabel);
  notesWrap.appendChild(notes);

  tools.appendChild(flagBtn);
  tools.appendChild(notesWrap);
  wrap.appendChild(tools);

  if (exam.submitted) {
    const selected = exam.answers.get(q.id) || "-";
    const correct = q.correct_answer;
    const ok = selected === correct;
    const ans = document.createElement("div");
    ans.className = "answer";
    ans.textContent = ok ? `Correct (${correct})` : `Your answer: ${selected} | Correct: ${correct}`;
    wrap.appendChild(ans);
  }

  els.preview.appendChild(wrap);

  els.prevQ.disabled = exam.index <= 0;
  els.nextQ.disabled = exam.index >= questions.length - 1;
}

function setMode(mode) {
  const isExam = mode === "exam";
  els.previewTitle.textContent = isExam ? t("exam_title") : t("preview_title");
  els.toggleAnswers.disabled = isExam || !lastQuestions;
  els.previewCount.disabled = isExam;

  els.submitExam.disabled = !isExam || !exam.active || exam.submitted;
  els.resetExam.disabled = !isExam || !exam.active;
  if (!isExam) {
    els.prevQ.disabled = true;
    els.nextQ.disabled = true;
  }

  if (!isExam) {
    if (exam.active) saveExamState();
    stopTimerInterval();
    exam.active = false;
    exam.submitted = false;
    exam.baseQuestions = [];
    exam.view = "all";
    els.examView.value = "all";
    exam.answers = new Map();
    exam.flags = new Set();
    exam.notes = new Map();
    exam.index = 0;
    exam.timer.enabled = false;
    exam.timer.paused = false;
    exam.timer.remainingSec = 0;
    exam.timer.endAtMs = 0;
    updateExamInfo();
    renderStudy(filteredQuestions || lastQuestions);
  } else {
    showAnswers = false;
    els.toggleAnswers.textContent = t("show_answers");
    renderExam();
  }
  updateControls();
}

function setExamView(view) {
  const allowed = new Set(["all", "incorrect", "unanswered", "flagged"]);
  let nextView = allowed.has(view) ? view : "all";
  if (nextView === "incorrect" && !exam.submitted) nextView = "all";
  if (nextView === "flagged" && exam.flags.size === 0) nextView = "all";

  const currentList = getExamQuestions();
  const currentId = currentList[exam.index]?.id;

  exam.view = nextView;
  els.examView.value = nextView;

  const nextList = getExamQuestions();
  const nextIndex = currentId ? nextList.findIndex((q) => q.id === currentId) : -1;
  exam.index = nextIndex >= 0 ? nextIndex : 0;

  updateExamInfo();
  saveExamState();
  renderExam();
}

function jumpTo(n) {
  const list = getExamQuestions();
  if (!exam.active || list.length === 0) return;

  const idx = Math.max(0, Math.min(list.length - 1, (Number(n) || 1) - 1));
  exam.index = idx;
  renderExam();
  updateExamInfo();
  saveExamState();
}

async function generate() {
  setStatus("Generating...");
  setButtonsEnabled(false);
  els.preview.classList.add("muted");
  els.examInfo.textContent = "";

  const selectedDomains = Array.from(els.domains.querySelectorAll("input[type=checkbox]:checked")).map((x) => x.value);
  const selectedDiffs = Array.from(els.difficulties.querySelectorAll("input[type=checkbox]:checked")).map((x) => x.value);

  const payload = {
    count: Number(els.count.value || 50),
    seed: els.seed.value || undefined,
    startId: Number(els.startId.value || 1),
    order: els.order.value || "sorted",
    domains: selectedDomains.length ? selectedDomains : undefined,
    difficulties: selectedDiffs.length ? selectedDiffs : undefined
  };

  saveSettings();

  try {
    const res = await fetch("/api/questions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    if (!res.ok) {
      const data = await res.json().catch(() => null);
      throw new Error(data?.error || `HTTP ${res.status}`);
    }
    const questions = await res.json();
    lastQuestions = questions;
    showAnswers = false;
  els.toggleAnswers.textContent = t("show_answers");

    applyResultFilters();
    els.startExam.disabled = !filteredQuestions || filteredQuestions.length === 0;

    setButtonsEnabled(true);
    setMode(els.mode.value || "study");
    setStatus(`Generated ${questions.length} questions.`);

    const domainCounts = {};
    const diffCounts = {};
    for (const q of questions) {
      domainCounts[q.category] = (domainCounts[q.category] || 0) + 1;
      diffCounts[q.difficulty] = (diffCounts[q.difficulty] || 0) + 1;
    }
    const domainLine = Object.entries(domainCounts)
      .sort((a, b) => a[0].localeCompare(b[0]))
      .map(([k, v]) => `${k}: ${v}`)
      .join(" | ");
    const diffLine = ["easy", "medium", "hard"].filter((k) => diffCounts[k]).map((k) => `${k}: ${diffCounts[k]}`).join(" | ");
    els.summary.textContent = `${diffLine}${domainLine ? " - " + domainLine : ""}`;
  } catch (err) {
    setStatus(`Error: ${err.message}`, true);
    els.preview.textContent = "Generation failed.";
    els.summary.textContent = "";
    els.examInfo.textContent = "";
  }
}

function includeAnswersEnabled() {
  return (els.includeAnswers?.value || "no") === "yes";
}

function withoutAnswers(list) {
  return (list || []).map((q) => {
    const out = { ...q };
    delete out.correct_answer;
    return out;
  });
}

function downloadBlob(text, filename, mime = "application/json") {
  const blob = new Blob([text], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

function renderForPrint(text) {
  return renderInlineCode(text).replaceAll("\n", "<br>");
}

function openPrintWindow(title, questions, includeAnswers) {
  const safeTitle = escapeHtml(title);
  const items = (questions || []).map((q, idx) => {
    const meta = `${idx + 1}. ID ${q.id} | ${escapeHtml(q.category)} | ${escapeHtml(q.difficulty)}`;
    const qText = renderForPrint(q.question || "");
    const opts = ["A", "B", "C", "D"]
      .map((k) => `<li><strong>${k}.</strong> ${renderForPrint(q.options?.[k] ?? "")}</li>`)
      .join("");
    const ans = includeAnswers && q.correct_answer ? `<div class="ans">Answer: ${escapeHtml(q.correct_answer)}</div>` : "";
    return `<div class="item"><div class="meta">${meta}</div><div class="qtext">${qText}</div><ol class="opts">${opts}</ol>${ans}</div>`;
  });

  const html = `<!doctype html>
  <html><head><meta charset="utf-8"><title>${safeTitle}</title>
  <style>
  body{font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;margin:24px;color:#111}
  h1{font-size:18px;margin:0 0 16px}
  .item{page-break-inside:avoid;border:1px solid #ddd;border-radius:10px;padding:14px;margin:0 0 12px}
  .meta{font-size:12px;color:#555;margin:0 0 8px}
  .qtext{font-size:14px;line-height:1.35;margin:0 0 10px;white-space:normal}
  code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:#f3f3f3;padding:1px 4px;border-radius:6px}
  .opts{margin:0 0 0 18px;padding:0}
  .opts li{margin:4px 0}
  .ans{margin-top:8px;font-size:13px}
  @media print{body{margin:12px} .item{border-color:#bbb}}
  </style></head><body>
  <h1>${safeTitle}</h1>
  ${items.join("\n")}
  </body></html>`;

  function printViaHiddenFrame() {
    const iframe = document.createElement("iframe");
    iframe.setAttribute("aria-hidden", "true");
    iframe.tabIndex = -1;
    iframe.style.position = "fixed";
    iframe.style.right = "0";
    iframe.style.bottom = "0";
    iframe.style.width = "0";
    iframe.style.height = "0";
    iframe.style.border = "0";
    document.body.appendChild(iframe);

    const w = iframe.contentWindow;
    if (!w) {
      iframe.remove();
      return false;
    }

    const cleanup = () => {
      if (iframe.isConnected) iframe.remove();
    };

    try {
      w.document.open();
      w.document.write(html);
      w.document.close();
      w.focus();
      w.print();
      w.addEventListener("afterprint", cleanup, { once: true });
      window.setTimeout(cleanup, 5000);
      return true;
    } catch (_err) {
      cleanup();
      return false;
    }
  }

  const w = window.open("", "_blank", "noopener,noreferrer");
  if (!w) {
    // Fallback for browsers/settings that block popups: print from a hidden iframe.
    if (!printViaHiddenFrame()) setStatus(t("popup_blocked"), true);
    return;
  }
  w.document.open();
  w.document.write(html);
  w.document.close();
  w.focus();
  w.print();
}

function downloadJson() {
  if (!lastQuestions) return;
  const list = (filteredQuestions && filteredQuestions.length ? filteredQuestions : lastQuestions) || [];
  const inc = includeAnswersEnabled();
  const out = inc ? list : withoutAnswers(list);
  const jsonText = JSON.stringify(out, null, 2);
  const name = filteredQuestions && filteredQuestions.length ? "ccna-questions-filtered.json" : "ccna-questions.json";
  downloadBlob(jsonText, name);
  setStatus(`Downloaded ${name}`);
}

function printQuestions() {
  if (!lastQuestions) return;
  const list = (filteredQuestions && filteredQuestions.length ? filteredQuestions : lastQuestions) || [];
  openPrintWindow("CCNA Questions", list, includeAnswersEnabled());
}

function toggleAnswers() {
  if (!lastQuestions) return;
  showAnswers = !showAnswers;
  els.toggleAnswers.textContent = showAnswers ? t("hide_answers") : t("show_answers");
  renderStudy(filteredQuestions || lastQuestions);
}

function startExam() {
  if (!lastQuestions) return;
  applyResultFilters();
  const pool = filteredQuestions || lastQuestions;
  const size = Math.max(1, Math.min(2000, Number(els.examSize.value || 50)));
  if (pool.length === 0) {
    setStatus("No results match the filters to start an exam.", true);
    return;
  }

  let list = pool.slice();
  if ((els.order.value || "sorted") === "random") {
    for (let i = list.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [list[i], list[j]] = [list[j], list[i]];
    }
  }
  list = list.slice(0, Math.min(size, list.length));

  exam.active = true;
  exam.submitted = false;
  exam.baseQuestions = list;
  exam.view = "all";
  els.examView.value = "all";
  exam.answers = new Map();
  exam.flags = new Set();
  exam.notes = new Map();
  exam.index = 0;

  const mins = Number(els.timerMinutes.value || 0);
  if (Number.isFinite(mins) && mins > 0) {
    exam.timer.enabled = true;
    exam.timer.paused = false;
    exam.timer.remainingSec = 0;
    exam.timer.endAtMs = Date.now() + Math.trunc(mins * 60) * 1000;
    ensureTimerInterval();
  } else {
    exam.timer.enabled = false;
    exam.timer.paused = false;
    exam.timer.remainingSec = 0;
    exam.timer.endAtMs = 0;
    stopTimerInterval();
  }

  els.submitExam.disabled = false;
  els.resetExam.disabled = false;

  updateExamInfo();
  saveExamState();
  setStatus(`Exam started (${exam.baseQuestions.length} questions).`);
  renderExam();
}

function resumeExam() {
  const data = loadSavedExam();
  if (!data) {
    setStatus("No saved exam found.", true);
    clearSavedExam();
    updateControls();
    return;
  }

  exam.active = true;
  exam.submitted = data.submitted;
  exam.baseQuestions = data.baseQuestions;
  exam.view = data.view;
  els.examView.value = data.view;
  exam.answers = data.answers;
  exam.flags = data.flags || new Set();
  exam.notes = data.notes || new Map();
  exam.index = data.index;
  exam.timer = data.timer;

  els.mode.value = "exam";
  setMode("exam");

  updateExamInfo();
  saveExamState();
  setStatus("Resumed exam.");
  renderExam();
}

function retakeIncorrect() {
  if (!exam.active || !exam.submitted) return;
  const incorrect = exam.baseQuestions.filter((q) => {
    const a = exam.answers.get(q.id);
    return a && a !== q.correct_answer;
  });
  if (incorrect.length === 0) {
    setStatus("No incorrect questions to retake.", true);
    return;
  }

  exam.submitted = false;
  exam.baseQuestions = incorrect;
  exam.view = "all";
  els.examView.value = "all";
  exam.answers = new Map();
  exam.flags = new Set();
  exam.notes = new Map();
  exam.index = 0;

  const mins = Number(els.timerMinutes.value || 0);
  if (Number.isFinite(mins) && mins > 0) {
    exam.timer.enabled = true;
    exam.timer.paused = false;
    exam.timer.remainingSec = 0;
    exam.timer.endAtMs = Date.now() + Math.trunc(mins * 60) * 1000;
    ensureTimerInterval();
  } else {
    exam.timer.enabled = false;
    exam.timer.paused = false;
    exam.timer.remainingSec = 0;
    exam.timer.endAtMs = 0;
    stopTimerInterval();
  }

  updateExamInfo();
  saveExamState();
  updateControls();
  setStatus(`Retake started (${exam.baseQuestions.length} questions).`);
  renderExam();
}

function exportResults() {
  if (!exam.active || !exam.baseQuestions || exam.baseQuestions.length === 0) return;

  const total = exam.baseQuestions.length;
  let correct = 0;
  for (const q of exam.baseQuestions) {
    const a = exam.answers.get(q.id);
    if (a && a === q.correct_answer) correct++;
  }
  const pct = total > 0 ? Math.round((correct / total) * 100) : 0;

  const payload = {
    exportedAt: new Date().toISOString(),
    submitted: exam.submitted,
    score: { correct, total, pct },
    view: exam.view,
    answers: Object.fromEntries(exam.answers.entries()),
    flags: Array.from(exam.flags.values()),
    notes: Object.fromEntries(exam.notes.entries()),
    questions: exam.baseQuestions
  };

  const text = JSON.stringify(payload, null, 2);
  const blob = new Blob([text], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "exam-results.json";
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
  setStatus("Downloaded exam-results.json");
}

function exportExam() {
  if (!exam.active || !exam.baseQuestions || exam.baseQuestions.length === 0) return;
  const inc = includeAnswersEnabled() && exam.submitted;
  const out = inc ? exam.baseQuestions : withoutAnswers(exam.baseQuestions);
  const name = inc ? "exam-questions.json" : "exam-questions-no-answers.json";
  downloadBlob(JSON.stringify(out, null, 2), name);
  setStatus(`Downloaded ${name}`);
}

function printExam() {
  if (!exam.active || !exam.baseQuestions || exam.baseQuestions.length === 0) return;
  const inc = includeAnswersEnabled() && exam.submitted;
  const list = getExamQuestions();
  openPrintWindow("CCNA Exam", list, inc);
}

function submitExam(auto = false) {
  if (!exam.active) return;
  exam.submitted = true;
  if (exam.timer.enabled && !exam.timer.paused) {
    exam.timer.remainingSec = computeRemainingSec();
    exam.timer.paused = true;
    exam.timer.endAtMs = 0;
    stopTimerInterval();
  }
  updateExamInfo();
  setStatus(auto ? "Time is up. Exam submitted." : "Exam submitted.");
  saveExamState();
  renderExam();
}

function togglePauseTimer() {
  if (!exam.active || !exam.timer.enabled || exam.submitted) return;

  if (exam.timer.paused) {
    const rem = Math.max(0, Math.trunc(exam.timer.remainingSec || 0));
    exam.timer.paused = false;
    exam.timer.remainingSec = 0;
    exam.timer.endAtMs = Date.now() + rem * 1000;
    ensureTimerInterval();
    setStatus("Timer resumed.");
  } else {
    const rem = computeRemainingSec();
    exam.timer.paused = true;
    exam.timer.remainingSec = rem === null ? 0 : rem;
    exam.timer.endAtMs = 0;
    setStatus("Timer paused.");
  }

  updateExamInfo();
  saveExamState();
  updateControls();
}

function resetExam() {
  exam.active = false;
  exam.submitted = false;
  exam.baseQuestions = [];
  exam.view = "all";
  els.examView.value = "all";
  exam.answers = new Map();
  exam.flags = new Set();
  exam.notes = new Map();
  exam.index = 0;
  exam.timer.enabled = false;
  exam.timer.paused = false;
  exam.timer.remainingSec = 0;
  exam.timer.endAtMs = 0;
  stopTimerInterval();
  clearSavedExam();
  updateExamInfo();
  els.submitExam.disabled = true;
  els.resetExam.disabled = true;
  setStatus("Exam reset.");
  if ((els.mode.value || "study") === "exam") {
    renderExam();
  } else {
    renderStudy(filteredQuestions || lastQuestions);
  }
}

function goto(delta) {
  if (!exam.active) return;
  const questions = getExamQuestions();
  const next = exam.index + delta;
  if (next < 0 || next >= questions.length) return;
  exam.index = next;
  renderExam();
  updateExamInfo();
  saveExamState();
}

function onFilterChange() {
  if (!lastQuestions) return;
  applyResultFilters();
  if (els.mode.value === "exam") {
    if (!exam.active) renderExam();
  } else {
    renderStudy(filteredQuestions || lastQuestions);
  }
  els.startExam.disabled = !lastQuestions || !filteredQuestions || filteredQuestions.length === 0;
  saveSettings();
}

els.generate.addEventListener("click", generate);
els.download.addEventListener("click", downloadJson);
if (els.printQuestions) els.printQuestions.addEventListener("click", printQuestions);
els.toggleAnswers.addEventListener("click", toggleAnswers);

els.previewCount.addEventListener("change", () => {
  if (!lastQuestions) return;
  renderStudy(filteredQuestions || lastQuestions);
});

els.mode.addEventListener("change", () => {
  setMode(els.mode.value || "study");
});

if (els.lang) {
  els.lang.addEventListener("change", () => {
    setLanguage(els.lang.value);
    saveSettings();
  });
}

els.startExam.addEventListener("click", () => {
  els.mode.value = "exam";
  setMode("exam");
  startExam();
});
els.resumeExam.addEventListener("click", () => {
  els.mode.value = "exam";
  setMode("exam");
  resumeExam();
});
els.submitExam.addEventListener("click", submitExam);
els.resetExam.addEventListener("click", resetExam);
els.retakeIncorrect.addEventListener("click", retakeIncorrect);
if (els.exportExam) els.exportExam.addEventListener("click", exportExam);
els.exportResults.addEventListener("click", exportResults);
if (els.printExam) els.printExam.addEventListener("click", printExam);
els.pauseTimer.addEventListener("click", togglePauseTimer);
els.prevQ.addEventListener("click", () => goto(-1));
els.nextQ.addEventListener("click", () => goto(1));

els.search.addEventListener("input", () => {
  window.clearTimeout(els.search._t);
  els.search._t = window.setTimeout(onFilterChange, 150);
});
els.resultDomain.addEventListener("change", onFilterChange);
els.resultDifficulty.addEventListener("change", onFilterChange);

els.examView.addEventListener("change", () => {
  if (!exam.active) return;
  setExamView(els.examView.value);
});

els.goJump.addEventListener("click", () => {
  jumpTo(els.examJump.value);
});
els.examJump.addEventListener("keydown", (e) => {
  if (e.key === "Enter") jumpTo(els.examJump.value);
});

els.count.addEventListener("change", saveSettings);
els.seed.addEventListener("input", saveSettings);
els.startId.addEventListener("change", saveSettings);
els.order.addEventListener("change", saveSettings);
els.mode.addEventListener("change", saveSettings);
els.previewCount.addEventListener("change", saveSettings);
els.examSize.addEventListener("change", saveSettings);
els.timerMinutes.addEventListener("change", saveSettings);
if (els.includeAnswers) els.includeAnswers.addEventListener("change", saveSettings);
els.domains.addEventListener("change", saveSettings);
els.difficulties.addEventListener("change", saveSettings);
els.resultDomain.addEventListener("change", saveSettings);
els.resultDifficulty.addEventListener("change", saveSettings);

document.addEventListener("keydown", (e) => {
  if ((els.mode.value || "study") !== "exam") return;
  if (!exam.active) return;
  if (e.target && ["INPUT", "TEXTAREA", "SELECT"].includes(e.target.tagName)) return;

  const key = (e.key || "").toLowerCase();
  if (key === "arrowleft" || key === "p") {
    e.preventDefault();
    goto(-1);
    return;
  }
  if (key === "arrowright" || key === "n") {
    e.preventDefault();
    goto(1);
    return;
  }
  if (["a", "b", "c", "d"].includes(key) && !exam.submitted) {
    const list = getExamQuestions();
    const q = list[exam.index];
    if (!q) return;
    const id = `q_${q.id}_${key.toUpperCase()}`;
    const input = document.getElementById(id);
    if (input && !input.disabled) {
      input.checked = true;
      input.dispatchEvent(new Event("change", { bubbles: true }));
    }
  }
});

restoreSettings();
setLanguage(els.lang?.value || "en");
setMode(els.mode.value || "study");
updateControls();
renderAppVersion();
