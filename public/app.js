const FIELD_SPECS = [
  { name: "jam_belajar_per_hari", label: "Jam belajar per hari", min: 0, max: 24, integer: false },
  { name: "kehadiran_persen", label: "Kehadiran", min: 0, max: 100, integer: false },
  { name: "nilai_tugas", label: "Nilai tugas", min: 0, max: 100, integer: false },
  { name: "nilai_kuis", label: "Nilai kuis", min: 0, max: 100, integer: false },
  { name: "nilai_uts", label: "Nilai UTS", min: 0, max: 100, integer: false },
  { name: "nilai_uas", label: "Nilai UAS", min: 0, max: 100, integer: false },
  { name: "aktivitas_organisasi", label: "Aktivitas organisasi", min: 0, max: 5, integer: true },
  { name: "waktu_tidur_jam", label: "Waktu tidur per hari", min: 0, max: 24, integer: false },
];

const SAMPLE_DATA = {
  jam_belajar_per_hari: 3,
  kehadiran_persen: 80,
  nilai_tugas: 70,
  nilai_kuis: 65,
  nilai_uts: 68,
  nilai_uas: 72,
  aktivitas_organisasi: 2,
  waktu_tidur_jam: 6.5,
};

const form = document.getElementById("prediction-form");
const formAlert = document.getElementById("form-alert");
const btnSubmit = document.getElementById("btn-submit");
const btnSample = document.getElementById("btn-sample");
const btnReset = document.getElementById("btn-reset");
const btnRefresh = document.getElementById("btn-refresh");

const resultEmpty = document.getElementById("result-empty");
const resultContent = document.getElementById("result-content");
const statusBanner = document.getElementById("status-banner");
const statusText = document.getElementById("status-text");
const statusProb = document.getElementById("status-prob");
const probLulusText = document.getElementById("prob-lulus-text");
const probFailText = document.getElementById("prob-fail-text");
const probLulusBar = document.getElementById("prob-lulus-bar");
const probFailBar = document.getElementById("prob-fail-bar");
const saveNotice = document.getElementById("save-notice");
const saveSuccess = document.getElementById("save-success");

const historyStatus = document.getElementById("history-status");
const historyBody = document.getElementById("history-body");

function formatPersen(value) {
  const num = Number(value);
  if (!Number.isFinite(num)) return "0,00%";
  return `${num.toFixed(2).replace(".", ",")}%`;
}

function formatAngka(value) {
  const num = Number(value);
  if (!Number.isFinite(num)) return "-";
  return Number.isInteger(num) ? String(num) : String(Number(num.toFixed(2)));
}

function formatWaktu(isoString) {
  if (!isoString) return "-";
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return "-";
  return new Intl.DateTimeFormat("id-ID", {
    dateStyle: "short",
    timeStyle: "short",
  }).format(date);
}

function clearErrors() {
  formAlert.classList.add("hidden");
  formAlert.textContent = "";
  for (const spec of FIELD_SPECS) {
    const input = document.getElementById(spec.name);
    const errEl = document.getElementById(`err-${spec.name}`);
    if (input) input.classList.remove("input-invalid");
    if (errEl) errEl.textContent = "";
  }
}

function showFieldErrors(errors) {
  for (const [field, message] of Object.entries(errors)) {
    const input = document.getElementById(field);
    const errEl = document.getElementById(`err-${field}`);
    if (input) input.classList.add("input-invalid");
    if (errEl) errEl.textContent = message;
  }
}

function collectAndValidate() {
  const payload = {};
  const errors = {};

  for (const spec of FIELD_SPECS) {
    const input = document.getElementById(spec.name);
    const raw = input ? input.value.trim() : "";

    if (raw === "") {
      errors[spec.name] = `${spec.label} wajib diisi.`;
      continue;
    }

    const num = Number(raw);
    if (!Number.isFinite(num)) {
      errors[spec.name] = `${spec.label} harus berupa angka yang valid.`;
      continue;
    }

    if (spec.integer && !Number.isInteger(num)) {
      errors[spec.name] = `${spec.label} harus berupa bilangan bulat antara ${spec.min} sampai ${spec.max}.`;
      continue;
    }

    if (num < spec.min || num > spec.max) {
      errors[spec.name] = spec.integer
        ? `${spec.label} harus berupa bilangan bulat antara ${spec.min} sampai ${spec.max}.`
        : `${spec.label} harus antara ${spec.min} sampai ${spec.max}.`;
      continue;
    }

    payload[spec.name] = spec.integer ? parseInt(raw, 10) : num;
  }

  return { payload, errors };
}

