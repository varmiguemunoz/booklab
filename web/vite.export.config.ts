import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { viteSingleFile } from "vite-plugin-singlefile";

// Builds the reader as one HTML file with scripts, styles, fonts and logo inside.
export default defineConfig({
  plugins: [react(), viteSingleFile()],
  build: {
    outDir: "dist-export",
    emptyOutDir: true,
    assetsInlineLimit: Number.MAX_SAFE_INTEGER,
    rollupOptions: { input: "export.html" },
  },
});
