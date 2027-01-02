(() => {
  "use strict";

  const TOKEN = window.__UNITY_TOKEN__ || "";
  const CLIENT_ID = (window.crypto && typeof window.crypto.randomUUID === "function")
    ? window.crypto.randomUUID()
    : `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
  let isShuttingDown = false;
  let heartbeatTimer = null;
  const I18N_BUNDLE = window.__UNITY_I18N__ || { LANGUAGES: [], UI: {}, PRESET_L10N: {}, ACCENT_L10N: {} };
  const LANGUAGES = I18N_BUNDLE.LANGUAGES || [];
  const UI_STRINGS = I18N_BUNDLE.UI || {};
  const PRESET_L10N = I18N_BUNDLE.PRESET_L10N || {};
  const ACCENT_L10N = I18N_BUNDLE.ACCENT_L10N || {};

  let appState = null;
  let lang = "en";
  let previewMaximized = false;
  let selectedPresetId = "";
  let activeJobId = null;
  let activeJobOffset = 0;
  let lastRunAction = "";

  const settings = {
    themeBase: "ambiance",
    variant: "dark",
    style: "flat",
    buttonStyle: "modern",
    buttonPosition: "auto",
    noButtonAccent: false,
    accent: "default",
    menuMode: "unity-lim",
    globalMenuVisibility: "maximized",
    limVisibility: "always",
    hideLimMaximized: true,
    limHamburger: false,
    limOverflowMode: "full",
    limOverflowIcon: "ellipsis",
    limOverflowHover: true,
    layout: "keep",
    dockSize: 52,
    unityMaximized: true,
    fullTopbarPreset: false,
    unityWorkspaces: true,
    lim: true,
    rebuildDecoration: false,
    noSystemLim: false,
    harmonizeGtk: true,
    menuDensity: "comfortable",
    toolbarArrows: "subtle",
    fontMode: "ubuntu",
    fontSize: 10,
    fontWeight: "regular",
    launchAnimation: "keep",
    firefoxMode: "keep",
    chromiumMode: "keep",
    installDeps: false,
    buildGtkAppmenu: false,
    installHumanity: false,
  };

  const $ = (id) => document.getElementById(id);

  function t(key) {
    return (UI_STRINGS[lang] && UI_STRINGS[lang][key])
      || (UI_STRINGS.en && UI_STRINGS.en[key])
      || key;
  }

  function initLanguageDropdown() {
    const sel = $("langSelect");
    if (!sel) return;
    sel.innerHTML = "";
    for (const item of LANGUAGES) {
      const opt = document.createElement("option");
      opt.value = item.code;
      opt.textContent = item.label;
      sel.appendChild(opt);
    }
    sel.addEventListener("change", (e) => {
      lang = e.target.value;
      try { localStorage.setItem("unityAmbianceLang", lang); } catch (_) {}
      applyTranslations();
    });
  }

  async function api(path, method = "GET", body = null) {
    const opts = {
      method,
      headers: { "X-Unity-Token": TOKEN },
    };
    if (body !== null) {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(body);
    }
    const res = await fetch(path, opts);
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || `HTTP ${res.status}`);
    }
    return data;
  }

  function accentHex(accentId, baseOverride = null) {
    const base = baseOverride || settings.themeBase;
    if (!accentId || accentId === "default") return base === "breeze" ? "#3daee9" : "#e95420";
    if (accentId === "orange" || accentId === "ubuntu") return "#dd4814";
    if (accentId === "breeze") return "#3daee9";
    if (accentId.startsWith("#") && accentId.length === 7) return accentId;
    const found = (appState?.accents || []).find((a) => a.id === accentId);
    return found ? found.hex : (base === "breeze" ? "#3daee9" : "#e95420");
  }

  function presetText(p) {
    if (lang === "ru") return [p.badge_ru, p.name_ru, p.desc_ru];
    if (lang === "en") return [p.badge_en, p.name_en, p.desc_en];
    const loc = PRESET_L10N[lang] && PRESET_L10N[lang][p.id];
    if (loc) return loc;
    return [p.badge_en, p.name_en, p.desc_en];
  }

  function accentLabel(a) {
    if (lang === "ru") return a.name_ru;
    if (lang === "en") return a.name_en;
    const loc = ACCENT_L10N[lang] && ACCENT_L10N[lang][a.id];
    return loc || a.name_en;
  }

  function applyTranslations() {
    document.documentElement.lang = lang;
    const sel = $("langSelect");
    if (sel && sel.value !== lang) sel.value = lang;
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      el.textContent = t(el.dataset.i18n);
    });
    if (appState) {
      renderBadges();
      renderPresets();
      renderAccents();
      renderStatus();
      renderBackups();
      renderPreview();
    }
  }

  function smartActionMode() {
    if (!appState || !appState.installed || appState.setupHealth !== "ready") return "install";
    if (settings.layout && settings.layout !== "keep") return "install";
    const curDeco = String(appState?.status?.decorationLibrary || "");
    if (settings.lim && ["both", "unity-lim", "lim"].includes(settings.menuMode) && !curDeco.startsWith("org.ambiance.unity.")) {
      return "install";
    }
    if (settings.installDeps || settings.rebuildDecoration || settings.buildGtkAppmenu || settings.installHumanity) return "install";
    return "configure";
  }

  function renderBadges() {
    const d = appState.distro || {};
    $("distroBadge").textContent = d.pretty || "Linux";
    const ib = $("installBadge");
    const isReady = appState.setupHealth === "ready";
    if (appState.installed) {
      ib.textContent = t("installed");
      ib.className = "pill pill-ok";
    } else {
      ib.textContent = t("notInstalled");
      ib.className = "pill pill-warn";
    }
    const navSetup = $("navSetup");
    if (navSetup) {
      navSetup.classList.toggle("setup-ready", isReady);
      navSetup.classList.toggle("setup-needed", !isReady);
    }
    const sbTitle = $("setupBannerTitle");
    const sbDesc = $("setupBannerDesc");
    if (sbTitle && sbDesc) {
      sbTitle.textContent = isReady ? t("setupReadyTitle") : t("setupNeededTitle");
      sbDesc.textContent = isReady ? t("setupReadyDesc") : t("setupNeededDesc");
    }
    const smartBtn = $("btnSmartApply");
    const mode = smartActionMode();
    if (smartBtn) {
      smartBtn.textContent = mode === "configure" ? t("btnApplyChanges") : t("btnInstallApply");
    }
    const yaruBtn = $("btnYaruNow");
    if (yaruBtn && appState.status) {
      yaruBtn.textContent = appState.status.yaruInstalled
        ? `${t("installed")} ✓`
        : t("installYaruNow");
    }
    const humBtn = $("btnHumanityNow");
    if (humBtn && appState.status) {
      humBtn.textContent = appState.status.humanityInstalled
        ? `${t("installed")} ✓`
        : t("installHumanityNow");
    }
    const brEl = $("backupRootPath");
    if (brEl && appState.backupRoot) {
      brEl.textContent = appState.backupRoot;
      brEl.title = appState.backupRoot;
    }
    renderVersionInfo();
  }

  function renderVersionInfo() {
    const vi = appState?.versionInfo;
    if (!vi) return;
    const vb = $("versionBadge");
    if (vb) {
      const sha = vi.repoCommit ? ` (${vi.repoCommit})` : "";
      vb.textContent = `v${vi.repoVersion || "1.5.4"}${sha}`;
    }
    const ub = $("updateBadge");
    const rem = vi.remote || {};
    if (ub) {
      if (rem.updateAvailable) {
        ub.textContent = `${t("updateBadgeRemote")}${rem.latestVersion ? ` v${rem.latestVersion}` : ""}`;
        ub.classList.remove("hidden");
      } else if (vi.needsDecorationRebuild) {
        ub.textContent = t("updateBadgeRebuild");
        ub.classList.remove("hidden");
      } else if (vi.upgradeAvailable) {
        ub.textContent = t("updateBadgeUpgrade");
        ub.classList.remove("hidden");
      } else {
        ub.classList.add("hidden");
      }
    }

    const vg = $("versionGrid");
    if (vg) {
      const instStr = vi.installed
        ? `v${vi.installedVersion || "?"}${vi.installedCommit ? ` (${vi.installedCommit})` : ""}`
        : t("notInstalled");
      const repoStr = `v${vi.repoVersion || "?"}${vi.repoCommit ? ` (${vi.repoCommit})` : ""}`;
      const abiStr = `Plasma ${vi.currentPlasmaVersion || "?"} / Qt ${vi.currentQtVersion || "?"}`;
      let ghStr = t("verNotChecked");
      let ghOk = true;
      if (rem.remoteStatus === "ok") {
        if (rem.updateAvailable) {
          ghStr = `${t("verRemoteNew")}: ${rem.latestVersion ? `v${rem.latestVersion}` : (rem.latestCommit || "")}`;
          ghOk = false;
        } else {
          ghStr = `${t("verUpToDate")}${rem.latestVersion ? ` (v${rem.latestVersion})` : (rem.latestCommit ? ` (${rem.latestCommit})` : "")}`;
          ghOk = true;
        }
      } else if (rem.remoteStatus === "offline") {
        ghStr = t("verOffline");
        ghOk = false;
      }
      const rows = [
        [t("verRepo"), repoStr, true],
        [t("verInstalled"), instStr, vi.installed && !vi.upgradeAvailable],
        [t("verAbi"), abiStr, !vi.needsDecorationRebuild],
        [t("verGithub"), ghStr, ghOk],
      ];
      vg.innerHTML = "";
      for (const [label, val, isOk] of rows) {
        const div = document.createElement("div");
        div.className = "status-item " + (isOk ? "ok" : "warn");
        const sp = document.createElement("span");
        sp.textContent = String(label ?? "");
        const stEl = document.createElement("strong");
        stEl.textContent = String(val ?? "");
        div.append(sp, stEl);
        vg.appendChild(div);
      }
    }

    const adv = $("versionAdvice");
    if (adv) {
      const lines = [];
      if (vi.needsDecorationRebuild) {
        lines.push(escapeHtml(t("verRebuildHint")));
      } else if (vi.upgradeAvailable) {
        lines.push(escapeHtml(t("verUpgradeHint")));
      }
      if (vi.needsKwinRelogin) {
        lines.push(escapeHtml(t("verReloginHint")));
      }
      if (rem.updateAvailable && rem.releaseUrl && /^https:\/\//.test(rem.releaseUrl)) {
        lines.push(`<a href="${escapeHtml(rem.releaseUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(t("verOpenRelease"))}</a>`);
      }
      if (lines.length) {
        adv.innerHTML = lines.join("<br/>");
        adv.classList.remove("hidden");
      } else {
        adv.innerHTML = "";
        adv.classList.add("hidden");
      }
    }
  }

  function applyThemeBase(nextBase) {
    settings.themeBase = nextBase === "breeze" ? "breeze" : "ambiance";
    if (settings.themeBase === "breeze") {
      if (settings.buttonStyle === "modern" || settings.buttonStyle === "unity7") {
        settings.buttonStyle = "breeze";
      }
    } else if (settings.buttonStyle === "breeze") {
      settings.buttonStyle = settings.style === "classic" ? "unity7" : "modern";
    }
    if (settings.accent === "orange" && settings.themeBase !== "breeze") {
      settings.accent = "default";
    }
    syncFormFromSettings();
    renderAccents();
  }

  function renderPresets() {
    const wfGrid = $("presetsWorkflowGrid");
    const visGrid = $("presetsVisualGrid");
    wfGrid.innerHTML = "";
    visGrid.innerHTML = "";
    const activeBase = settings.themeBase === "breeze" ? "breeze" : "ambiance";
    const btnAmb = $("baseSwitchAmbiance");
    const btnBrz = $("baseSwitchBreeze");
    if (btnAmb) btnAmb.classList.toggle("active", activeBase === "ambiance");
    if (btnBrz) btnBrz.classList.toggle("active", activeBase === "breeze");

    for (const p of appState.presets || []) {
      const isVisual = p.category === "visual";
      const s = p.settings;
      const pBase = isVisual ? (s.themeBase || "ambiance") : activeBase;
      if (isVisual && pBase !== activeBase) {
        continue;
      }
      const card = document.createElement("div");
      card.className = "preset-card " + (isVisual ? "cat-visual" : "cat-workflow") + (p.id === selectedPresetId ? " selected" : "");
      const effVariant = isVisual ? s.variant : settings.variant;
      const effAccent = isVisual ? s.accent : settings.accent;
      const effBtn = isVisual ? s.buttonStyle : settings.buttonStyle;
      const effNoAccent = isVisual ? s.noButtonAccent : settings.noButtonAccent;
      const ac = accentHex(effAccent, pBase);
      const closeDot = effNoAccent ? "#67655f" : (pBase === "breeze" && effBtn === "breeze" ? "#da4453" : ac);
      const bgDot = pBase === "breeze"
        ? ((effVariant === "light" || effVariant === "light-classic" || effVariant === "cream") ? "#eff0f1" : "#202326")
        : (effVariant === "cream" ? "#efece4" : ((effVariant === "light" || effVariant === "light-classic") ? "#f1eee8" : "#2f2e2b"));
      const [badge, name, desc] = presetText(p);
      const rawStyleTag = pBase === "breeze"
        ? (s.noButtonAccent ? "neutral" : "accented")
        : (s.noButtonAccent ? "neutral" : s.buttonStyle);
      const tags = isVisual
        ? [pBase === "breeze" ? "breeze" : "kvantum", s.variant, ...(pBase === "breeze" ? [] : [s.style]), rawStyleTag]
        : [s.menuMode, s.limHamburger ? "hamburger" : (s.layout === "keep" ? "keep panels" : s.layout)];
      card.innerHTML = `
        <div class="preset-top">
          <div class="preset-dots">
            <span style="background:${closeDot}"></span>
            <span style="background:${bgDot}"></span>
            <span style="background:${ac}"></span>
          </div>
          <span class="preset-badge">${badge}</span>
        </div>
        <h3>${name}</h3>
        <p>${desc}</p>
        <div class="preset-tags">
          ${tags.map((tg) => `<span class="preset-tag">${tg}</span>`).join("")}
        </div>
      `;
      card.addEventListener("click", () => {
        selectedPresetId = p.id;
        if (isVisual) {
          Object.assign(settings, p.settings);
        } else {
          const workflowKeys = [
            "menuMode", "globalMenuVisibility", "limVisibility",
            "hideLimMaximized", "limHamburger", "limOverflowMode", "limOverflowIcon", "limOverflowHover",
            "layout", "dockSize", "buttonPosition", "noButtonAccent", "unityMaximized", "unityWorkspaces", "lim", "harmonizeGtk",
          ];
          for (const k of workflowKeys) {
            if (k in p.settings) settings[k] = p.settings[k];
          }
        }
        syncFormFromSettings();
        renderBadges();
        renderPresets();
        renderAccents();
        renderPreview();
        updateCliPreview();
      });
      (isVisual ? visGrid : wfGrid).appendChild(card);
    }
  }

  function renderAccents() {
    const box = $("accentSwatches");
    box.innerHTML = "";
    for (const a of appState.accents || []) {
      if (a.id === "orange" && settings.themeBase !== "breeze") continue;
      const dotHex = a.id === "default" ? accentHex("default") : a.hex;
      const label = a.id === "default" && settings.themeBase === "breeze" ? t("accentBreezeDefault") : accentLabel(a);
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "swatch-btn" + (settings.accent === a.id ? " active" : "");
      btn.innerHTML = `<span class="swatch-dot" style="background:${dotHex}"></span><span>${label}</span>`;
      btn.addEventListener("click", () => {
        settings.accent = a.id;
        selectedPresetId = "";
        $("optAccentPicker").value = dotHex;
        $("optCustomAccent").value = dotHex;
        renderAccents();
        renderPresets();
        renderPreview();
        updateCliPreview();
      });
      box.appendChild(btn);
    }
    const hex = accentHex(settings.accent);
    $("optAccentPicker").value = hex;
    $("optCustomAccent").value = hex;
  }

  function escapeHtml(s) {
    return String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function renderStatus() {
    const st = appState.status || {};
    const rows = [
      [t("stColorScheme"), st.colorScheme, true],
      [t("stPlasmaTheme"), st.plasmaTheme, true],
      [t("stKwinDeco"), st.decorationLibrary, st.decorationLibrary?.includes("ambiance")],
      [t("stLimPlugin"), st.limPluginInstalled ? "OK" : "—", st.limPluginInstalled],
      [t("stGmPlugin"), st.globalMenuPluginInstalled ? "OK" : "—", st.globalMenuPluginInstalled],
      [t("stTopMenu"), st.hasUnityGlobalMenu ? "Unity Global Menu" : (st.hasKdeAppmenu ? "KDE AppMenu" : "—"), st.hasUnityGlobalMenu || st.hasKdeAppmenu],
      [t("stGtkCss"), `${st.gtk3Active ? "GTK3" : "—"} / ${st.gtk4Active ? "GTK4" : "—"}`, st.gtk3Active && st.gtk4Active],
      [t("stWorkspaces"), st.workspaces2x2 ? "4 (2×2)" : "—", st.workspaces2x2],
      [t("stBrowsers"), `FF: ${st.firefoxMode || "keep"} · CR: ${st.chromiumMode || "keep"}`, (st.firefoxMode && st.firefoxMode !== "keep") || (st.chromiumMode && st.chromiumMode !== "keep")],
      [t("stYaru"), st.yaruInstalled ? "OK" : t("optionalBadge"), st.yaruInstalled],
      [t("stHumanity"), st.humanityInstalled ? "OK" : t("optionalBadge"), st.humanityInstalled],
      [t("stTrayTweak"), st.trayIconsEnabled ? `${st.trayIconsMode || "padding"} · ${st.trayPaddingPx ?? 3} px` : t("optionalBadge"), Boolean(st.trayIconsEnabled)],
      [t("stLocalSend"), st.localSendPurposeInstalled ? `${st.localSendScope || "user"}` : t("optionalBadge"), Boolean(st.localSendPurposeInstalled)],
    ];
    if ($("optTrayIconsMode") && st.trayIconsMode) {
      $("optTrayIconsMode").value = st.trayIconsMode;
    }
    if ($("optTrayPadding") && st.trayPaddingPx !== undefined && st.trayPaddingPx !== null) {
      $("optTrayPadding").value = String(st.trayPaddingPx);
    }
    if ($("optLocalSendScope") && (st.localSendScope === "user" || st.localSendScope === "system")) {
      $("optLocalSendScope").value = st.localSendScope;
    }
    if ($("localSendStatusLine")) {
      const pTxt = `${t("lsPluginLabel")}: ${st.localSendPurposeInstalled ? st.localSendScope : "—"}`;
      const bTxt = `${t("lsAppLabel")}: ${st.localSendBinary || t("lsNotDetected")}`;
      const dTxt = st.localSendBuildReady ? t("lsBuildReady") : t("lsBuildMissing");
      $("localSendStatusLine").textContent = `${pTxt}  •  ${bTxt}  •  ${dTxt}`;
    }
    const grid = $("statusGrid");
    grid.innerHTML = "";
    for (const [label, val, isOk] of rows) {
      const div = document.createElement("div");
      div.className = "status-item " + (isOk ? "ok" : "warn");
      const sp = document.createElement("span");
      sp.textContent = String(label ?? "");
      const stEl = document.createElement("strong");
      stEl.textContent = String(val ?? "");
      div.append(sp, stEl);
      grid.appendChild(div);
    }
    const setupGrid = $("setupComponentsGrid");
    if (setupGrid) {
      const coreRows = [
        [t("installed"), appState.installed ? "OK" : t("notInstalled"), !!appState.installed],
        [t("stLimPlugin"), st.limPluginInstalled ? "OK" : "—", !!st.limPluginInstalled],
        [t("stGmPlugin"), st.globalMenuPluginInstalled ? "OK" : "—", !!st.globalMenuPluginInstalled],
        [t("stGtkCss"), `${st.gtk3Active ? "GTK3" : "—"} / ${st.gtk4Active ? "GTK4" : "—"}`, !!(st.gtk3Active && st.gtk4Active)],
        [t("stYaru"), st.yaruInstalled ? "OK" : t("optionalBadge"), !!st.yaruInstalled],
        [t("stHumanity"), st.humanityInstalled ? "OK" : t("optionalBadge"), !!st.humanityInstalled],
      ];
      setupGrid.innerHTML = "";
      for (const [label, val, isOk] of coreRows) {
        const div = document.createElement("div");
        div.className = "status-item " + (isOk ? "ok" : "warn");
        const sp = document.createElement("span");
        sp.textContent = String(label ?? "");
        const stEl = document.createElement("strong");
        stEl.textContent = String(val ?? "");
        div.append(sp, stEl);
        setupGrid.appendChild(div);
      }
    }
  }

  function renderBackups() {
    const list = $("backupsList");
    list.innerHTML = "";
    const backups = appState.backups || [];
    if (!backups.length) {
      const p = document.createElement("p");
      p.className = "hint";
      p.textContent = t("noBackups");
      list.appendChild(p);
      return;
    }
    for (const b of backups) {
      const fullPath = appState.backupRoot ? `${appState.backupRoot}/${b.name}` : b.name;
      const isProtected = Boolean(b.protected);
      const badgeHtml = isProtected
        ? `<span class="backup-badge" title="${escapeHtml(t("protectedBackupHint"))}">${escapeHtml(t("protectedBackupBadge"))}</span>`
        : "";
      const delTitle = isProtected ? t("protectedBackupHint") : t("deleteBackupBtn");
      const row = document.createElement("div");
      row.className = "backup-row";
      row.innerHTML = `
        <div class="backup-meta">
          <strong>${escapeHtml(b.name)}${badgeHtml}</strong>
          <span class="backup-sub">${escapeHtml(b.action)} • ${escapeHtml(b.entries)} ${escapeHtml(t("filesLabel"))}</span>
        </div>
        <div class="inline-actions">
          <button class="btn btn-ghost btn-xs" data-act="copy">${escapeHtml(t("copyPathShort"))}</button>
          <button class="btn btn-ghost btn-xs" data-act="dry">${escapeHtml(t("previewRestore"))}</button>
          <button class="btn btn-secondary btn-xs" data-act="run">${escapeHtml(t("restoreNow"))}</button>
          <button class="btn btn-danger-ghost btn-xs" data-act="delete" ${isProtected ? "disabled" : ""} title="${escapeHtml(delTitle)}">${escapeHtml(t("deleteBackupBtn"))}</button>
        </div>
      `;
      row.querySelector('[data-act="copy"]').addEventListener("click", async (ev) => {
        try {
          await navigator.clipboard.writeText(fullPath);
          const btn = ev.currentTarget;
          const old = btn.textContent;
          btn.textContent = t("copied");
          setTimeout(() => { btn.textContent = old; }, 1200);
        } catch (_) {}
      });
      row.querySelector('[data-act="dry"]').addEventListener("click", () => {
        runAction("restore", { backupName: b.name, dryRun: true });
      });
      row.querySelector('[data-act="run"]').addEventListener("click", () => {
        if (confirm(`${t("confirmRestore")} ${b.name}?`)) {
          runAction("restore", { backupName: b.name, dryRun: false });
        }
      });
      row.querySelector('[data-act="delete"]').addEventListener("click", async () => {
        if (isProtected) return;
        if (!confirm(`${t("confirmDeleteBackup")} ${b.name} (${b.entries} ${t("filesLabel")})?`)) return;
        try {
          const res = await api("/api/backup/delete", "POST", { backupName: b.name });
          if (res && res.state) {
            appState = res.state;
            renderBackups();
            renderBadges();
            renderStatus();
          }
        } catch (err) {
          openConsole();
          $("consoleOutput").textContent += `Delete backup failed: ${err.message}\n`;
        }
      });
      list.appendChild(row);
    }
  }

  function makeButtonsHtml(isMaximized = false, isRight = false) {
    if (settings.buttonStyle === "breeze") {
      const closeCls = settings.noButtonAccent ? "breeze neutral" : "breeze close";
      const svgClose = '<svg viewBox="0 0 12 12" width="10" height="10" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"><path d="M3.2 3.2L8.8 8.8M8.8 3.2L3.2 8.8"/></svg>';
      const svgMin = '<svg viewBox="0 0 12 12" width="10" height="10" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M2.6 4.4L6 7.8L9.4 4.4"/></svg>';
      const svgMax = isMaximized
        ? '<svg viewBox="0 0 12 12" width="10" height="10" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linejoin="round"><polygon points="6,2.4 9.6,6 6,9.6 2.4,6"/></svg>'
        : '<svg viewBox="0 0 12 12" width="10" height="10" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M2.6 7.6L6 4.2L9.4 7.6"/></svg>';
      if (isRight) {
        return `
          <span class="pv-btn-dot breeze">${svgMin}</span>
          <span class="pv-btn-dot breeze">${svgMax}</span>
          <span class="pv-btn-dot ${closeCls}">${svgClose}</span>
        `;
      }
      return `
        <span class="pv-btn-dot ${closeCls}">${svgClose}</span>
        <span class="pv-btn-dot breeze">${svgMin}</span>
        <span class="pv-btn-dot breeze">${svgMax}</span>
      `;
    }
    const clsExtra = settings.buttonStyle === "unity7" ? " unity7" : "";
    const closeCls = settings.noButtonAccent ? "neutral" : "close";
    if (isRight) {
      return `
        <span class="pv-btn-dot${clsExtra}">−</span>
        <span class="pv-btn-dot${clsExtra}">□</span>
        <span class="pv-btn-dot ${closeCls}${clsExtra}">×</span>
      `;
    }
    return `
      <span class="pv-btn-dot ${closeCls}${clsExtra}">×</span>
      <span class="pv-btn-dot${clsExtra}">−</span>
      <span class="pv-btn-dot${clsExtra}">□</span>
    `;
  }

  function effectiveButtonPosition() {
    if (settings.buttonPosition === "left" || settings.buttonPosition === "right") {
      return settings.buttonPosition;
    }
    return (settings.layout === "ubuntu-modern" || settings.layout === "ambiance-modern") ? "right" : "left";
  }

  function renderPreview() {
    const isBreeze = settings.themeBase === "breeze";
    const isUbuntu = settings.layout === "ubuntu-modern";
    const isBottom = settings.layout === "ambiance-modern";
    const btnPos = effectiveButtonPosition();
    const isRightBtns = btnPos === "right";
    const hex = accentHex(settings.accent);
    document.documentElement.style.setProperty("--accent", hex);

    const stage = $("desktopStage");
    stage.classList.toggle("breeze", isBreeze);
    stage.classList.toggle("breeze-light-shell", isBreeze && (settings.variant === "light" || settings.variant === "cream"));
    stage.classList.toggle("light-wall", settings.variant === "light" || settings.variant === "light-classic" || settings.variant === "cream");
    stage.classList.toggle("bottom-layout", isBottom);
    stage.classList.toggle("ubuntu-layout", isUbuntu);

    const dock = $("pvDock");
    dock.classList.toggle("classic", !isBreeze && settings.style === "classic");
    const dockPx = Math.max(40, Math.min(64, Number(settings.dockSize) || (isUbuntu ? 56 : 52)));
    stage.style.setProperty("--pv-dock-w", `${dockPx}px`);
    $("pvDockDashTop")?.classList.toggle("hidden", isUbuntu);
    $("pvDockShowApps")?.classList.toggle("hidden", !isUbuntu);
    $("pvExpoTile").classList.toggle("hidden", !settings.unityWorkspaces || isUbuntu);
    $("pvActivitiesPill")?.classList.toggle("hidden", !isUbuntu);
    $("pvCenterClock")?.classList.toggle("hidden", !isUbuntu);
    $("pvRightSpacer")?.classList.toggle("hidden", !isUbuntu);
    $("pvRightClock")?.classList.toggle("hidden", isUbuntu);
    $("pvTopTitle")?.classList.toggle("hidden", isUbuntu && !settings.unityMaximized);

    const win = $("pvWindow");
    win.classList.toggle("light", settings.variant === "light" || settings.variant === "light-classic" || (isBreeze && settings.variant === "cream"));
    win.classList.toggle("cream", !isBreeze && settings.variant === "cream");
    win.classList.toggle("breeze-light-header", isBreeze && (settings.variant === "light" || settings.variant === "cream"));
    win.classList.toggle("maximized", previewMaximized);

    const borderlessMax = previewMaximized && !isBottom && settings.unityMaximized;

    $("pvTopBar")?.classList.toggle("right-buttons", isRightBtns);
    $("pvWinHeader")?.classList.toggle("right-buttons", isRightBtns);
    $("pvWinButtons").innerHTML = makeButtonsHtml(false, isRightBtns);
    $("pvTopButtons").innerHTML = makeButtonsHtml(previewMaximized, isRightBtns);
    $("pvTopButtons").classList.toggle("hidden", !borderlessMax);
    $("pvWinHeader").classList.toggle("hidden", borderlessMax);

    const hasGlobal = !isBottom && ["both", "unity-lim", "global"].includes(settings.menuMode);
    const gmVis = settings.globalMenuVisibility;
    const gmEligible = !["maximized", "maximized-hover"].includes(gmVis) || previewMaximized;
    const gmHover = ["hover", "maximized-hover"].includes(gmVis);
    const pvGm = $("pvGlobalMenu");
    pvGm.classList.toggle("hidden", !(hasGlobal && gmEligible));
    pvGm.classList.toggle("hover-faded", gmHover);

    const hasLim = ["both", "unity-lim", "lim"].includes(settings.menuMode);
    const limHiddenNow = borderlessMax || (previewMaximized && settings.hideLimMaximized);
    const limHover = ["hover", "active-hover"].includes(settings.limVisibility);
    const pvLim = $("pvLimMenu");
    if (settings.limHamburger) {
      pvLim.innerHTML = "<span>☰</span>";
    } else if (settings.limOverflowMode === "preserve-title") {
      const ovGlyph = settings.limOverflowIcon === "hamburger" ? "☰" : "…";
      pvLim.innerHTML = `<span>File</span><span>Edit</span><span>${ovGlyph}</span>`;
    } else {
      pvLim.innerHTML = "<span>File</span><span>Edit</span><span>View</span><span>Tools</span>";
    }
    pvLim.classList.toggle("hidden", !(hasLim && !limHiddenNow));
    pvLim.classList.toggle("hover-faded", limHover);
    $("pvWinTitle").classList.toggle("hidden", hasLim && !limHiddenNow && !limHover && !settings.limHamburger && settings.limOverflowMode !== "preserve-title");

    $("pvInWindowMenu").classList.toggle("visible", settings.menuMode === "none");

    $("prevNormal").classList.toggle("active", !previewMaximized);
    $("prevMaximized").classList.toggle("active", previewMaximized);

    const cap = `${isBreeze ? "BREEZE" : "AMBIANCE"} • ${settings.variant.toUpperCase()} • ${isUbuntu ? "ubuntu 26.10" : (isBreeze ? "Breeze" : settings.style)} • ${btnPos} • ${settings.noButtonAccent ? "Neutral" : settings.buttonStyle} • menu=${settings.menuMode}`;
    $("previewCaption").textContent = cap;
  }

  function syncFormFromSettings() {
    document.querySelectorAll('input[name="themeBase"]').forEach((i) => { i.checked = i.value === (settings.themeBase || "ambiance"); });
    document.querySelectorAll('input[name="variant"]').forEach((i) => { i.checked = i.value === settings.variant; });
    document.querySelectorAll('input[name="style"]').forEach((i) => { i.checked = i.value === settings.style; });
    document.querySelectorAll('input[name="buttonStyle"]').forEach((i) => { i.checked = i.value === settings.buttonStyle; });
    document.querySelectorAll('input[name="buttonPosition"]').forEach((i) => { i.checked = i.value === (settings.buttonPosition || "auto"); });
    document.querySelectorAll('input[name="menuMode"]').forEach((i) => { i.checked = i.value === settings.menuMode; });
    document.querySelectorAll('input[name="layout"]').forEach((i) => { i.checked = i.value === settings.layout; });

    $("optNoButtonAccent").checked = Boolean(settings.noButtonAccent);
    $("optGlobalMenuVis").value = settings.globalMenuVisibility;
    $("optLimVis").value = settings.limVisibility;
    $("optHideLimMax").checked = Boolean(settings.hideLimMaximized);
    $("optLimHamburger").checked = Boolean(settings.limHamburger);
    $("optLimOverflowMode").value = settings.limOverflowMode || "full";
    $("optLimOverflowIcon").value = settings.limOverflowIcon || "ellipsis";
    $("optLimOverflowHover").checked = settings.limOverflowHover !== false;
    $("optFullTopbarPreset").checked = Boolean(settings.fullTopbarPreset);
    $("optDockSize").value = String(settings.dockSize || 52);
    $("dockSizeVal").textContent = `${settings.dockSize || 52} px`;
    $("optUnityMaximized").checked = Boolean(settings.unityMaximized);
    $("optUnityWorkspaces").checked = Boolean(settings.unityWorkspaces);
    $("optLim").checked = Boolean(settings.lim);
    $("optRebuildDeco").checked = Boolean(settings.rebuildDecoration);
    $("optNoSystemLim").checked = Boolean(settings.noSystemLim);
    $("optHarmonizeGtk").checked = Boolean(settings.harmonizeGtk);
    $("optMenuDensity").value = settings.menuDensity || "comfortable";
    if ($("optToolbarArrows")) $("optToolbarArrows").value = settings.toolbarArrows || "subtle";
    $("optFontMode").value = settings.fontMode || "ubuntu";
    $("optFontSize").value = String(settings.fontSize || 10);
    $("optFontWeight").value = settings.fontWeight || "regular";
    $("optLaunchAnimation").value = settings.launchAnimation || "keep";
    $("optFirefoxMode").value = settings.firefoxMode || "keep";
    $("optChromiumMode").value = settings.chromiumMode || "keep";
    $("optInstallDeps").checked = Boolean(settings.installDeps);
    $("optBuildGtkAppmenu").checked = Boolean(settings.buildGtkAppmenu);

    updateConditionalCards();
  }

  function updateConditionalCards() {
    const isBreeze = settings.themeBase === "breeze";
    const cardStyle = $("cardStyleEdition");
    if (cardStyle) {
      cardStyle.style.opacity = isBreeze ? "0.45" : "1";
      cardStyle.classList.toggle("is-disabled", isBreeze);
    }
    document.querySelectorAll('input[name="style"]').forEach((el) => { el.disabled = isBreeze; });
    if ($("optToolbarArrows")) {
      $("optToolbarArrows").disabled = isBreeze;
      $("rowToolbarArrows")?.classList.toggle("is-disabled", isBreeze);
    }

    const isBottom = settings.layout === "ambiance-modern";
    const hasGlobal = !isBottom && ["both", "unity-lim", "global"].includes(settings.menuMode);
    const hasLim = ["both", "unity-lim", "lim"].includes(settings.menuMode);
    $("cardGlobalMenuVis").style.opacity = hasGlobal ? "1" : "0.45";
    $("optGlobalMenuVis").disabled = !hasGlobal;
    $("optFullTopbarPreset").disabled = isBottom;
    $("cardLimVis").style.opacity = hasLim ? "1" : "0.45";
    $("optLimVis").disabled = !hasLim;
    $("optHideLimMax").disabled = !hasLim;
    $("optLimHamburger").disabled = !hasLim;
    const overflowOptsDisabled = !hasLim || Boolean(settings.limHamburger);
    $("optLimOverflowMode").disabled = overflowOptsDisabled;
    $("optLimOverflowIcon").disabled = overflowOptsDisabled;
    $("rowLimOverflowOptions")?.classList.toggle("is-disabled", overflowOptsDisabled);
    $("optLimOverflowHover").disabled = !hasLim;
    $("rowLimOverflowHover")?.classList.toggle("is-disabled", !hasLim);

    const keepFont = settings.fontMode === "keep";
    $("optFontSize").disabled = keepFont;
    $("optFontWeight").disabled = keepFont;
    $("fontMetricsRow")?.classList.toggle("is-disabled", keepFont);

    const noLimBuild = !settings.lim;
    $("optRebuildDeco").disabled = noLimBuild;
    $("optNoSystemLim").disabled = noLimBuild;
    $("rowRebuildDeco")?.classList.toggle("is-disabled", noLimBuild);
    $("rowNoSystemLim")?.classList.toggle("is-disabled", noLimBuild);

    const notDockTop = settings.layout !== "unity-classic" && settings.layout !== "ubuntu-modern";
    $("optDockSize").disabled = isBottom;
    $("optUnityMaximized").disabled = notDockTop;
    $("rowDockSize")?.classList.toggle("is-disabled", isBottom);
    $("rowUnityMaximized")?.classList.toggle("is-disabled", notDockTop);
  }

  async function updateCliPreview() {
    try {
      const mode = smartActionMode();
      const data = await api("/api/preview-command", "POST", { action: mode, settings });
      $("cliPreview").textContent = data.command;
    } catch (err) {
      $("cliPreview").textContent = String(err.message || err);
    }
  }

  function setBusy(busy) {
    const ids = [
      "btnSmartApply", "btnSetupInstallNow", "btnRunDoctor",
      "btnUninstallDry", "btnUninstallNow", "btnFlatpakOn", "btnFlatpakOff",
      "btnTrayIconsOn", "btnTrayIconsOff", "btnLocalSendOn", "btnLocalSendOff",
      "btnApplyBrowsersNow", "btnYaruNow", "btnHumanityNow", "btnCheckUpdates", "btnSmartUpgrade",
    ];
    for (const id of ids) {
      const el = $(id);
      if (el) el.disabled = busy;
    }
    $("btnCancelJob").style.display = busy ? "inline-block" : "none";
  }

  function openConsole() {
    $("consoleDrawer").classList.remove("collapsed");
  }

  async function runAction(action, payload = null) {
    if (activeJobId) return;
    openConsole();
    const out = $("consoleOutput");
    out.textContent = "";
    const statusEl = $("jobStatus");
    statusEl.textContent = t("runningMsg");
    statusEl.className = "job-status running";
    setBusy(true);

    try {
      lastRunAction = action;
      const res = await api("/api/run", "POST", { action, settings: payload || settings });
      activeJobId = res.jobId;
      activeJobOffset = 0;
      pollJob();
    } catch (err) {
      out.textContent += `Error: ${err.message}\n`;
      statusEl.textContent = err.message;
      statusEl.className = "job-status err";
      setBusy(false);
    }
  }

  async function pollJob() {
    if (!activeJobId) return;
    try {
      const data = await api(`/api/job/${activeJobId}?offset=${activeJobOffset}`);
      if (data.lines && data.lines.length) {
        const out = $("consoleOutput");
        out.textContent += data.lines.join("");
        out.scrollTop = out.scrollHeight;
        activeJobOffset = data.offset;
      }
      if (data.running) {
        setTimeout(pollJob, 250);
      } else {
        const statusEl = $("jobStatus");
        if (data.exitCode === 0) {
          statusEl.textContent = t("doneOk");
          statusEl.className = "job-status ok";
          if (data.restartRecommended) {
            $("restartModal").classList.remove("hidden");
          }
        } else {
          statusEl.textContent = `${t("doneErr")} ${data.exitCode}`;
          statusEl.className = "job-status err";
        }
        activeJobId = null;
        setBusy(false);
        if (data.state) {
          appState = data.state;
          if (["restore", "uninstall", "upgrade"].includes(lastRunAction) && data.state.currentSettings) {
            Object.assign(settings, data.state.currentSettings);
            syncFormFromSettings();
            updateConditionalCards();
            renderPresets();
            renderAccents();
            renderPreview();
          }
          renderBadges();
          renderStatus();
          renderBackups();
          updateCliPreview();
        }
      }
    } catch (err) {
      activeJobId = null;
      setBusy(false);
      $("jobStatus").textContent = err.message;
      $("jobStatus").className = "job-status err";
    }
  }

  const PREVIEW_TABS = new Set(["presets", "appearance", "menus", "system"]);

  function updatePreviewVisibility(tabId) {
    const pv = $("previewCard");
    if (pv) pv.classList.toggle("hidden", !PREVIEW_TABS.has(tabId));
  }

  function wireEvents() {
    document.querySelectorAll(".nav-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        $("tab-" + btn.dataset.tab).classList.add("active");
        updatePreviewVisibility(btn.dataset.tab);
      });
    });

    $("prevNormal").addEventListener("click", () => { previewMaximized = false; renderPreview(); });
    $("prevMaximized").addEventListener("click", () => { previewMaximized = true; renderPreview(); });

    const onChange = () => {
      selectedPresetId = "";
      renderBadges();
      renderPresets();
      updateConditionalCards();
      renderPreview();
      updateCliPreview();
    };

    document.querySelectorAll('input[name="themeBase"]').forEach((el) => el.addEventListener("change", (e) => {
      applyThemeBase(e.target.value);
      onChange();
    }));
    [$("baseSwitchAmbiance"), $("baseSwitchBreeze")].forEach((btn) => {
      if (!btn) return;
      btn.addEventListener("click", () => {
        applyThemeBase(btn.dataset.base);
        onChange();
      });
    });
    document.querySelectorAll('input[name="variant"]').forEach((el) => el.addEventListener("change", (e) => { settings.variant = e.target.value; onChange(); }));
    document.querySelectorAll('input[name="style"]').forEach((el) => el.addEventListener("change", (e) => { settings.style = e.target.value; onChange(); }));
    document.querySelectorAll('input[name="buttonStyle"]').forEach((el) => el.addEventListener("change", (e) => { settings.buttonStyle = e.target.value; onChange(); }));
    document.querySelectorAll('input[name="buttonPosition"]').forEach((el) => el.addEventListener("change", (e) => { settings.buttonPosition = e.target.value; onChange(); }));
    document.querySelectorAll('input[name="layout"]').forEach((el) => el.addEventListener("change", (e) => {
      settings.layout = e.target.value;
      if (settings.layout === "ubuntu-modern") {
        if (settings.dockSize === 52) settings.dockSize = 56;
        settings.unityMaximized = false;
        syncFormFromSettings();
      } else if (settings.layout === "unity-classic") {
        if (settings.dockSize === 56) settings.dockSize = 52;
        syncFormFromSettings();
      }
      onChange();
    }));

    document.querySelectorAll('input[name="menuMode"]').forEach((el) => el.addEventListener("change", (e) => {
      settings.menuMode = e.target.value;
      if (settings.menuMode === "unity-lim") {
        settings.globalMenuVisibility = "maximized";
        settings.limVisibility = "always";
        settings.hideLimMaximized = true;
        syncFormFromSettings();
      }
      onChange();
    }));

    $("optNoButtonAccent").addEventListener("change", (e) => { settings.noButtonAccent = e.target.checked; onChange(); });
    $("optGlobalMenuVis").addEventListener("change", (e) => { settings.globalMenuVisibility = e.target.value; onChange(); });
    $("optLimVis").addEventListener("change", (e) => { settings.limVisibility = e.target.value; onChange(); });
    $("optHideLimMax").addEventListener("change", (e) => { settings.hideLimMaximized = e.target.checked; onChange(); });
    $("optLimHamburger").addEventListener("change", (e) => { settings.limHamburger = e.target.checked; onChange(); });
    $("optLimOverflowMode").addEventListener("change", (e) => { settings.limOverflowMode = e.target.value; onChange(); });
    $("optLimOverflowIcon").addEventListener("change", (e) => { settings.limOverflowIcon = e.target.value; onChange(); });
    $("optLimOverflowHover").addEventListener("change", (e) => { settings.limOverflowHover = e.target.checked; onChange(); });
    $("optFullTopbarPreset").addEventListener("change", (e) => { settings.fullTopbarPreset = e.target.checked; onChange(); });
    $("optDockSize").addEventListener("input", (e) => {
      settings.dockSize = Number(e.target.value);
      $("dockSizeVal").textContent = `${settings.dockSize} px`;
      onChange();
    });
    $("optUnityMaximized").addEventListener("change", (e) => { settings.unityMaximized = e.target.checked; onChange(); });
    $("optUnityWorkspaces").addEventListener("change", (e) => { settings.unityWorkspaces = e.target.checked; onChange(); });
    $("optLim").addEventListener("change", (e) => { settings.lim = e.target.checked; onChange(); });
    $("optRebuildDeco").addEventListener("change", (e) => { settings.rebuildDecoration = e.target.checked; onChange(); });
    $("optNoSystemLim").addEventListener("change", (e) => { settings.noSystemLim = e.target.checked; onChange(); });
    $("optHarmonizeGtk").addEventListener("change", (e) => { settings.harmonizeGtk = e.target.checked; onChange(); });
    $("optMenuDensity").addEventListener("change", (e) => { settings.menuDensity = e.target.value; onChange(); });
    $("optToolbarArrows")?.addEventListener("change", (e) => { settings.toolbarArrows = e.target.value; onChange(); });
    $("optFontMode").addEventListener("change", (e) => { settings.fontMode = e.target.value; onChange(); });
    $("optFontSize").addEventListener("change", (e) => { settings.fontSize = Number(e.target.value); onChange(); });
    $("optFontWeight").addEventListener("change", (e) => { settings.fontWeight = e.target.value; onChange(); });
    $("optLaunchAnimation").addEventListener("change", (e) => { settings.launchAnimation = e.target.value; onChange(); });
    $("optFirefoxMode").addEventListener("change", (e) => { settings.firefoxMode = e.target.value; onChange(); });
    $("optChromiumMode").addEventListener("change", (e) => { settings.chromiumMode = e.target.value; onChange(); });
    $("optInstallDeps").addEventListener("change", (e) => { settings.installDeps = e.target.checked; onChange(); });
    $("optBuildGtkAppmenu").addEventListener("change", (e) => { settings.buildGtkAppmenu = e.target.checked; onChange(); });

    $("optAccentPicker").addEventListener("input", (e) => {
      settings.accent = e.target.value.toLowerCase();
      $("optCustomAccent").value = settings.accent;
      renderAccents();
      onChange();
    });

    $("optCustomAccent").addEventListener("change", (e) => {
      const v = e.target.value.trim();
      if (/^#[0-9a-fA-F]{6}$/.test(v)) {
        settings.accent = v.toLowerCase();
        $("optAccentPicker").value = settings.accent;
        renderAccents();
        onChange();
      }
    });

    $("btnSmartApply").addEventListener("click", () => {
      const mode = smartActionMode();
      if (mode === "install" && settings.layout !== "keep" && !confirm(t("confirmLayout"))) return;
      runAction(mode);
    });
    $("btnSetupInstallNow").addEventListener("click", () => {
      if (settings.layout !== "keep" && !confirm(t("confirmLayout"))) return;
      runAction("install");
    });
    $("btnModalRestartNow").addEventListener("click", () => {
      $("restartModal").classList.add("hidden");
      runAction("restart-plasma", {});
    });
    $("btnModalRestartLater").addEventListener("click", () => {
      $("restartModal").classList.add("hidden");
    });
    $("btnCopyBackupRoot").addEventListener("click", async () => {
      const fullPath = appState?.backupRoot || "kde-backups";
      try {
        await navigator.clipboard.writeText(fullPath);
        const btn = $("btnCopyBackupRoot");
        const old = btn.textContent;
        btn.textContent = t("copied");
        setTimeout(() => { btn.textContent = old; }, 1200);
      } catch (_) {}
    });
    $("btnRunDoctor").addEventListener("click", () => runAction("doctor", {}));
    $("btnCheckUpdates")?.addEventListener("click", async () => {
      const btn = $("btnCheckUpdates");
      if (btn) {
        btn.disabled = true;
        btn.textContent = t("checkingUpdates");
      }
      try {
        const res = await api("/api/check-update", "POST", { force: true });
        if (res && res.versionInfo && appState) {
          appState.versionInfo = res.versionInfo;
          renderVersionInfo();
        }
      } catch (err) {
        openConsole();
        $("consoleOutput").textContent += `Update check failed: ${err.message}\n`;
      } finally {
        if (btn) {
          btn.disabled = false;
          btn.textContent = t("checkUpdatesBtn");
        }
      }
    });
    $("btnSmartUpgrade")?.addEventListener("click", () => {
      runAction("upgrade", {
        rebuildDecoration: Boolean(appState?.versionInfo?.needsDecorationRebuild),
        noSystemLim: Boolean(settings.noSystemLim),
      });
    });
    $("updateBadge")?.addEventListener("click", () => {
      document.querySelectorAll(".nav-item").forEach((b) => b.classList.toggle("active", b.dataset.tab === "maintenance"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === "tab-maintenance"));
      updatePreviewVisibility("maintenance");
    });
    $("btnFlatpakOn").addEventListener("click", () => runAction("flatpak-gtk", {}));
    $("btnFlatpakOff").addEventListener("click", () => runAction("unflatpak-gtk", {}));
    $("btnTrayIconsOn").addEventListener("click", () => runAction("tray-icons", {
      mode: $("optTrayIconsMode")?.value || "padding",
      paddingPx: $("optTrayPadding") ? Number($("optTrayPadding").value) : 3,
    }));
    $("btnTrayIconsOff").addEventListener("click", () => runAction("no-tray-icons", {}));
    $("btnLocalSendOn")?.addEventListener("click", () => runAction("localsend-on", {
      scope: $("optLocalSendScope")?.value || "user",
      createWrapper: Boolean($("optLocalSendWrapper")?.checked),
    }));
    $("btnLocalSendOff")?.addEventListener("click", () => runAction("localsend-off", {}));
    $("btnApplyBrowsersNow").addEventListener("click", () => runAction("browsers", { firefoxMode: settings.firefoxMode, chromiumMode: settings.chromiumMode }));
    $("btnYaruNow")?.addEventListener("click", () => runAction("yaru", {}));
    $("btnHumanityNow").addEventListener("click", () => runAction("humanity", {}));
    $("btnReloadKwin").addEventListener("click", () => runAction("reload-kwin", {}));
    $("btnRestartPlasma").addEventListener("click", () => runAction("restart-plasma", {}));
    $("btnUninstallDry").addEventListener("click", () => runAction("uninstall", { dryRun: true }));
    $("btnUninstallNow").addEventListener("click", () => {
      if (confirm(t("confirmUninstall"))) runAction("uninstall", { dryRun: false });
    });

    $("btnRefreshState").addEventListener("click", () => loadInitialState(false));
    $("btnToggleConsole").addEventListener("click", () => $("consoleDrawer").classList.toggle("collapsed"));
    $("btnClearConsole").addEventListener("click", () => { $("consoleOutput").textContent = ""; });
    $("btnCancelJob").addEventListener("click", async () => {
      if (activeJobId) {
        try { await api(`/api/job/${activeJobId}/cancel`, "POST", {}); } catch (_) {}
      }
    });

    $("btnCopyCli").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText($("cliPreview").textContent);
        const btn = $("btnCopyCli");
        const old = btn.textContent;
        btn.textContent = t("copied");
        setTimeout(() => { btn.textContent = old; }, 1200);
      } catch (_) {}
    });

    function sendHeartbeat(state) {
      try {
        fetch("/api/heartbeat", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-Unity-Token": TOKEN,
          },
          body: JSON.stringify({ clientId: CLIENT_ID, state }),
          keepalive: true,
        }).catch(() => {});
      } catch (_) {}
    }

    sendHeartbeat("active");
    heartbeatTimer = setInterval(() => {
      if (!isShuttingDown) sendHeartbeat("active");
    }, 4000);

    const notifyClosing = () => {
      if (isShuttingDown) return;
      isShuttingDown = true;
      if (heartbeatTimer) clearInterval(heartbeatTimer);
      sendHeartbeat("closing");
    };
    window.addEventListener("pagehide", notifyClosing);
    window.addEventListener("beforeunload", notifyClosing);

    $("btnShutdown").addEventListener("click", async () => {
      isShuttingDown = true;
      if (heartbeatTimer) clearInterval(heartbeatTimer);
      try { await api("/api/shutdown", "POST", {}); } catch (_) {}
      window.close();
    });
  }

  async function loadInitialState(syncSettings = true) {
    appState = await api("/api/state");
    if (syncSettings) {
      let saved = "";
      try { saved = localStorage.getItem("unityAmbianceLang") || ""; } catch (_) {}
      lang = (saved && UI_STRINGS[saved]) ? saved : (appState.defaultLang || "en");
      Object.assign(settings, appState.currentSettings || {});
      syncFormFromSettings();
      if (appState.setupHealth !== "ready") {
        document.querySelectorAll(".nav-item").forEach((b) => b.classList.toggle("active", b.dataset.tab === "setup"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === "tab-setup"));
        updatePreviewVisibility("setup");
      } else {
        const activeBtn = document.querySelector(".nav-item.active");
        updatePreviewVisibility(activeBtn?.dataset?.tab || "presets");
      }
    }
    applyTranslations();
    updateCliPreview();
  }

  initLanguageDropdown();
  wireEvents();
  loadInitialState(true).catch((err) => {
    openConsole();
    $("consoleOutput").textContent = `Failed to load state: ${err.message}\n`;
  });
})();
