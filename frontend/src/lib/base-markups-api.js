import { requestJson } from "./api";
import { toBaseMarkups } from "./base-markups";

export async function fetchBaseMarkups(signal) {
  const data = await requestJson("/api/base-markups", { signal });
  return toBaseMarkups(data);
}

export async function saveBaseMarkups(body) {
  await requestJson("/api/base-markups", {
    method: "PUT",
    body,
  });
}