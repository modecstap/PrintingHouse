import { requestJson } from "../../../lib/api";

export async function createCatalog(path, body) {
  return requestJson(path, { method: "POST", body });
}

export async function replaceCatalog(path, body) {
  return requestJson(path, { method: "PUT", body });
}

export async function deleteCatalog(path, body) {
  return requestJson(path, { method: "DELETE", body });
}
