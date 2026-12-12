document.addEventListener('DOMContentLoaded', () => {
  syncBiscuitManifest();
  initParallaxAndTilt();
  initMobileMenu();
  initCopyEmail();
  initLightboxModal();
  initPdfModal();
  initNavaSectionAndShowcase();
  initTrabalhosGalleries();
});

/* ==========================================================================
   1. SINCRONIZAÇÃO DE PROPS & LACINHOS/ESTRELINHAS EM TODA A PÁGINA
   ========================================================================== */
function syncBiscuitManifest() {
  const m = window.PROPS_MANIFEST;
  if (!m) return;

  if (Array.isArray(m.sumario) && m.sumario.length > 0) {
    document.querySelectorAll('.js-sumario-icon').forEach((img) => {
      const idx = parseInt(img.dataset.idx, 10);
      if (!Number.isNaN(idx) && m.sumario[idx]) {
        img.src = m.sumario[idx];
      }
    });

    if (m.sumario[7]) {
      document.querySelectorAll('.js-ornament-scroll').forEach((img) => {
        img.src = m.sumario[7];
      });
    }
  }

  if (Array.isArray(m.ferramentas) && m.ferramentas.length >= 4) {
    const toolsRow = document.getElementById('ceramic-tools-row');
    if (toolsRow) {
      const nomes = ['Adobe Photoshop', 'Adobe Illustrator', 'Adobe InDesign', 'Figma'];
      toolsRow.innerHTML = m.ferramentas
        .slice(0, 4)
        .map(
          (src, i) =>
            `<img src="${src}" alt="${nomes[i] || 'Ferramenta'}" title="${nomes[i] || ''}" />`
        )
        .join('');
    }
  }

  const todasPecas = Object.values(m).flat();
  const estrelas = todasPecas.filter((src) => src.includes('estrelas-detalhes')).sort();
  const estrelaCreme = estrelas[0] || 'assets/props/charms-biscuit-estrelas-detalhes-01.png';
  const estrelaRosa = estrelas[1] || 'assets/props/charms-biscuit-estrelas-detalhes-02.png';

  document.querySelectorAll('.js-star-cream').forEach((img) => {
    img.src = estrelaCreme;
  });
  document.querySelectorAll('.js-star-pink').forEach((img) => {
    img.src = estrelaRosa;
  });

  const imasLacinhos = todasPecas.filter((src) => src.includes('imas-lacinhos')).sort();
  const fallbackLacinhos = [
    'assets/props/charms-biscuit-imas-lacinhos-01.png',
    'assets/props/charms-biscuit-imas-lacinhos-02.png',
    'assets/props/charms-biscuit-imas-lacinhos-03.png',
    'assets/props/charms-biscuit-imas-lacinhos-04.png',
  ];
  const listaLacinhos = imasLacinhos.length > 0 ? imasLacinhos : fallbackLacinhos;

  document.querySelectorAll('.js-magnet').forEach((img) => {
    const idx = parseInt(img.dataset.magnetIdx || '0', 10) % listaLacinhos.length;
    img.src = listaLacinhos[idx];
  });
}

/* ==========================================================================
   2. PARALLAX & INCLINAÇÃO 3D NAS PEÇAS DE BISCUIT
   ========================================================================== */
