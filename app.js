/**
 * ApexInterview AI - Vanilla JavaScript App Controller
 */

document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements
  const candidateSelect = document.getElementById("candidateSelect");
  const startBtn = document.getElementById("startBtn");
  const endBtn = document.getElementById("endBtn");
  const profileBody = document.getElementById("profileBody");

  const timerDisplay = document.getElementById("timerDisplay");
  const questionCounter = document.getElementById("questionCounter");
  const daysCoveredBadge = document.getElementById("daysCoveredBadge");
  const activeTopicBadge = document.getElementById("activeTopicBadge");
  const difficultyBadge = document.getElementById("difficultyBadge");

  const interviewerStatus = document.getElementById("interviewerStatus");
  const chatMessages = document.getElementById("chatMessages");
  const typingIndicator = document.getElementById("typingIndicator");
  const answerInput = document.getElementById("answerInput");
  const sendBtn = document.getElementById("sendBtn");

  const feedbackModal = document.getElementById("feedbackModal");
  const closeModalBtn = document.getElementById("closeModalBtn");
  const modalCloseBtn = document.getElementById("modalCloseBtn");

  // Application State
  let activeCandidates = [];
  let currentCandidate = null;
  let activeSessionId = null;
  let timerInterval = null;
  let secondsElapsed = 0;
  let currentQuestionData = null;

  // Initialize App
  init();

  async function init() {
    await fetchCandidates();
    setupEventListeners();
  }

  async function fetchCandidates() {
    try {
      const response = await fetch("/api/candidates");
      if (response.ok) {
        activeCandidates = await response.json();
        populateCandidateSelect();
      }
    } catch (err) {
      console.error("Failed to load candidates:", err);
    }
  }

  function populateCandidateSelect() {
    candidateSelect.innerHTML = "";
    activeCandidates.forEach((cand) => {
      const opt = document.createElement("option");
      opt.value = cand.candidate_id;
      opt.textContent = `${cand.name} (${cand.target_role})`;
      candidateSelect.appendChild(opt);
    });

    if (activeCandidates.length > 0) {
      selectCandidate(activeCandidates[0].candidate_id);
    }
  }

  function selectCandidate(candidateId) {
    currentCandidate = activeCandidates.find(
      (c) => c.candidate_id === candidateId,
    );
    if (!currentCandidate) return;

    // Render profile card in sidebar
    profileBody.innerHTML = `
      <div class="profile-info-card">
        <div class="profile-name">${currentCandidate.name}</div>
        <div class="profile-role">${currentCandidate.target_role}</div>
        <div style="font-size:12px; color:var(--text-muted); margin-top:4px;">
          Experience: <strong>${currentCandidate.experience_years} yrs</strong> | Completed Days: <strong>${currentCandidate.completed_days.join(", ")}</strong>
        </div>
        <div style="font-size:12px; color:var(--text-muted); margin-top:8px;">Primary Skills:</div>
        <div class="skill-pills">
          ${currentCandidate.self_reported_skills.map((s) => `<span class="skill-pill">${s}</span>`).join("")}
        </div>
        <div style="font-size:12px; color:var(--text-muted); margin-top:8px;">Focus Weak Areas:</div>
        <div class="skill-pills">
          ${currentCandidate.weak_areas.map((w) => `<span class="skill-pill weak-pill">${w}</span>`).join("")}
        </div>
      </div>
    `;
  }

  function setupEventListeners() {
    candidateSelect.addEventListener("change", (e) => {
      selectCandidate(e.target.value);
    });

    startBtn.addEventListener("click", startInterviewSession);
    endBtn.addEventListener("click", endInterviewSession);
    sendBtn.addEventListener("click", submitAnswer);

    answerInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        submitAnswer();
      }
    });

    closeModalBtn.addEventListener("click", hideModal);
    modalCloseBtn.addEventListener("click", hideModal);
  }

  function startTimer() {
    clearInterval(timerInterval);
    secondsElapsed = 0;
    timerInterval = setInterval(() => {
      secondsElapsed++;
      const mins = String(Math.floor(secondsElapsed / 60)).padStart(2, "0");
      const secs = String(secondsElapsed % 60).padStart(2, "0");
      timerDisplay.textContent = `${mins}:${secs}`;
    }, 1000);
  }

  function stopTimer() {
    clearInterval(timerInterval);
  }

  async function startInterviewSession() {
    if (!currentCandidate) return;

    try {
      startBtn.disabled = true;
      candidateSelect.disabled = true;
      showTypingIndicator();

      const response = await fetch("/api/interview/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ candidate_id: currentCandidate.candidate_id }),
      });

      if (!response.ok) throw new Error("Failed to start session");

      const data = await response.json();
      activeSessionId = data.session_id;
      currentQuestionData = data.first_question;

      // Update UI Controls
      startBtn.classList.add("hidden");
      endBtn.classList.remove("hidden");
      answerInput.disabled = false;
      sendBtn.disabled = false;
      answerInput.focus();

      interviewerStatus.innerHTML = `<span class="pulse-dot"></span> Interviewing ${data.candidate_name}`;

      // Reset Chat Stream
      chatMessages.innerHTML = "";
      startTimer();

      hideTypingIndicator();
      renderAIQuestion(data.first_question);
    } catch (err) {
      console.error(err);
      alert("Error starting interview session: " + err.message);
      startBtn.disabled = false;
      candidateSelect.disabled = false;
      hideTypingIndicator();
    }
  }

  function renderAIQuestion(qData) {
    currentQuestionData = qData;

    // Update Metrics
    questionCounter.textContent = `${qData.question_number} / ${qData.total_questions}`;
    activeTopicBadge.textContent = qData.topic_name;
    difficultyBadge.textContent = `Difficulty: ${qData.difficulty.toUpperCase()}`;
    difficultyBadge.classList.remove("hidden");

    const msgRow = document.createElement("div");
    msgRow.className = "message-row message-ai";

    const followupBadge = qData.is_followup
      ? `<span class="badge badge-followup"><i class="fa-solid fa-code-fork"></i> Follow-up Probing Question</span>`
      : `<span class="badge badge-purple">Day ${qData.curriculum_day} Topic</span>`;

    msgRow.innerHTML = `
      <div class="avatar-ai-sm"><i class="fa-solid fa-robot"></i></div>
      <div>
        <div class="message-meta">
          <strong>AI Interviewer</strong> • Question ${qData.question_number} of ${qData.total_questions}
          ${followupBadge}
        </div>
        <div class="message-bubble">
          ${qData.question}
        </div>
      </div>
    `;

    chatMessages.appendChild(msgRow);
    scrollToBottom();
  }

  function renderUserAnswer(answerText) {
    const msgRow = document.createElement("div");
    msgRow.className = "message-row message-user";

    msgRow.innerHTML = `
      <div class="avatar-user"><i class="fa-solid fa-user"></i></div>
      <div>
        <div class="message-meta" style="justify-content: flex-end;">
          <strong>You</strong>
        </div>
        <div class="message-bubble">
          ${escapeHtml(answerText)}
        </div>
      </div>
    `;

    chatMessages.appendChild(msgRow);
    scrollToBottom();
  }

  function renderTurnEvaluation(evalData) {
    const lastAiMessage = chatMessages.querySelector(
      ".message-user:last-of-type",
    );
    if (!lastAiMessage) return;

    const evalCard = document.createElement("div");
    evalCard.className = "turn-eval-card";

    const scoreColor =
      evalData.score >= 75
        ? "#34d399"
        : evalData.score >= 55
          ? "#fbbf24"
          : "#fca5a5";

    evalCard.innerHTML = `
      <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
        <span><i class="fa-solid fa-square-poll-vertical"></i> Response Score:</span>
        <strong style="color:${scoreColor}">${evalData.score}/100</strong>
      </div>
      <div style="color:var(--text-muted); font-size:12px;">${evalData.feedback}</div>
    `;

    lastAiMessage.querySelector("div").appendChild(evalCard);
    scrollToBottom();
  }

  async function submitAnswer() {
    const text = answerInput.value.trim();
    if (!text || !activeSessionId) return;

    renderUserAnswer(text);
    answerInput.value = "";
    answerInput.disabled = true;
    sendBtn.disabled = true;

    showTypingIndicator();

    try {
      const response = await fetch("/api/interview/answer", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: activeSessionId,
          answer: text,
        }),
      });

      if (!response.ok) throw new Error("Failed to submit answer");

      const data = await response.json();
      hideTypingIndicator();

      // Update days covered badge
      daysCoveredBadge.textContent = `${data.covered_days_count} / 4 min`;

      // Render evaluation feedback on user answer
      renderTurnEvaluation(data.turn_evaluation);

      if (data.is_complete || !data.next_question) {
        // Session Complete!
        alert(
          "Interview session completed! Generating full evaluation dashboard...",
        );
        await endInterviewSession();
      } else {
        renderAIQuestion(data.next_question);
        answerInput.disabled = false;
        sendBtn.disabled = false;
        answerInput.focus();
      }
    } catch (err) {
      console.error(err);
      hideTypingIndicator();
      alert("Error submitting answer: " + err.message);
      answerInput.disabled = false;
      sendBtn.disabled = false;
    }
  }

  async function endInterviewSession() {
    if (!activeSessionId) return;

    stopTimer();
    answerInput.disabled = true;
    sendBtn.disabled = true;
    showTypingIndicator();

    try {
      const response = await fetch("/api/interview/end", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: activeSessionId }),
      });

      if (!response.ok) throw new Error("Failed to end session");

      const feedback = await response.json();
      hideTypingIndicator();

      renderDashboardModal(feedback);

      // Reset controls
      activeSessionId = null;
      startBtn.classList.remove("hidden");
      startBtn.disabled = false;
      candidateSelect.disabled = false;
      endBtn.classList.add("hidden");
      interviewerStatus.innerHTML = `<span class="pulse-dot"></span> Interview Completed`;
    } catch (err) {
      console.error(err);
      hideTypingIndicator();
      alert("Error generating feedback report: " + err.message);
    }
  }

  function renderDashboardModal(fb) {
    // 1. Render score gauge circle
    const overallVal = document.getElementById("overallScoreVal");
    const circleProgress = document.getElementById("scoreCircleProgress");

    overallVal.textContent = `${fb.overall_score}%`;
    const circumference = 2 * Math.PI * 50; // 314
    const offset = circumference - (fb.overall_score / 100) * circumference;
    setTimeout(() => {
      circleProgress.style.strokeDashoffset = offset;
    }, 100);

    // 2. Hiring recommendation badge
    const hiringBadge = document.getElementById("hiringBadge");
    hiringBadge.textContent = fb.hiring_recommendation;
    hiringBadge.className = "recommendation-badge ";

    if (fb.hiring_recommendation === "Strong Hire")
      hiringBadge.classList.add("rec-strong-hire");
    else if (fb.hiring_recommendation === "Hire")
      hiringBadge.classList.add("rec-hire");
    else if (fb.hiring_recommendation === "Lean Hire")
      hiringBadge.classList.add("rec-lean-hire");
    else hiringBadge.classList.add("rec-no-hire");

    document.getElementById("modalQuestionsAsked").textContent =
      fb.total_questions_asked;
    document.getElementById("modalDaysCovered").textContent =
      fb.covered_days.length;

    // 3. Topic grid
    const topicGrid = document.getElementById("topicBreakdownGrid");
    topicGrid.innerHTML = "";

    fb.topic_scores.forEach((t) => {
      const card = document.createElement("div");
      card.className = "topic-card";
      card.innerHTML = `
        <div class="topic-title">
          <span>${t.topic_name}</span>
          <span style="color:var(--primary)">${t.score}%</span>
        </div>
        <div class="topic-bar-bg">
          <div class="topic-bar-fill" style="width: ${t.score}%"></div>
        </div>
        <div style="font-size:11px; color:var(--text-muted); margin-top:6px; display:flex; justify-space-between;">
          <span>Status: ${t.status}</span>
          <span>Qs: ${t.questions_asked}</span>
        </div>
      `;
      topicGrid.appendChild(card);
    });

    // 4. Strengths, Weaknesses, Missed Concepts, Next Topics
    populateList("strengthsList", fb.strengths);
    populateList("weaknessesList", fb.weaknesses);
    populateList("missedConceptsList", fb.missed_concepts);
    populateList("nextTopicsList", fb.suggested_next_topics);

    feedbackModal.classList.remove("hidden");
  }

  function populateList(elementId, items) {
    const ul = document.getElementById(elementId);
    ul.innerHTML = "";
    if (!items || items.length === 0) {
      ul.innerHTML = "<li>None identified.</li>";
      return;
    }
    items.forEach((item) => {
      const li = document.createElement("li");
      li.textContent = item;
      ul.appendChild(li);
    });
  }

  function hideModal() {
    feedbackModal.classList.add("hidden");
  }

  function showTypingIndicator() {
    typingIndicator.classList.remove("hidden");
    scrollToBottom();
  }

  function hideTypingIndicator() {
    typingIndicator.classList.add("hidden");
  }

  function scrollToBottom() {
    setTimeout(() => {
      chatMessages.scrollTop = chatMessages.scrollHeight;
    }, 50);
  }

  function escapeHtml(str) {
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }
});
