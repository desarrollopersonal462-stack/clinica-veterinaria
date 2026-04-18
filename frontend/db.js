// ── Base de datos IndexedDB ───────────────────────────────────────
const DB_NAME    = "vetclinic";
const DB_VERSION = 2;
const STORES     = ["propietarios", "pacientes", "citas", "tratamientos", "facturas", "clientes"];

let db;

function initDB() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, DB_VERSION);

    req.onupgradeneeded = e => {
      const database = e.target.result;
      STORES.forEach(name => {
        if (!database.objectStoreNames.contains(name)) {
          database.createObjectStore(name, { keyPath: "id", autoIncrement: true });
        }
      });
    };

    req.onsuccess = e => { db = e.target.result; resolve(db); };
    req.onerror   = e => reject(e.target.error);
  });
}

function getAll(store) {
  return new Promise((resolve, reject) => {
    const tx  = db.transaction(store, "readonly");
    const req = tx.objectStore(store).getAll();
    req.onsuccess = () => resolve(req.result);
    req.onerror   = () => reject(req.error);
  });
}

function addRecord(store, data) {
  return new Promise((resolve, reject) => {
    const tx  = db.transaction(store, "readwrite");
    const req = tx.objectStore(store).add(data);
    req.onsuccess = () => resolve(req.result);   // retorna el id generado
    req.onerror   = () => reject(req.error);
  });
}

function deleteRecord(store, id) {
  return new Promise((resolve, reject) => {
    const tx  = db.transaction(store, "readwrite");
    const req = tx.objectStore(store).delete(id);
    req.onsuccess = () => resolve();
    req.onerror   = () => reject(req.error);
  });
}

function updateRecord(store, data) {
  return new Promise((resolve, reject) => {
    const tx  = db.transaction(store, "readwrite");
    const req = tx.objectStore(store).put(data);
    req.onsuccess = () => resolve();
    req.onerror   = () => reject(req.error);
  });
}
