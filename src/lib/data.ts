// Loads scraper output from /data/*.json at build time.
// Every scraper writes the same envelope (see docs/SOURCES.md):
//   { "updated_at": ISO-8601 string, "stale": boolean, "source": string, "items": [...] }

export interface DataFile<T = unknown> {
  updated_at: string;
  checked_at?: string; // last successful scrape, even if content was unchanged
  stale?: boolean;
  source?: string;
  error?: string;
  items: T[];
  [extra: string]: unknown; // section-specific fields, e.g. valid_until
}

const files = import.meta.glob<DataFile>('../../data/*.json', { eager: true, import: 'default' });

export function loadData<T = unknown>(name: string): DataFile<T> | undefined {
  return files[`../../data/${name}.json`] as DataFile<T> | undefined;
}
