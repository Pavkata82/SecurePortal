async function loadComments() {
  const message = document.getElementById("message");
  const comments = document.getElementById("comments-content");

  if (!comments) return;

  try {
    const response = await fetch("/api/comments");
    const result = await response.json();

    if (!response.ok) {
      message.textContent = result.message || "Failed to load comments.";
      message.className = "mt-5 text-sm text-red-600";
      return;
    }

    comments.replaceChildren();

    result.comments.forEach((comment) => {
      const paragraphUsername = document.createElement("p");
      const paragraphContent = document.createElement("p");

      paragraphUsername.className = "mt-2 text-lg font-semibold text-slate-900";

      paragraphContent.className = "mt-2 text-lg text-slate-700";

      paragraphUsername.textContent = comment.username;

      // Safely display user-submitted content as plain text.
      paragraphContent.textContent = comment.content;

      comments.appendChild(paragraphUsername);
      comments.appendChild(paragraphContent);
    });
  } catch (error) {
    console.error("Comments error:", error);

    message.textContent = "Could not load comments information.";
    message.className = "mt-5 text-sm text-red-600";
  }
}

async function addComment(event) {
  event.preventDefault();

  const content = document.getElementById("content").value;
  const message = document.getElementById("message");

  try {
    const response = await secureFetch("/api/comments", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ content }),
    });

    const result = await response.json();

    if (response.ok) {
      message.textContent = result.message;
      message.className =
        "mt-5 rounded-lg bg-green-50 p-3 text-sm text-green-600";

      document.getElementById("register-form").reset();
    } else {
      message.textContent = result.message;
      message.className = "mt-5 rounded-lg bg-red-50 p-3 text-sm text-red-600";
    }
  } catch (error) {
    console.error("Uploading error:", error);

    message.textContent = "Could not connect to the server.";
    message.className = "mt-5 rounded-lg bg-red-50 p-3 text-sm text-red-600";
  }
}

// Load comments only when the comments container exists.
document.addEventListener("DOMContentLoaded", loadComments);
