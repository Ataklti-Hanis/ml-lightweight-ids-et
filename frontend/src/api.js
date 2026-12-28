export async function api(path, body) {
  const options = {};
  if (body) {
    const isFile = body instanceof FormData;
    options.method = "POST";
    options.headers = { "X-Requested-With": "ids" };
    if (!isFile) options.headers["Content-Type"] = "application/json";
    options.body = isFile ? body : JSON.stringify(body);
  }
  const response = await fetch("/api" + path, options).catch(() => null);
  const data = await response?.json().catch(() => null);
  if (!response?.ok || !data) {
    throw new Error(data?.error || "Cannot reach the server. Is Flask running?");
  }
  return data;
}