function initParallaxAndTilt() {
  const stage = document.getElementById('hero-parallax-stage');
  if (stage) {
    const layers = stage.querySelectorAll('[data-parallax]');
    stage.addEventListener('mousemove', (e) => {
      const rect = stage.getBoundingClientRect();
      const offsetX = e.clientX - rect.left - rect.width / 2;
      const offsetY = e.clientY - rect.top - rect.height / 2;

      layers.forEach((layer) => {
        const factor = parseFloat(layer.dataset.parallax || '0.02');
        layer.style.transform = `translate3d(${offsetX * factor}px, ${offsetY * factor}px, 0)`;
      });
    });

    stage.addEventListener('mouseleave', () => {
      layers.forEach((layer) => {
        layer.style.transform = 'translate3d(0, 0, 0)';
      });
    });
  }

  document.querySelectorAll('[data-tilt]').forEach((el) => {
    const maxTilt = parseFloat(el.dataset.tiltMax || '10');
    el.addEventListener('mousemove', (e) => {
      const rect = el.getBoundingClientRect();
      const x = (e.clientX - rect.left) / rect.width - 0.5;
      const y = (e.clientY - rect.top) / rect.height - 0.5;
      el.style.transform = `perspective(500px) rotateX(${(-y * maxTilt).toFixed(2)}deg) rotateY(${(x * maxTilt).toFixed(2)}deg)`;
    });

    el.addEventListener('mouseleave', () => {
      el.style.transform = '';
    });
  });
}

/* ==========================================================================
   3. MENU MOBILE
   ========================================================================== */
function initMobileMenu() {
  const toggle = document.getElementById('mobile-nav-toggle');
  const nav = document.getElementById('primary-nav');
  if (!toggle || !nav) return;

  toggle.addEventListener('click', () => {
    const isOpen = nav.classList.toggle('is-open');
    toggle.setAttribute('aria-expanded', String(isOpen));
  });

  nav.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => {
      nav.classList.remove('is-open');
      toggle.setAttribute('aria-expanded', 'false');
    });
  });
}

/* ==========================================================================
   4. COPIAR E-MAIL COM FEEDBACK VISUAL
   ========================================================================== */
function initCopyEmail() {
  const buttons = [
    document.getElementById('btn-copy-email'),
    document.getElementById('btn-copy-email-footer'),
  ].filter(Boolean);

  buttons.forEach((btn) => {
    const originalHTML = btn.innerHTML;
    btn.addEventListener('click', async () => {
      const email = btn.dataset.email || 'brunalabanca.design@gmail.com';
      try {
        await navigator.clipboard.writeText(email);
        btn.innerHTML = 'E-mail copiado! ✓';
      } catch {
        btn.innerHTML = email;
      }
      setTimeout(() => {
        btn.innerHTML = originalHTML;
      }, 2400);
    });
  });
}

/* ==========================================================================
   5. LIGHTBOX DE IMAGENS & LEITOR DE PDF
   ========================================================================== */
let openLightboxFn = null;
let openPdfFn = null;

function initLightboxModal() {
  const modal = document.getElementById('lightbox-modal');
  const imgEl = document.getElementById('lightbox-img');
  const titleEl = document.getElementById('lightbox-title');
  const counterEl = document.getElementById('lightbox-counter');
  const prevBtn = document.getElementById('lightbox-prev');
  const nextBtn = document.getElementById('lightbox-next');
  const closeBtn = document.getElementById('lightbox-close');

  if (!modal || !imgEl) return;

  let imagens = [];
  let indice = 0;

  function atualizarSlide() {
    if (imagens.length === 0) return;
    imgEl.src = imagens[indice];
    if (counterEl) {
      counterEl.textContent = `${String(indice + 1).padStart(2, '0')} / ${String(imagens.length).padStart(2, '0')}`;
    }
    if (prevBtn) prevBtn.style.display = imagens.length > 1 ? 'flex' : 'none';
    if (nextBtn) nextBtn.style.display = imagens.length > 1 ? 'flex' : 'none';
  }

  openLightboxFn = function (titulo, lista, indiceInicial = 0) {
    imagens = lista;
    indice = indiceInicial;
    if (titleEl) titleEl.textContent = titulo;
    atualizarSlide();
    modal.classList.add('is-open');
    modal.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  };

  function fechar() {
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  prevBtn?.addEventListener('click', () => {
    indice = (indice - 1 + imagens.length) % imagens.length;
    atualizarSlide();
  });

  nextBtn?.addEventListener('click', () => {
    indice = (indice + 1) % imagens.length;
    atualizarSlide();
  });

  closeBtn?.addEventListener('click', fechar);
  modal.addEventListener('click', (e) => {
    if (e.target === modal) fechar();
  });

  document.addEventListener('keydown', (e) => {
    if (!modal.classList.contains('is-open')) return;
    if (e.key === 'Escape') fechar();
    if (e.key === 'ArrowLeft') prevBtn?.click();
    if (e.key === 'ArrowRight') nextBtn?.click();
  });

  bindLightboxTriggers();
}

function bindLightboxTriggers() {
  document.querySelectorAll('.js-open-stack').forEach((trigger) => {
    if (trigger.dataset.boundLightbox === 'true') return;
    trigger.dataset.boundLightbox = 'true';

    trigger.addEventListener('click', () => {
      const raw = trigger.dataset.images || '';
      const lista = raw
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean);
      const startIndex = parseInt(trigger.dataset.index || '0', 10) || 0;
      if (lista.length > 0 && openLightboxFn) {
        openLightboxFn(trigger.dataset.title || 'Projeto', lista, startIndex);
      }
    });
  });
}

