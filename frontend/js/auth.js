async function registerUser(event) {
  event.preventDefault();

  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;

  const message = document.getElementById("message");

  try {
    const response = await secureFetch("/api/register", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        username: username,
        password: password,
      }),
    });

    const result = await response.json();

    if (response.ok) {
      message.textContent = result.message;
      message.className =
        "mb-5 text-sm rounded-lg bg-green-50 p-3 text-green-600";

      document.getElementById("register-form").reset();

      setTimeout(() => {
        window.location.href = "/login";
      }, 3000);
    } else {
      message.textContent = result.message;
      message.className = "mb-5 text-sm rounded-lg bg-red-50 p-3 text-red-600";
    }
  } catch (error) {
    console.error("Registration error:", error);

    message.textContent = "Could not connect to the server.";
    message.className = "mb-5 text-sm rounded-lg bg-red-50 p-3 text-red-600";
  }
}

async function loginUser(event) {
  event.preventDefault();

  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;

  const message = document.getElementById("message");

  try {
    const response = await secureFetch("/api/login", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        username,
        password,
      }),
    });

    const result = await response.json();

    if (response.ok) {
      // Login clears the previous Flask session.
      // Retrieve a new CSRF token for the new session.
      await refreshCsrfToken();

      window.location.href = "/dashboard";
    } else {
      message.textContent = result.message;
      message.className = "mb-5 text-sm rounded-lg bg-red-50 p-3 text-red-600";
    }
  } catch (error) {
    console.error("Login error:", error);

    message.textContent = "Could not connect to the server.";
    message.className = "mb-5 text-sm rounded-lg bg-red-50 p-3 text-red-600";
  }
}

async function logoutUser() {
  try {
    const response = await secureFetch("/api/logout", {
      method: "POST",
    });

    if (response.ok) {
      window.location.href = "/login";
    }
  } catch (error) {
    console.error("Logout error:", error);
  }
}
