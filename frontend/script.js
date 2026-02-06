let mediaRecorder;
let audioChunks = [];
let stream;
let interviewId = null;
let startTime = null;

const video = document.getElementById("video");
const startBtn = document.getElementById("startBtn");
const recordBtn = document.getElementById("recordBtn");
const submitBtn = document.getElementById("submitBtn");
const questionBox = document.getElementById("questionBox");
const analysis = document.getElementById("analysis");

/* Final Report Elements */
const finalReport = document.getElementById("finalReport");
const overallScoreEl = document.getElementById("overallScore");
const strengthsEl = document.getElementById("strengths");
const improvementsEl = document.getElementById("improvements");
const answersList = document.getElementById("answersList");

/* ========== ENHANCED UI INTERACTIONS ========== */

// Add visual feedback on button interactions
function addButtonFeedback() {
  const buttons = document.querySelectorAll('button');
  buttons.forEach(btn => {
    btn.addEventListener('mousedown', function() {
      this.style.transform = 'scale(0.95)';
    });
    btn.addEventListener('mouseup', function() {
      this.style.transform = '';
    });
  });
}

// Question box typing effect (optional enhancement)
function typeQuestion(text, element) {
  element.textContent = '';
  let index = 0;
  
  const typeInterval = setInterval(() => {
    if (index < text.length) {
      element.textContent += text[index];
      index++;
    } else {
      clearInterval(typeInterval);
    }
  }, 30);
}

// Smooth scroll animations
function observeElements() {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.box').forEach(box => {
    box.style.opacity = '0';
    box.style.transform = 'translateY(20px)';
    box.style.transition = 'all 0.5s ease';
    observer.observe(box);
  });
}

// Add ripple effect to buttons
function createRipple(event) {
  const button = event.currentTarget;
  const ripple = document.createElement('span');
  const rect = button.getBoundingClientRect();
  const size = Math.max(rect.width, rect.height);
  const x = event.clientX - rect.left - size / 2;
  const y = event.clientY - rect.top - size / 2;

  ripple.style.width = ripple.style.height = size + 'px';
  ripple.style.left = x + 'px';
  ripple.style.top = y + 'px';
  ripple.classList.add('ripple');

  button.appendChild(ripple);

  setTimeout(() => ripple.remove(), 600);
}

// Initialize UI enhancements
document.addEventListener('DOMContentLoaded', () => {
  addButtonFeedback();
  
  // Add ripple effect to all buttons
  const buttons = document.querySelectorAll('button');
  buttons.forEach(button => {
    button.addEventListener('click', createRipple);
  });
});

/* ========== ORIGINAL FUNCTIONALITY ========== */

/* Init Media */
async function initMedia() {
  stream = await navigator.mediaDevices.getUserMedia({
    video: true,
    audio: true
  });

  video.srcObject = stream;

  mediaRecorder = new MediaRecorder(stream);

  mediaRecorder.ondataavailable = e => {
    audioChunks.push(e.data);
  };

  mediaRecorder.onstop = handleRecordingStop;
}

initMedia();

/* Question Speech */
function speak(text) {
  speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  speechSynthesis.speak(utterance);
}

function showQuestion(text) {
  questionBox.textContent = text;
  
  // Add shake animation for emphasis
  questionBox.style.animation = 'none';
  setTimeout(() => {
    questionBox.style.animation = 'fadeIn 0.5s ease';
  }, 10);
  
  speak(text);
  recordBtn.disabled = false;
}

/* Start Interview */
startBtn.onclick = async () => {
  const res = await fetch("http://localhost:8000/interview/start", {
    method: "POST"
  });

  const data = await res.json();

  interviewId = data.interview_id;
  showQuestion(data.question);

  startBtn.disabled = true;
  
  // Visual feedback
  startBtn.style.opacity = '0.4';
};

/* Record Answer */
recordBtn.onclick = () => {
  audioChunks = [];
  mediaRecorder.start();
  startTime = Date.now();

  recordBtn.disabled = true;
  submitBtn.disabled = false;
  
  // Add recording indicator animation
  recordBtn.style.opacity = '0.4';
  video.style.borderColor = '#ef4444';
  video.style.boxShadow = '0 0 40px rgba(239, 68, 68, 0.5)';
};

/* Capture Frame */
function captureFrame() {
  const canvas = document.createElement("canvas");
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;

  const ctx = canvas.getContext("2d");
  ctx.drawImage(video, 0, 0);

  return new Promise(resolve => {
    canvas.toBlob(blob => resolve(blob), "image/jpeg");
  });
}

