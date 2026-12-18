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
  { slug: 'events', title: 'Events & reward pools', short: 'Events', blurb: 'Public events, schedules and what they drop.', data: 'events', maxAgeHours: 12 },
  { slug: 'scoreboard', title: 'Season Scoreboard', short: 'Scoreboard', blurb: 'Current season, rank rewards and time left.', data: 'scoreboard', maxAgeHours: 24 },
  { slug: 'daily-ops', title: 'Daily Ops & Expeditions', short: 'Daily Ops', blurb: "Today's Daily Ops mutations and Expedition rotation.", data: 'daily-ops', maxAgeHours: 12 },
  { slug: 'nuke-codes', title: 'Nuke codes', short: 'Nuke codes', blurb: "This week's silo codes for Alpha, Bravo and Charlie.", data: 'nuke-codes', maxAgeHours: 8 },
  { slug: 'atomic-shop', title: 'Atomic Shop', short: 'Atomic Shop', blurb: 'Weekly and daily Atomic Shop rotation.', data: 'atomic-shop', maxAgeHours: 12 },
  { slug: 'news', title: 'Patch notes & news', short: 'News', blurb: 'Official patch notes and announcements.', data: 'news', maxAgeHours: 12 },
  { slug: 'guides', title: 'Guides & builds', short: 'Guides', blurb: 'Evergreen guides and build ideas.' },
];

export const sectionBySlug = (slug: string) => sections.find((s) => s.slug === slug)!;
