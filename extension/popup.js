fetch("http://127.0.0.1:8765/status")
  .then((response) => response.json())
  .then((data) => {
    document.getElementById("status").textContent = data.ok
      ? "Local app bridge is reachable."
      : "Local app bridge did not respond.";
  })
  .catch(() => {
    document.getElementById("status").textContent = "Open the desktop app and enable recording.";
  });

