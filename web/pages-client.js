/* Connect the existing simulator UI to Python running in a Web Worker. */
const worker = new Worker(new URL("./pages-worker.js", document.baseURI));
const pending = new Map();
let nextId = 0;
let workerError;

worker.onmessage = ({data}) => {
  const request = pending.get(data.id);
  if (!request) return;
  pending.delete(data.id);
  request.resolve({ok: data.ok, json: async () => data.body});
};
worker.onerror = () => {
  workerError = new Error("The browser simulation engine could not start. Refresh to retry.");
  for (const request of pending.values()) request.reject(workerError);
  pending.clear();
};

window.simulatorFetch = (path, options) => new Promise((resolve, reject) => {
  if (workerError) {
    reject(workerError);
    return;
  }
  const id = nextId++;
  pending.set(id, {resolve, reject});
  worker.postMessage({id, path, body: options?.body});
});
