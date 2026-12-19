// Single source of truth for site navigation and section metadata.
// `data` names the JSON file in /data (without .json) that feeds the section.
// `maxAgeHours` is how old that file may get before the section is flagged
// "may be out of date".

export interface Section {
  slug: string; // '' for home
  title: string;
  short: string; // nav label
  blurb: string;
  data?: string;
  maxAgeHours?: number;
}

export const sections: Section[] = [
  { slug: '', title: "What's live now", short: 'Home', blurb: 'Everything happening in Appalachia today.' },
  { slug: 'events', title: 'Events & reward pools', short: 'Events', blurb: 'Public events, where to find them, and live event announcements.', data: 'events', maxAgeHours: 48 },
  { slug: 'scoreboard', title: 'Season Scoreboard', short: 'Scoreboard', blurb: 'The current season and recent seasons.', data: 'scoreboard', maxAgeHours: 48 },
  { slug: 'daily-ops', title: 'Daily Ops & Expeditions', short: 'Daily Ops', blurb: 'How Daily Ops work and what to expect. No live rotation is published anywhere, so this is a guide.' },
  { slug: 'nuke-codes', title: 'Nuke codes', short: 'Nuke codes', blurb: "This week's silo codes for Alpha, Bravo and Charlie.", data: 'nuke-codes', maxAgeHours: 8 },
  { slug: 'atomic-shop', title: 'Atomic Shop', short: 'Atomic Shop', blurb: 'Featured bundles and the daily 50% off deal for the month.', data: 'atomic-shop', maxAgeHours: 48 },
  { slug: 'news', title: 'Patch notes & news', short: 'News', blurb: 'Official patch notes and announcements.', data: 'news', maxAgeHours: 12 },
  { slug: 'videos', title: 'Creator videos', short: 'Videos', blurb: 'Recent Fallout 76 videos from community creators. Shorts are left out.', data: 'videos', maxAgeHours: 24 },
  { slug: 'tools', title: 'Tools & trackers', short: 'Tools', blurb: 'Reset countdowns and a daily checklist that remembers what you have done.' },
  { slug: 'guides', title: 'Guides & builds', short: 'Guides', blurb: 'Evergreen guides and build ideas.' },
];

export const sectionBySlug = (slug: string) => sections.find((s) => s.slug === slug)!;
