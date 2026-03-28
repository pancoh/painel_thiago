import {resolveCurrentNavPath} from "./src/lib/navigation.js";

export default {
  title: "Painel Novo PAC",
  base: process.env.CI ? "/painel_thiago/" : "/",
  root: "src",
  output: "dist",
  theme: "air",
  sidebar: false,
  toc: false,
  pager: false,
  search: false,
  pages: [
    {name: "Visão Geral", path: "index"},
    {name: "OGU — Repasses", path: "ogu"},
    {name: "FIN — Financiamentos", path: "fin"},
    {name: "Suspensivas", path: "suspensivas"},
    {name: "Legado", path: "legado"},
  ],
  head: `
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Serif:wght@500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="./theme.css">
  `,
  header: `
    <div class="site-shell">
      <div class="site-topbar">
        <div class="brand-lockup">
          <a class="brand-home" href="./" aria-label="Painel Novo PAC">
            <div class="brand-text">
              <span class="brand-kicker">Ministério das Cidades</span>
              <span class="brand-title">Painel Novo PAC</span>
            </div>
          </a>
        </div>
        <nav class="site-nav" aria-label="Navegação principal">
          <a href="./">Visão Geral</a>
          <a href="./ogu">OGU</a>
          <a href="./fin">FIN</a>
          <a href="./suspensivas">Suspensivas</a>
          <a href="./legado">Legado</a>
        </nav>
      </div>
    </div>
    <script>
      const resolveCurrentNavPath = ${resolveCurrentNavPath.toString()};
      (() => {
        const currentNavPath = resolveCurrentNavPath(location.pathname);
        document.querySelectorAll(".site-nav a").forEach(a => {
          const href = new URL(a.getAttribute("href"), location.href).pathname.replace(/\\/$/, "") || "/";
          if (href === currentNavPath) a.setAttribute("aria-current", "page");
        });
      })();
    </script>
  `,
  footer: `
    <div class="site-shell footer-shell">
      <hr class="page-note-divider" style="margin-top:0">
      <div class="footer-content">
        <div class="footer-info">
          <p>Painel para acompanhamento de contratos Novo PAC — fontes OGU e FIN.</p>
        </div>
      </div>
    </div>
  `,
};
