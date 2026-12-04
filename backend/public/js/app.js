// 업무 말투 변환기 — 버튼 이벤트 + API 호출 + 결과 출력

// 화면과 API를 같은 FastAPI 서버가 제공하므로 빈 문자열(같은 주소)을 사용한다.
// 로컬(http://localhost:8000)과 Vercel 배포 주소 모두 수정 없이 동작한다.
const API_BASE = "";

const inputText = document.getElementById("inputText");
const outputText = document.getElementById("outputText");
const convertBtn = document.getElementById("convertBtn");
const copyBtn = document.getElementById("copyBtn");
const statusEl = document.getElementById("status");
const charCount = document.getElementById("charCount");
const targetButtons = document.querySelectorAll(".target-btn");

// F-02: 수신 대상은 한 번에 하나만 선택
targetButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
        targetButtons.forEach((b) => {
            b.classList.remove("active");
            b.setAttribute("aria-checked", "false");
        });
        btn.classList.add("active");
        btn.setAttribute("aria-checked", "true");
    });
});

// 글자 수 표시
inputText.addEventListener("input", () => {
    charCount.textContent = `${inputText.value.length} / ${inputText.maxLength}`;
});

function setStatus(message, isError = false) {
    statusEl.textContent = message;
    statusEl.classList.toggle("error", isError);
}

// F-05: 처리 중 로딩 표시
function setLoading(isLoading) {
    convertBtn.disabled = isLoading;
    convertBtn.classList.toggle("loading", isLoading);
    convertBtn.querySelector(".btn-label").textContent = isLoading ? "변환 중…" : "변환하기";
    if (isLoading) setStatus("말투를 바꾸는 중이에요. 잠시만 기다려 주세요.");
}

// F-03, F-04: API 호출 후 결과 출력
async function convertTone() {
    const text = inputText.value.trim();
    const target = document.querySelector(".target-btn.active")?.dataset.target;

    if (!text) {
        setStatus("바꿀 내용을 먼저 입력해 주세요.", true);
        inputText.focus();
        return;
    }
    if (!target) {
        setStatus("받는 사람을 먼저 골라 주세요.", true);
        return;
    }

    setLoading(true);

    try {
        const response = await fetch(`${API_BASE}/api/convert`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text, target_audience: target }),
        });
        const data = await response.json();

        if (!response.ok) {
            // 422는 detail이 배열, 500은 문자열로 온다
            const detail = Array.isArray(data.detail) ? data.detail[0]?.msg : data.detail;
            throw new Error(detail || `서버 오류 (${response.status})`);
        }

        outputText.value = data.converted_text;
        copyBtn.disabled = false;
        setStatus("변환이 끝났어요.");
    } catch (error) {
        setStatus(`변환하지 못했어요: ${error.message}`, true);
    } finally {
        setLoading(false);
        if (statusEl.textContent.startsWith("말투를")) setStatus("");
    }
}

// F-06: 결과 복사
async function copyResult() {
    if (!outputText.value) return;
    try {
        await navigator.clipboard.writeText(outputText.value);
    } catch {
        // clipboard API를 쓸 수 없는 환경(http 등)용 대체 방법
        outputText.select();
        document.execCommand("copy");
    }
    setStatus("복사했어요. 메신저나 메일에 붙여 넣으세요.");
}

convertBtn.addEventListener("click", convertTone);
copyBtn.addEventListener("click", copyResult);

// Ctrl + Enter로도 변환
inputText.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) convertTone();
});