function initPdfModal() {
  const modal = document.getElementById('pdf-modal');
  const iframe = document.getElementById('pdf-iframe');
  const titleEl = document.getElementById('pdf-modal-title');
  const tabsEl = document.getElementById('pdf-volume-tabs');
  const extLink = document.getElementById('pdf-external-link');
  const closeBtn = document.getElementById('pdf-modal-close');

  if (!modal || !iframe) return;

  function selecionarVolume(url) {
    iframe.src = url;
    if (extLink) extLink.href = url;
  }

  openPdfFn = function (titulo, volumes) {
    if (titleEl) titleEl.textContent = titulo;
    if (tabsEl) {
      tabsEl.innerHTML = '';
      if (volumes.length > 1) {
        volumes.forEach((vol, i) => {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `pdf-volume-btn${i === 0 ? ' is-active' : ''}`;
          btn.textContent = vol.nome;
          btn.addEventListener('click', () => {
            tabsEl.querySelectorAll('.pdf-volume-btn').forEach((b) => b.classList.remove('is-active'));
            btn.classList.add('is-active');
            selecionarVolume(vol.url);
          });
          tabsEl.appendChild(btn);
        });
      }
    }

    selecionarVolume(volumes[0].url);
    modal.classList.add('is-open');
    modal.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  };

  function fecharPdf() {
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
    iframe.src = 'about:blank';
    document.body.style.overflow = '';
  }

  closeBtn?.addEventListener('click', fecharPdf);
  modal.addEventListener('click', (e) => {
    if (e.target === modal) fecharPdf();
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && modal.classList.contains('is-open')) {
      fecharPdf();
    }
  });

  bindPdfTriggers();
}

function bindPdfTriggers() {
  document.querySelectorAll('.js-open-pdf').forEach((trigger) => {
    if (trigger.dataset.boundPdf === 'true') return;
    trigger.dataset.boundPdf = 'true';

    trigger.addEventListener('click', () => {
      const raw = trigger.dataset.pdfs || '';
      const volumes = raw
        .split(',')
        .map((item) => {
          const [nome, url] = item.split('|').map((s) => s.trim());
          return url ? { nome: nome || 'PDF', url } : null;
        })
        .filter(Boolean);

      if (volumes.length > 0 && openPdfFn) {
        openPdfFn(trigger.dataset.title || 'Publicação PDF', volumes);
      }
    });
  });
}

/* ==========================================================================
   6. REVISTA NAVA — TABLET DE BISCUIT + PÁGINAS LIMPAS SEM ETIQUETAS
   ========================================================================== */
