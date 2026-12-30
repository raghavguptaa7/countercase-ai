export const HISTORY_KEY = "countercase.history.v1";
export const LIMIT = 30;

export function loadHistory(storage) {
  try {
    const rows = JSON.parse(storage.getItem(HISTORY_KEY));
    if (!Array.isArray(rows)) return [];
    return rows
      .filter(
        (row) =>
          row &&
          typeof row.id === "string" &&
          typeof row.request?.code === "string" &&
          typeof row.request?.problem === "string" &&
          ["java", "cpp", "python"].includes(row.request.language) &&
          typeof row.result?.failed === "boolean",
      )
      .slice(0, LIMIT);
  } catch {
    return [];
  }
}

export function appendHistory(rows, request, result, now = Date.now()) {
  return [
    { id: String(now), at: now, request, result },
    ...rows.filter((row) => row.id !== String(now)),
  ].slice(0, LIMIT);
}

export function saveHistory(storage, rows) {
  try {
    if (rows.length) storage.setItem(HISTORY_KEY, JSON.stringify(rows));
    else storage.removeItem(HISTORY_KEY);
    return true;
  } catch {
    return false;
  }
}
