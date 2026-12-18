// @ts-check
import { defineConfig } from 'astro/config';

// GitHub Pages project site: https://lucas-ygo.github.io/appalachia-today/
export default defineConfig({
  site: 'https://lucas-ygo.github.io',
  base: '/appalachia-today',
  trailingSlash: 'ignore',
});