function initNavaSectionAndShowcase() {
  const edicoes = window.NAVA_SHOWCASE;
  if (!Array.isArray(edicoes) || edicoes.length === 0) return;

  const slideshowEl = document.getElementById('nava-covers-slideshow');
  const tabletEl = document.getElementById('nava-exhibition-tablet');
  const labelEl = document.getElementById('nava-current-cover-label');
  const dotsEl = document.getElementById('nava-slideshow-dots');
  const inlineTabs = document.getElementById('nava-inline-tabs');
  const inlineMarquee = document.getElementById('nava-inline-marquee');

  const modal = document.getElementById('nava-showcase-modal');
  const closeBtn = document.getElementById('nava-modal-close');
  const tabsContainer = document.getElementById('nava-editions-tabs');
  const viewport = document.getElementById('nava-marquee-viewport');
  const openBtn = document.getElementById('btn-open-nava-showcase');

  const capas = edicoes.map((ed) => ({
    img: ed.capa,
    titulo: ed.titulo,
  }));

  if (slideshowEl && capas.length > 0) {
    slideshowEl.innerHTML = capas
      .map(
        (c, i) =>
          `<img src="${c.img}" alt="${c.titulo}" class="${i === 0 ? 'is-active' : ''}" />`
      )
      .join('');

    if (dotsEl) {
      dotsEl.innerHTML = capas
        .map(
          (_, i) =>
            `<button type="button" class="exhibition-dot${i === 0 ? ' is-active' : ''}" data-slide="${i}" aria-label="Ver capa ${i + 1}"></button>`
        )
        .join('');
    }

    let capaAtual = 0;
    const imgs = slideshowEl.querySelectorAll('img');
    const dots = dotsEl ? dotsEl.querySelectorAll('.exhibition-dot') : [];

    function mostrarCapa(novoIndice) {
      imgs[capaAtual]?.classList.remove('is-active');
      dots[capaAtual]?.classList.remove('is-active');
      capaAtual = novoIndice % capas.length;
      imgs[capaAtual]?.classList.add('is-active');
      dots[capaAtual]?.classList.add('is-active');
      if (labelEl) labelEl.textContent = capas[capaAtual].titulo;
    }

    if (labelEl) labelEl.textContent = capas[0].titulo;

    if (capas.length > 1) {
      setInterval(() => mostrarCapa(capaAtual + 1), 3200);
    }

    dots.forEach((dot) => {
      dot.addEventListener('click', (e) => {
        e.stopPropagation();
        mostrarCapa(parseInt(dot.dataset.slide || '0', 10));
      });
    });
  }

  const todasPaginas = edicoes.flatMap((ed) =>
    ed.paginas.map((p) => ({
      ...p,
      rotulo: `${ed.titulo} — ${p.rotulo}`,
    }))
  );

  function montarColunasAnimadas(targetEl, paginas) {
    if (!targetEl) return;
    targetEl.innerHTML = '';
    const colunas = [[], [], []];
    paginas.forEach((pag, idx) => colunas[idx % 3].push(pag));

    colunas.forEach((listaColuna, colIdx) => {
      if (listaColuna.length === 0) return;
      const colEl = document.createElement('div');
      colEl.className = `nava-marquee-col${colIdx === 1 ? ' is-reverse' : ''}`;

      const trackEl = document.createElement('div');
      trackEl.className = 'nava-marquee-track';
      trackEl.style.setProperty('--scroll-duration', `${34 + colIdx * 6}s`);

      const itensLoop = [...listaColuna, ...listaColuna];
      trackEl.innerHTML = itensLoop
        .map(
          (p) => `
          <a
            href="${p.pdfUrl}"
            target="_blank"
            rel="noopener noreferrer"
            class="nava-page-item"
            title="${p.rotulo} (Clique para abrir o PDF)"
          >
            <img src="${p.img}" alt="${p.rotulo}" loading="lazy" />
          </a>
        `
        )
        .join('');

      colEl.appendChild(trackEl);
      targetEl.appendChild(colEl);
    });
  }

  if (inlineTabs && inlineMarquee) {
    const opcoes = [
      { label: 'Todas', paginas: todasPaginas },
      ...edicoes.map((ed) => ({ label: ed.titulo, paginas: ed.paginas })),
    ];

    inlineTabs.innerHTML = '';
    opcoes.forEach((op, i) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `pdf-volume-btn${i === 0 ? ' is-active' : ''}`;
      btn.textContent = op.label;
      btn.addEventListener('click', () => {
        inlineTabs.querySelectorAll('.pdf-volume-btn').forEach((b) => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        montarColunasAnimadas(inlineMarquee, op.paginas);
      });
      inlineTabs.appendChild(btn);
    });

    montarColunasAnimadas(inlineMarquee, todasPaginas);
  }

  function abrirVitrine(indiceInicial = 0) {
    if (!modal || !tabsContainer) return;
    tabsContainer.innerHTML = '';

    const abas = [
      { label: 'Todas as edições', paginas: todasPaginas },
      ...edicoes.map((ed) => ({ label: ed.titulo, paginas: ed.paginas })),
    ];

    abas.forEach((aba, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `pdf-volume-btn${idx === indiceInicial ? ' is-active' : ''}`;
      btn.textContent = aba.label;
      btn.addEventListener('click', () => {
        tabsContainer.querySelectorAll('.pdf-volume-btn').forEach((b) => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        montarColunasAnimadas(viewport, aba.paginas);
      });
      tabsContainer.appendChild(btn);
    });

    montarColunasAnimadas(viewport, abas[indiceInicial].paginas);
    modal.classList.add('is-open');
    modal.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  }

  function fecharVitrine() {
    if (!modal) return;
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  tabletEl?.addEventListener('click', () => abrirVitrine(0));
  tabletEl?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      abrirVitrine(0);
    }
  });
  openBtn?.addEventListener('click', () => abrirVitrine(0));
  closeBtn?.addEventListener('click', fecharVitrine);
  modal?.addEventListener('click', (e) => {
    if (e.target === modal) fecharVitrine();
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && modal?.classList.contains('is-open')) {
      fecharVitrine();
    }
  });
}

