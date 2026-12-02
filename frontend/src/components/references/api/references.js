import { requestJson } from "../../../lib/api";
import { coerceJsonInt } from "../../../lib/coerce-json-int";
import { toReferenceList } from "../models/reference";

export async function fetchReferences(signal) {
  const data = await requestJson("/api/references", { signal });
  return toReferenceList(data);
}

export async function saveReference({ name, description, order_id }) {
  await requestJson("/api/references", {
    method: "POST",
    body: {
      name,
      description,
      order_id: coerceJsonInt(order_id),
    },
  });
}
