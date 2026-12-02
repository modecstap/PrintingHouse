const TOKEN_KEY = "access_token";

export function readAccessToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function writeAccessToken(accessToken) {
  localStorage.setItem(TOKEN_KEY, accessToken);
}

export function clearAccessToken() {
  localStorage.removeItem(TOKEN_KEY);
}

/**
 * @param {Record<string, unknown> | null | undefined} body
 * @returns {string | undefined}
 */
export function tokenFromAuthResponse(body) {
  const token = body?.[TOKEN_KEY];
  return typeof token === "string" ? token : undefined;
}