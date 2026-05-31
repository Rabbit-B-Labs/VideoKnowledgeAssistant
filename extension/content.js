function activeVideo() {
  const videos = Array.from(document.querySelectorAll("video"));
  if (!videos.length) return null;
  return videos.find((video) => !video.paused) || videos[0];
}

function sendStatus(extra = {}) {
  const video = activeVideo();
  fetch("http://127.0.0.1:8765/status", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      url: location.href,
      title: document.title,
      hasVideo: Boolean(video),
      paused: video ? video.paused : null,
      currentTime: video ? video.currentTime : null,
      ...extra
    })
  }).catch(() => {});
}

async function pollCommand() {
  try {
    const response = await fetch("http://127.0.0.1:8765/command");
    const data = await response.json();
    const video = activeVideo();
    if (!video || !data.command) {
      sendStatus();
      return;
    }
    if (data.command === "pause") {
      video.pause();
      sendStatus({ commandApplied: "pause" });
    }
    if (data.command === "resume") {
      await video.play().catch(() => {});
      sendStatus({ commandApplied: "resume" });
    }
  } catch (_) {
    // Desktop app may be closed; keep page quiet.
  }
}

setInterval(pollCommand, 700);
setInterval(sendStatus, 3000);
sendStatus();

