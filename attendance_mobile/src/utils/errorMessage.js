// utils/errorMessage.js
//
// STEP 14/§30-31: every screen in this app currently shows raw API
// errors via JSON.stringify(e.response?.data) — technically informative
// for debugging, but exactly the "AxiosError: Request failed..." style
// the spec calls out as bad UX. This centralizes translation from a
// caught axios error into one friendly, human-readable line, based on
// HTTP status, without ever touching how the API itself behaves.
//
// Usage: Alert.alert("Error", getErrorMessage(e));

export function getErrorMessage(error) {
  // No response at all = network failure (server unreachable, no internet, etc.)
  if (!error.response) {
    return "Unable to connect to the server. Check your internet connection and try again.";
  }

  const { status, data } = error.response;

  // Prefer the backend's own message when it's a clean, short string —
  // this app's API already returns readable {"detail": "..."} messages
  // for validation/business errors, so surface those directly rather
  // than replacing them with something generic.
  const backendDetail = extractReadableDetail(data);

  switch (status) {
    case 400:
      return backendDetail || "That request couldn't be completed. Please check the details and try again.";
    case 401:
      return "Your session has expired. Please log in again.";
    case 403:
      return backendDetail || "You don't have permission to do that.";
    case 404:
      return backendDetail || "That item couldn't be found.";
    case 429:
      return backendDetail || "Too many requests. Please wait a moment and try again.";
    case 500:
    case 502:
    case 503:
      return "Something went wrong on our end. Please try again.";
    default:
      return backendDetail || "Something went wrong. Please try again.";
  }
}

function extractReadableDetail(data) {
  if (!data) return null;
  if (typeof data === "string") return data;
  if (typeof data.detail === "string") return data.detail;
  // Some validation errors come back as {"field": ["message"]} — grab
  // the first one rather than dumping the whole object.
  if (typeof data === "object") {
    const firstKey = Object.keys(data)[0];
    const firstValue = data[firstKey];
    if (Array.isArray(firstValue) && typeof firstValue[0] === "string") {
      return firstValue[0];
    }
    if (typeof firstValue === "string") {
      return firstValue;
    }
  }
  return null;
}