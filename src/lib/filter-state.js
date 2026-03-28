const STORAGE_KEY = "filtros_novo_pac_v1";

export function readSavedFilters(page = "index") {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    const store = JSON.parse(raw);
    return store[page] ?? {};
  } catch {
    return {};
  }
}

export function syncFilters(page, filters) {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    const store = raw ? JSON.parse(raw) : {};
    store[page] = filters;
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(store));
  } catch {
    // storage unavailable
  }
}

export function clearSavedFilters(page) {
  try {
    if (!page) {
      sessionStorage.removeItem(STORAGE_KEY);
      return;
    }
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return;
    const store = JSON.parse(raw);
    delete store[page];
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(store));
  } catch {
    // storage unavailable
  }
}