/* Submit Answer */
submitBtn.onclick = () => {
  submitBtn.disabled = true;
  mediaRecorder.stop();
  
  // Reset video border
  video.style.borderColor = '';
  video.style.boxShadow = '';
};

/* Handle Stop */
async function handleRecordingStop() {
  if (!audioChunks.length) {
    alert("No audio detected. Please record again.");

    questionBox.textContent = "Please answer the same question again 🎙️";
    recordBtn.disabled = false;
    submitBtn.disabled = true;
    recordBtn.style.opacity = '';
    return;
  }

  const audioBlob = new Blob(audioChunks, { type: "audio/webm" });
  const imageBlob = await captureFrame();
  const responseTime = (Date.now() - startTime) / 1000;

  const formData = new FormData();
  formData.append("audio", audioBlob, "answer.webm");
  formData.append("image", imageBlob, "frame.jpg");
  formData.append("response_time", responseTime);

  questionBox.textContent = "Analyzing your answer… ⏳";

  const res = await fetch(
    `http://localhost:8000/interview/${interviewId}/answer`,
    {
      method: "POST",
      body: formData
    }
  );

  const data = await res.json();

  /* Backend No Audio */
  if (data.error === "NO_AUDIO") {
    alert(data.message || "No audio detected");

    questionBox.textContent = "Please answer the same question again 🎙️";
    recordBtn.disabled = false;
    submitBtn.disabled = true;
    recordBtn.style.opacity = '';
    return;
  }

  /* Retry */
  if (data.retry) {
    alert(data.message || "Please record again");

    questionBox.textContent = "Please answer the same question again 🎙️";
    recordBtn.disabled = false;
    submitBtn.disabled = true;
    recordBtn.style.opacity = '';
    return;
  }

  /* Render Analysis */
  renderAnalysis(data);

  /* Next or Finish */
  if (data.next?.has_next) {
    showQuestion(data.next.question);
    submitBtn.disabled = true;
    submitBtn.style.opacity = '';
  } else {
    finishInterview();
  }
}

/* Finish Interview */
async function finishInterview() {
  speechSynthesis.cancel();

  questionBox.textContent = "Interview completed 🎉";
  recordBtn.disabled = true;
  submitBtn.disabled = true;

  await loadFinalReport();
}

/* Final Report */
async function loadFinalReport() {
  const res = await fetch(
    `http://localhost:8000/interview/${interviewId}/report`
  );

  const data = await res.json();

  finalReport.classList.remove("hidden");
  
  // Trigger animations
  setTimeout(observeElements, 100);

  overallScoreEl.textContent = `${data.overall_score}/10`;
  strengthsEl.textContent = data.strengths;
  improvementsEl.textContent = data.improvements;

  answersList.innerHTML = "";

  data.answers.forEach((a, index) => {
    const li = document.createElement("li");
    li.textContent = `Q${a.question_index}: Confidence ${a.confidence}, Engagement ${a.engagement}`;
    li.style.animationDelay = `${index * 0.1}s`;
    answersList.appendChild(li);
  });
  
  // Smooth scroll to report
  setTimeout(() => {
    finalReport.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, 300);
}

/* Show Analysis */
function renderAnalysis(data) {
  analysis.innerHTML = `
    <h3>Answer Feedback</h3>
    <p><strong>Confidence:</strong> <span>${data.analysis.audio.confidence_score}</span></p>
    <p><strong>Speech Speed:</strong> <span>${data.analysis.audio.speed}</span></p>
    <p><strong>Fillers:</strong> <span>${data.analysis.audio.filler_count}</span></p>
    <p><strong>Eye Contact:</strong> <span>${data.analysis.video.eye_contact}</span></p>
    <p><strong>Engagement:</strong> <span>${data.analysis.video.engagement_score}</span></p>
  `;
  
  // Trigger fade-in animation
  analysis.style.opacity = '0';
  setTimeout(() => {
    analysis.style.opacity = '1';
  }, 50);
}

/* ========== CSS FOR RIPPLE EFFECT ========== */
const style = document.createElement('style');
style.textContent = `
  button {
    position: relative;
    overflow: hidden;
  }
  
  .ripple {
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.4);
    transform: scale(0);
    animation: ripple-animation 0.6s ease-out;
    pointer-events: none;
  }
  
  @keyframes ripple-animation {
    to {
      transform: scale(4);
      opacity: 0;
    }
  }
`;
document.head.appendChild(style);