function renderResult(data) {
  const isPass = data.hasil === "Lulus";
  const pLulus = Number(data.peluang_lulus ?? 0);
  const pFail = Number(data.peluang_tidak_lulus ?? 100 - pLulus);

  resultEmpty.classList.add("hidden");
  resultContent.classList.remove("hidden");

  statusBanner.classList.toggle("is-pass", isPass);
  statusBanner.classList.toggle("is-fail", !isPass);
  statusText.textContent = data.hasil;
  statusProb.textContent = isPass
    ? `Perkiraan peluang Lulus: ${formatPersen(pLulus)}`
    : `Perkiraan peluang Tidak Lulus: ${formatPersen(pFail)}`;

  probLulusText.textContent = formatPersen(pLulus);
  probFailText.textContent = formatPersen(pFail);
  probLulusBar.style.width = `${Math.max(0, Math.min(100, pLulus))}%`;
  probFailBar.style.width = `${Math.max(0, Math.min(100, pFail))}%`;

  saveNotice.classList.add("hidden");
  saveSuccess.classList.add("hidden");

  if (data.disimpan) {
    saveSuccess.textContent = "Riwayat prediksi berhasil disimpan ke database.";
    saveSuccess.classList.remove("hidden");
  } else if (data.peringatan) {
    saveNotice.textContent = data.peringatan;
    saveNotice.classList.remove("hidden");
  }
}

function renderHistoryEmpty(message) {
  historyBody.textContent = "";
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 11;
  td.className = "table-empty";
  td.textContent = message;
  tr.appendChild(td);
  historyBody.appendChild(tr);
}

function createTextCell(text) {
  const td = document.createElement("td");
  td.textContent = text;
  return td;
}

function renderHistoryRows(items) {
  historyBody.textContent = "";
  for (const item of items) {
    const tr = document.createElement("tr");

    tr.appendChild(createTextCell(formatWaktu(item.created_at)));
    tr.appendChild(createTextCell(formatAngka(item.jam_belajar_per_hari)));
    tr.appendChild(createTextCell(formatAngka(item.kehadiran_persen)));
    tr.appendChild(createTextCell(formatAngka(item.nilai_tugas)));
    tr.appendChild(createTextCell(formatAngka(item.nilai_kuis)));
    tr.appendChild(createTextCell(formatAngka(item.nilai_uts)));
    tr.appendChild(createTextCell(formatAngka(item.nilai_uas)));
    tr.appendChild(createTextCell(formatAngka(item.aktivitas_organisasi)));
    tr.appendChild(createTextCell(formatAngka(item.waktu_tidur_jam)));

    const tdHasil = document.createElement("td");
    const pill = document.createElement("span");
    const isPass = item.hasil === "Lulus";
    pill.className = `pill ${isPass ? "pill-pass" : "pill-fail"}`;
    pill.textContent = item.hasil || "-";
    tdHasil.appendChild(pill);
    tr.appendChild(tdHasil);

    tr.appendChild(createTextCell(formatPersen(item.peluang_lulus)));
    historyBody.appendChild(tr);
  }
}

async function loadHistory() {
  historyStatus.classList.add("hidden");
  historyStatus.textContent = "";

  try {
    const res = await fetch("/api/history", { cache: "no-store" });
    const data = await res.json();

    if (!data.ok) {
      historyStatus.textContent =
        data.error || "Riwayat prediksi belum dapat dimuat dari server.";
      historyStatus.classList.remove("hidden");
      renderHistoryEmpty("Belum ada data riwayat yang dapat ditampilkan.");
      return;
    }

    if (!Array.isArray(data.items) || data.items.length === 0) {
      renderHistoryEmpty("Belum ada riwayat prediksi tersimpan.");
      return;
    }

    renderHistoryRows(data.items);
  } catch {
    historyStatus.textContent =
      "Gagal terhubung ke server untuk memuat riwayat prediksi.";
    historyStatus.classList.remove("hidden");
    renderHistoryEmpty("Riwayat sementara tidak tersedia.");
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearErrors();

  const { payload, errors } = collectAndValidate();
  if (Object.keys(errors).length > 0) {
    showFieldErrors(errors);
    formAlert.textContent = "Mohon periksa kembali input yang ditandai merah.";
    formAlert.classList.remove("hidden");
    return;
  }

  btnSubmit.disabled = true;
  btnSubmit.textContent = "Memprediksi...";

  try {
    const res = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await res.json();
    if (!res.ok || !data.ok) {
      if (data.errors) showFieldErrors(data.errors);
      formAlert.textContent =
        data.error || "Terjadi kesalahan saat memproses prediksi.";
      formAlert.classList.remove("hidden");
      return;
    }

    renderResult(data);
    loadHistory();
  } catch {
    formAlert.textContent =
      "Tidak dapat terhubung ke server. Pastikan koneksi atau server backend aktif.";
    formAlert.classList.remove("hidden");
  } finally {
    btnSubmit.disabled = false;
    btnSubmit.textContent = "Prediksi";
  }
});

btnSample.addEventListener("click", () => {
  clearErrors();
  for (const [name, value] of Object.entries(SAMPLE_DATA)) {
    const input = document.getElementById(name);
    if (input) input.value = String(value);
  }
});

btnReset.addEventListener("click", () => {
  clearErrors();
});

btnRefresh.addEventListener("click", () => {
  loadHistory();
});

// Muat riwayat saat halaman pertama kali dibuka
loadHistory();
