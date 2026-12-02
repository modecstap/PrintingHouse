import { tokenFromAuthResponse } from "../../../lib/access-token";
import { requestJson } from "../../../lib/api";

/**
 * @param {{ username: string, password: string }} credentials
 * @returns {Promise<string | undefined>}
 */
export async function requestAccessToken({ username, password }) {
  const raw = await requestJson("/auth/token", {
    method: "POST",
    body: { username, password },
  });
  return tokenFromAuthResponse(raw);
}
