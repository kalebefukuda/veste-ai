import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it, vi } from "vitest";

import RootLayout from "@/app/layout";

vi.mock("next/font/local", () => ({ default: () => ({ variable: "fonte-jakarta" }) }));

const APP = join(__dirname, "..", "app");

// Baixar a fonte do Google durante o build derrubou o CI e o deploy mais de uma vez.
describe("fonte da aplicação", () => {
  it("vem de arquivo do repositório, sem buscar no Google durante o build", () => {
    const layout = readFileSync(join(APP, "layout.tsx"), "utf8");

    expect(layout).not.toMatch(/next\/font\/google/);
    expect(layout).toMatch(/next\/font\/local/);
  });

  it("aplica a variável da fonte no html, que é de onde o Tailwind a lê", () => {
    const html = RootLayout({ children: null });

    expect(html.props.className).toBe("fonte-jakarta");
    expect(html.props.lang).toBe("pt-BR");
  });

  it("traz o arquivo da fonte e a licença OFL junto", () => {
    expect(existsSync(join(APP, "fonts", "plus-jakarta-sans-latin-wght-normal.woff2"))).toBe(true);
    expect(existsSync(join(APP, "fonts", "OFL.txt"))).toBe(true);
  });
});
