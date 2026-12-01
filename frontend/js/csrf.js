let csrfTokenPromise = null;

async function getCsrfToken() {
  if (!csrfTokenPromise) {
    csrfTokenPromise = fetch("/api/csrf-token")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Could not retrieve CSRF token.");
        }

        return response.json();
      })
      .then((data) => data.csrf_token);
  }

  return csrfTokenPromise;
}

async function refreshCsrfToken() {
  csrfTokenPromise = null;
  return await getCsrfToken();
}

async function secureFetch(url, options = {}) {
  const method = (options.method || "GET").toUpperCase();
  const headers = new Headers(options.headers || {});

  if (!["GET", "HEAD", "OPTIONS", "TRACE"].includes(method)) {
    const token = await getCsrfToken();
    headers.set("X-CSRFToken", token);
  }

  return fetch(url, {
    ...options,
    headers: headers,
  });
}