/* ==========================================================================
   7. RENDERIZADOR DE PROJETOS REAIS (LIMPO & PROPORCIONAL)
   ========================================================================== */
function initTrabalhosGalleries() {
  const data = window.TRABALHOS_PORTFOLIO;
  if (!data) return;

  // 03. Diagramação & Guias Corporativos (capas limpas sem etiquetas)
  const diagEl = document.getElementById('diagramacao-gallery');
  if (diagEl && Array.isArray(data.diagramacao)) {
    diagEl.innerHTML = data.diagramacao
      .map(
        (item) => `
        <figure
          class="editorial-sheet-piece js-open-pdf"
          role="button"
          tabindex="0"
          title="${item.titulo} — Clique para ler o PDF"
          data-title="${item.titulo}"
          data-pdfs="${item.titulo}|${item.pdf}"
        >
          <div class="editorial-sheet-visual">
            <img src="${item.src}" alt="${item.titulo}" loading="lazy" />
          </div>
        </figure>
      `
      )
      .join('');
  }

  // 04. Go Mídia
  const medalsEl = document.getElementById('go-medallions');
  if (medalsEl && data.goMidia?.medalhoes) {
    medalsEl.innerHTML = data.goMidia.medalhoes
      .map(
        (src, i) =>
          `<div class="go-medallion"><img src="${src}" alt="Detalhe Go Mídia 0${i + 1}" loading="lazy" /></div>`
      )
      .join('');
  }

  const goSpreadEl = document.getElementById('go-midia-spread');
  if (goSpreadEl && data.goMidia) {
    const todasGoUrls = [
      ...data.goMidia.pecas.map((p) => p.src),
      ...(data.goMidia.extrasLightbox || []),
    ].join(',');

    const pecasHTML = data.goMidia.pecas
      .map(
        (p, idx) => `
        <div
          class="go-piece-card js-open-stack"
          role="button"
          tabindex="0"
          title="${p.titulo}"
          data-title="Go Mídia — Campanhas & Outdoors"
          data-images="${todasGoUrls}"
          data-index="${idx}"
        >
          <img src="${p.src}" alt="${p.titulo}" loading="lazy" />
        </div>
      `
      )
      .join('');

    const bannersUrls = data.goMidia.bannersVerticais.map((b) => b.src).join(',');
    const bannersHTML = data.goMidia.bannersVerticais
      .map(
        (b, idx) => `
        <div
          class="go-story-pill js-open-stack"
          role="button"
          tabindex="0"
          title="${b.titulo}"
          data-title="Go Mídia — Banners CIPAMIN 2027"
          data-images="${bannersUrls}"
          data-index="${idx}"
        >
          <img src="${b.src}" alt="${b.titulo}" loading="lazy" />
        </div>
      `
      )
      .join('');

    goSpreadEl.innerHTML = `
      <div class="go-stagger-pieces">${pecasHTML}</div>
      <div class="go-stories-column">${bannersHTML}</div>
    `;
  }

  // 05. Social Media (sem etiquetas coladas em cima das imagens)
  const socialTabsEl = document.getElementById('social-client-tabs');
  const socialStageEl = document.getElementById('social-media-stage');

  function renderizarClienteSocial(cliente) {
    if (!socialStageEl || !cliente) return;

    const gridUrls = cliente.perfilGrid.join(',');
    const gridHTML = cliente.perfilGrid
      .map(
        (src, i) => `
        <img
          src="${src}"
          alt="${cliente.nome} Post 0${i + 1}"
          class="js-open-stack"
          data-title="${cliente.nome} — Feed"
          data-images="${gridUrls}"
          data-index="${i}"
          loading="lazy"
        />
      `
      )
      .join('');

    const c1Urls = cliente.carrosselPrincipal.join(',');
    const c2Urls = cliente.carrosselSecundario.join(',');

    socialStageEl.innerHTML = `
      <div class="editorial-phone-wrap">
        <div class="silver-phone-chassis">
          <div class="silver-phone-bezel">
            <div class="silver-phone-island" aria-hidden="true"></div>
            <div class="silver-phone-screen">
              <div class="ig-top-bar"><span>← ${cliente.handle}</span><span>•••</span></div>
              <div class="ig-profile-summary">
                <div class="ig-avatar-ring"><img src="${cliente.avatar}" alt="${cliente.nome}" /></div>
                <div class="ig-stats">
                  <div><strong>${cliente.postsCount}</strong><span>posts</span></div>
                  <div><strong>${cliente.seriesCount}</strong><span>séries</span></div>
                  <div><strong>2026</strong><span>edição</span></div>
                </div>
              </div>
              <div class="ig-mini-grid">${gridHTML}</div>
            </div>
          </div>
        </div>
      </div>

      <div class="editorial-phone-wrap">
        <div class="silver-phone-chassis">
          <div class="silver-phone-bezel">
            <div class="silver-phone-island" aria-hidden="true"></div>
            <div class="silver-phone-screen">
              <div class="ig-top-bar"><span>Instagram</span><span>↗</span></div>
              <div
                class="ig-post-showcase js-open-stack"
                role="button"
                tabindex="0"
                title="Clique para abrir o carrossel (${cliente.carrosselPrincipal.length} lâminas)"
                data-title="${cliente.nome} — Carrossel (${cliente.carrosselPrincipal.length} lâminas)"
                data-images="${c1Urls}"
                data-index="0"
              >
                <img src="${cliente.carrosselPrincipal[0]}" alt="${cliente.nome} destaque" loading="lazy" />
              </div>
              <div class="ig-post-footer">
                <div class="ig-icons-row"><span>♡ &nbsp; 💬 &nbsp; ➢</span><span>🔖</span></div>
                <p><strong>${cliente.handle}</strong> ${cliente.bio}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="editorial-phone-wrap">
        <div class="silver-phone-chassis">
          <div class="silver-phone-bezel">
            <div class="silver-phone-island" aria-hidden="true"></div>
            <div class="silver-phone-screen">
              <div class="ig-top-bar"><span>← ${cliente.handle}</span><span>•••</span></div>
              <div
                class="ig-post-showcase js-open-stack"
                role="button"
                tabindex="0"
                title="Clique para abrir a série (${cliente.carrosselSecundario.length} lâminas)"
                data-title="${cliente.nome} — Série Visual (${cliente.carrosselSecundario.length} lâminas)"
                data-images="${c2Urls}"
                data-index="0"
              >
                <img src="${cliente.carrosselSecundario[0]}" alt="${cliente.nome} série" loading="lazy" />
              </div>
              <div class="ig-post-footer">
                <div class="ig-icons-row"><span>♡ &nbsp; 💬 &nbsp; ➢</span><span>🔖</span></div>
                <p><strong>${cliente.handle}</strong> Toque na imagem para navegar por toda a sequência.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    `;

    bindLightboxTriggers();
  }

  if (socialTabsEl && Array.isArray(data.socialMediaClientes)) {
    socialTabsEl.innerHTML = '';
    data.socialMediaClientes.forEach((cli, i) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `pdf-volume-btn${i === 0 ? ' is-active' : ''}`;
      btn.textContent = cli.nome;
      btn.addEventListener('click', () => {
        socialTabsEl.querySelectorAll('.pdf-volume-btn').forEach((b) => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        renderizarClienteSocial(cli);
      });
      socialTabsEl.appendChild(btn);
    });

    renderizarClienteSocial(data.socialMediaClientes[0]);
  }

  // 06. Eventos & Ambientação — Bento proporcional (Painel vertical à esquerda + 2 horizontais à direita)
  const evEl = document.getElementById('identidade-gallery');
  const btnEv = document.getElementById('btn-open-identidade');
  if (evEl && data.eventos && Array.isArray(data.eventos.destaques)) {
    const todasEventosUrls = data.eventos.todasPecas.join(',');
    // Reordena para colocar a foto vertical (index 1: Painel 12 Telas) na coluna alta da esquerda
    const ordemBento = [
      { item: data.eventos.destaques[1], originalIdx: 1, tall: true },
      { item: data.eventos.destaques[0], originalIdx: 0, tall: false },
      { item: data.eventos.destaques[2], originalIdx: 2, tall: false },
    ].filter((entry) => entry.item);

    evEl.innerHTML = ordemBento
      .map(
        ({ item, originalIdx, tall }) => `
        <figure
          class="event-bento-card${tall ? ' is-tall' : ''} js-open-stack"
          role="button"
          tabindex="0"
          title="${item.titulo}"
          data-title="Interfreight 30 Anos — Projeto Completo"
          data-images="${todasEventosUrls}"
          data-index="${originalIdx}"
        >
          <img src="${item.src}" alt="${item.titulo}" loading="lazy" />
        </figure>
      `
      )
      .join('');

    if (btnEv) {
      btnEv.classList.add('js-open-stack');
      btnEv.dataset.title = 'Interfreight 30 Anos — Projeto Completo';
      btnEv.dataset.images = todasEventosUrls;
    }
  }

  // 08. Acervo Editorial PDF (capas limpas sem etiquetas)
  const acadEl = document.getElementById('academicos-gallery');
  if (acadEl && Array.isArray(data.cartilhasSaude)) {
    acadEl.innerHTML = data.cartilhasSaude
      .map(
        (item) => `
        <figure
          class="editorial-sheet-piece js-open-pdf"
          role="button"
          tabindex="0"
          title="${item.titulo} — Clique para ler o PDF"
          data-title="${item.titulo}"
          data-pdfs="${item.titulo}|${item.pdf}"
        >
          <div class="editorial-sheet-visual">
            <img src="${item.src}" alt="${item.titulo}" loading="lazy" />
          </div>
        </figure>
      `
      )
      .join('');
  }

  bindLightboxTriggers();
  bindPdfTriggers();
}