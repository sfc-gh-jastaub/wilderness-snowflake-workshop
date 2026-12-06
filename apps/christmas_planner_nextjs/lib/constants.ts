/** App title — displayed in the nav header and browser tab */
export const APP_TITLE = 'Christmas Tent Planner';

/** Path to the logo in /public (used in the header and as favicon). next/image and the favicon
 *  don't add the base path, so the static sample (served under a sub-path) prefixes it here. */
export const LOGO_SRC = `${(process.env.NEXT_PUBLIC_BASE_PATH ?? '').replace(/\/$/, '')}/icon.svg`;

/**
 * Pages listed under "Go to" in the ⌘K command palette. The group is hidden
 * while this is empty. Add an entry ("/orders") for every page you create.
 */
export const NAV_ITEMS: { label: string; href: string }[] = [];

/** Kept empty: the template demo prompts are not used by this app. */
export const EXAMPLE_PROMPTS: string[] = [];
