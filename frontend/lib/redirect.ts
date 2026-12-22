/**
 * Where to go after signing in. Only paths on this site: the value comes from
 * the address bar, so a link could otherwise send a reader anywhere.
 */
export function safeRedirect(value: string | null): string {
  return value && /^\/(?![/\\])/.test(value) ? value : "/";
}
