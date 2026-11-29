/* Run the original Python CPU off the main UI thread. */
let runtime;

async function startPython() {
  const indexURL = "https://cdn.jsdelivr.net/pyodide/v0.29.4/full/";
  importScripts(indexURL + "pyodide.js");
  const python = await loadPyodide({indexURL});
  const bundle = await fetch("./coretrace.zip");
  if (!bundle.ok) throw new Error("Could not load the CPU files.");
  python.unpackArchive(await bundle.arrayBuffer(), "zip");
  python.runPython("import json; from simulation import DEMO, OPCODES, simulate");
  return python;
}

self.onmessage = async ({data}) => {
  try {
    const python = await (runtime ??= startPython());
    if (data.path === "/api/config") {
      const config = python.runPython("json.dumps(dict(demo=DEMO, opcodes=list(OPCODES)))");
      self.postMessage({id: data.id, ok: true, body: JSON.parse(config)});
      return;
    }
    if (data.path !== "/api/simulate") throw new Error("Unknown simulator request.");
    python.globals.set("request_body", data.body);
    const result = python.runPython(`
try:
    response = {"frames": simulate(json.loads(request_body))}
except ValueError as error:
    response = {"error": str(error)}
json.dumps(response)
`);
    const body = JSON.parse(result);
    self.postMessage({id: data.id, ok: !body.error, body});
  } catch (error) {
    self.postMessage({id: data.id, ok: false, body: {error: error.message}});
  }
};
