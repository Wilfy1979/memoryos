"""Single-module Precision Obsidian Glass UI for Jupiter Studio (v2.2.1)."""

STUDIO_HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Jupiter Studio — Personal Intelligence Control Plane</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Space+Mono:wght@400;700&family=Syne:wght@600;700;800&display=swap" rel="stylesheet" />
<style>
  :root,
  [data-theme="dark"] {
    --bg: #05070B;
    --bg-rail: #0B1020;
    --bg-surface: #111827;
    --bg-elevated: #1A2233;
    --bg-hover: rgba(248, 250, 252, 0.08);
    --bg-active: rgba(248, 250, 252, 0.15);
    --border: rgba(255, 255, 255, 0.15);
    --border-strong: rgba(255, 255, 255, 0.28);
    --border-accent: rgba(248, 250, 252, 0.65);
    --text: #F8FAFC;
    --text-soft: #CBD5E1;
    --muted: #94A3B8;
    --accent: #F8FAFC;
    --accent-dim: rgba(248, 250, 252, 0.10);
    --cyan: #E2E8F0;
    --amber: #CBD5E1;
    --orange: #E2E8F0;
    --green: #F8FAFC;
    --red: #ff2a5f;
    --purple: #CBD5E1;
    --user-bg: #1A2233;
    --code-bg: #070A12;
    --shadow-lg: 0 22px 56px rgba(2, 4, 10, 0.80);
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-lg: 14px;
    --font-display: "Syne", "Space Grotesk", sans-serif;
    --font-sans: "Space Grotesk", -apple-system, BlinkMacSystemFont, sans-serif;
    --font-mono: "Space Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  }

  [data-theme="light"] {
    --bg: #eef2f7;
    --bg-rail: rgba(255, 255, 255, 0.66);
    --bg-surface: rgba(255, 255, 255, 0.58);
    --bg-elevated: rgba(241, 245, 249, 0.78);
    --bg-hover: rgba(15, 23, 42, 0.05);
    --bg-active: rgba(15, 23, 42, 0.10);
    --border: rgba(15, 23, 42, 0.11);
    --border-strong: rgba(15, 23, 42, 0.24);
    --border-accent: rgba(15, 23, 42, 0.56);
    --text: #0f172a;
    --text-soft: #334155;
    --muted: #64748b;
    --accent: #1e293b;
    --accent-dim: rgba(15, 23, 42, 0.07);
    --cyan: #0f172a;
    --amber: #334155;
    --orange: #1e293b;
    --green: #0f172a;
    --red: #dc2626;
    --purple: #334155;
    --user-bg: rgba(241, 245, 249, 0.72);
    --code-bg: rgba(248, 250, 252, 0.88);
    --shadow-lg: 0 20px 48px rgba(15, 23, 42, 0.11);
  }

  /* ═══ PURPLE GLASS — 2030 CSS CRAFT SHOWCASE (EDITION 01) ═══ */
  [data-theme="purple"] {
    --bg: #04010a;
    --bg-rail: rgba(16, 6, 36, 0.56);
    --bg-surface: rgba(28, 12, 58, 0.44);
    --bg-elevated: rgba(52, 22, 106, 0.56);
    --bg-hover: rgba(216, 180, 254, 0.10);
    --bg-active: rgba(192, 132, 252, 0.22);
    --border: rgba(216, 180, 254, 0.20);
    --border-strong: rgba(232, 121, 249, 0.46);
    --border-accent: rgba(192, 132, 252, 0.72);
    --text: #faf5ff;
    --text-soft: #e9d5ff;
    --muted: #a78bfa;
    --accent: #c084fc;
    --accent-dim: rgba(168, 85, 247, 0.20);
    --cyan: #e879f9;
    --amber: #d8b4fe;
    --orange: #c084fc;
    --green: #f3e8ff;
    --red: #ff2a5f;
    --purple: #c084fc;
    --user-bg: rgba(46, 16, 92, 0.54);
    --code-bg: rgba(8, 3, 20, 0.80);
    --shadow-lg: 0 24px 64px rgba(4, 0, 14, 0.78), 0 0 36px rgba(168, 85, 247, 0.14);
  }

  @keyframes purpleAuraShift {
    0%, 100% { background-position: 0% 0%, 100% 100%, 50% 50%; }
    50% { background-position: 18% 12%, 82% 88%, 45% 55%; }
  }

  [data-theme="dark"] body {
    background-color: #05070B;
    background-image:
      radial-gradient(ellipse 68% 54% at 86% 6%, rgba(148, 163, 184, 0.09), transparent 64%),
      radial-gradient(ellipse 60% 52% at 12% 94%, rgba(51, 65, 85, 0.14), transparent 66%),
      linear-gradient(160deg, #05070B 0%, #080C16 55%, #0B1020 100%);
    background-size: 125% 125%, 125% 125%, 100% 100%;
    animation: purpleAuraShift 22s ease-in-out infinite;
  }

  [data-theme="light"] body {
    background-color: #eef2f7;
    background-image:
      radial-gradient(ellipse 65% 55% at 86% 6%, rgba(148, 163, 184, 0.24), transparent 64%),
      radial-gradient(ellipse 58% 52% at 12% 94%, rgba(203, 213, 225, 0.36), transparent 64%),
      linear-gradient(160deg, #f8fafc 0%, #eef2f7 54%, #e2e8f0 100%);
    background-size: 125% 125%, 125% 125%, 100% 100%;
    animation: purpleAuraShift 22s ease-in-out infinite;
  }

  [data-theme="purple"] body {
    background-color: #04010a;
    background-image:
      radial-gradient(ellipse 65% 55% at 86% 6%, rgba(168, 85, 247, 0.28), transparent 64%),
      radial-gradient(ellipse 58% 52% at 12% 94%, rgba(217, 70, 239, 0.20), transparent 64%),
      radial-gradient(ellipse 46% 40% at 48% 48%, rgba(76, 29, 149, 0.28), transparent 72%);
    background-size: 130% 130%, 130% 130%, 100% 100%;
    animation: purpleAuraShift 18s ease-in-out infinite;
  }

  .sidebar,
  .topbar,
  .cc-card,
  .composer-card,
  .telemetry-dock,
  .starter-card,
  .mem-fact-card,
  .cmd-dialog,
  .theme-switch,
  .rail-tabs,
  .btn-new-session,
  #target-selector {
    backdrop-filter: blur(24px) saturate(165%);
    -webkit-backdrop-filter: blur(24px) saturate(165%);
  }

  [data-theme="dark"] .sidebar,
  [data-theme="dark"] .topbar,
  [data-theme="dark"] .cc-card,
  [data-theme="dark"] .composer-card,
  [data-theme="dark"] .telemetry-dock,
  [data-theme="dark"] .starter-card,
  [data-theme="dark"] .mem-fact-card,
  [data-theme="dark"] .cmd-dialog {
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.09), 0 18px 44px rgba(2, 4, 10, 0.56);
  }

  [data-theme="dark"] .cc-card,
  [data-theme="dark"] .starter-card,
  [data-theme="dark"] .composer-card {
    background: linear-gradient(155deg, rgba(34, 39, 54, 0.52), rgba(13, 15, 22, 0.72));
    transition: border-color 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;
  }

  [data-theme="dark"] .cc-card:hover,
  [data-theme="dark"] .starter-card:hover {
    border-color: rgba(226, 232, 240, 0.36);
    transform: translateY(-1px);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.16), 0 22px 50px rgba(0, 0, 0, 0.68);
  }

  [data-theme="dark"] .brand-title,
  [data-theme="dark"] .empty-title {
    background: linear-gradient(125deg, #ffffff 12%, #cbd5e1 58%, #94a3b8 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }

  [data-theme="light"] .sidebar,
  [data-theme="light"] .topbar,
  [data-theme="light"] .cc-card,
  [data-theme="light"] .composer-card,
  [data-theme="light"] .telemetry-dock,
  [data-theme="light"] .starter-card,
  [data-theme="light"] .mem-fact-card,
  [data-theme="light"] .cmd-dialog {
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.88), 0 14px 36px rgba(15, 23, 42, 0.08);
  }

  [data-theme="light"] .cc-card,
  [data-theme="light"] .starter-card,
  [data-theme="light"] .composer-card {
    background: linear-gradient(155deg, rgba(255, 255, 255, 0.78), rgba(241, 245, 249, 0.62));
    transition: border-color 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;
  }

  [data-theme="light"] .cc-card:hover,
  [data-theme="light"] .starter-card:hover {
    border-color: rgba(15, 23, 42, 0.28);
    transform: translateY(-1px);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.96), 0 18px 42px rgba(15, 23, 42, 0.12);
  }

  [data-theme="light"] .brand-title,
  [data-theme="light"] .empty-title {
    background: linear-gradient(125deg, #0f172a 10%, #334155 58%, #64748b 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }

  [data-theme="purple"] .sidebar,
  [data-theme="purple"] .topbar,
  [data-theme="purple"] .cc-card,
  [data-theme="purple"] .composer-card,
  [data-theme="purple"] .telemetry-dock,
  [data-theme="purple"] .starter-card,
  [data-theme="purple"] .mem-fact-card,
  [data-theme="purple"] .cmd-dialog,
  [data-theme="purple"] .theme-switch,
  [data-theme="purple"] .rail-tabs,
  [data-theme="purple"] .btn-new-session,
  [data-theme="purple"] #target-selector {
    backdrop-filter: blur(26px) saturate(185%);
    -webkit-backdrop-filter: blur(26px) saturate(185%);
    box-shadow: inset 0 1px 0 rgba(245, 232, 255, 0.24), 0 18px 46px rgba(4, 0, 14, 0.62);
  }

  [data-theme="purple"] .cc-card,
  [data-theme="purple"] .starter-card,
  [data-theme="purple"] .composer-card {
    background: linear-gradient(155deg, rgba(52, 20, 102, 0.44), rgba(12, 4, 28, 0.64));
    transition: border-color 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;
  }

  [data-theme="purple"] .cc-card:hover,
  [data-theme="purple"] .starter-card:hover {
    border-color: rgba(232, 121, 249, 0.56);
    transform: translateY(-1px);
    box-shadow: inset 0 1px 0 rgba(250, 245, 255, 0.34), 0 22px 54px rgba(10, 0, 28, 0.72), 0 0 28px rgba(192, 132, 252, 0.20);
  }

  [data-theme="purple"] .brand-title,
  [data-theme="purple"] .empty-title {
    background: linear-gradient(125deg, #ffffff 10%, #e9d5ff 52%, #e879f9 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }

  @keyframes heatFlash {
    0%, 100% {
      color: #ff1744;
      border-color: #ff1744;
      background: rgba(255, 23, 68, 0.16);
      box-shadow: 0 0 12px rgba(255, 23, 68, 0.45);
    }
    50% {
      color: #ffffff;
      border-color: #ff1744;
      background: #ff1744;
      box-shadow: 0 0 20px rgba(255, 23, 68, 0.85);
    }
  }

  * {
    box-sizing: border-box;
  }

  html, body {
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-sans);
    font-size: 14px;
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
  }

  #quantum-canvas {
    position: fixed;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 0;
    opacity: 0.55;
  }

  .studio-shell {
    position: relative;
    z-index: 1;
    display: flex;
    width: 100%;
    height: 100vh;
    overflow: hidden;
  }

  /* ── LEFT RAIL ─────────────────────────────────────────── */
  .sidebar {
    width: 292px;
    min-width: 292px;
    height: 100vh;
    background: var(--bg-rail);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    transition: margin-left 0.28s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.22s ease, transform 0.28s cubic-bezier(0.22, 1, 0.36, 1);
    z-index: 20;
  }

  body.sidebar-collapsed .sidebar,
  .sidebar.collapsed {
    margin-left: -292px;
    opacity: 0;
    pointer-events: none;
  }

  .brand-header {
    height: 54px;
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }

  .brand-lockup {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .brand-title {
    font-family: var(--font-display);
    font-size: 16px;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: var(--text);
  }

  .brand-ver {
    font-family: var(--font-mono);
    font-size: 10px;
    padding: 2px 6px;
    border-radius: 999px;
    border: 1px solid var(--border);
    color: var(--muted);
    background: rgba(255, 255, 255, 0.02);
  }

  .rail-actions {
    padding: 12px 12px 10px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }

  .btn-new-session {
    width: 100%;
    height: 36px;
    border-radius: 8px;
    border: 1px solid var(--border-strong);
    background: var(--bg-elevated);
    color: var(--text);
    font-family: var(--font-sans);
    font-size: 13px;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 12px;
    cursor: pointer;
    transition: border-color 0.15s ease, background 0.15s ease;
  }

  .btn-new-session:hover {
    border-color: var(--border-accent);
    background: var(--bg-hover);
  }

  .kbd-hint {
    font-family: var(--font-mono);
    font-size: 10px;
    color: var(--muted);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 1px 5px;
    background: rgba(255, 255, 255, 0.02);
  }

  .rail-tabs {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 3px;
    gap: 3px;
  }

  .rail-tab {
    height: 28px;
    border: none;
    border-radius: 6px;
    background: transparent;
    color: var(--muted);
    font-family: var(--font-sans);
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    transition: all 0.15s ease;
  }

  .rail-tab.active {
    background: var(--bg-elevated);
    color: var(--text);
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.35);
  }

  .rail-pane {
    flex: 1;
    min-height: 0;
    display: none;
    flex-direction: column;
    overflow: hidden;
  }

  .rail-pane.active {
    display: flex;
  }

  /* Sessions list */
  .session-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 8px 10px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .session-item {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 9px 10px;
    border-radius: 8px;
    border: 1px solid transparent;
    cursor: pointer;
    transition: background 0.14s ease, border-color 0.14s ease;
  }

  .session-item:hover {
    background: var(--bg-hover);
    border-color: var(--border);
  }

  .session-item.active {
    background: var(--bg-active);
    border-color: var(--border-accent);
  }

  .session-main {
    min-width: 0;
    flex: 1;
  }

  .session-title {
    font-size: 12.5px;
    font-weight: 500;
    color: var(--text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .session-meta {
    margin-top: 2px;
    font-family: var(--font-mono);
    font-size: 10.5px;
    color: var(--muted);
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .session-del {
    opacity: 0;
    width: 22px;
    height: 22px;
    border: none;
    border-radius: 5px;
    background: transparent;
    color: var(--muted);
    cursor: pointer;
    display: grid;
    place-items: center;
    font-size: 14px;
    line-height: 1;
    flex-shrink: 0;
  }

  .session-item:hover .session-del,
  .session-item.active .session-del {
    opacity: 0.85;
  }

  .session-del:hover {
    opacity: 1;
    color: var(--red);
    background: rgba(248, 113, 113, 0.12);
  }

  /* Workspace pane */
  .ws-toolbar {
    padding: 10px 12px 8px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }

  .ws-header-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 11px;
    color: var(--muted);
  }

  .branch-pill {
    font-family: var(--font-mono);
    font-size: 10.5px;
    color: var(--accent);
    background: var(--accent-dim);
    border: 1px solid var(--border-accent);
    border-radius: 999px;
    padding: 2px 9px;
    white-space: nowrap;
  }

  .ws-header-row .branch-pill {
    max-width: 170px;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .ws-input {
    width: 100%;
    height: 30px;
    border-radius: 7px;
    border: 1px solid var(--border);
    background: var(--bg-surface);
    color: var(--text);
    padding: 0 10px;
    font-family: var(--font-mono);
    font-size: 11.5px;
    outline: none;
  }

  .ws-input:focus {
    border-color: var(--border-accent);
  }

  .ws-btn-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
  }

  .btn-mini {
    height: 27px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: var(--bg-surface);
    color: var(--text-soft);
    font-size: 11px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .btn-mini:hover {
    border-color: var(--border-strong);
    color: var(--text);
    background: var(--bg-hover);
  }

  .btn-mini.active {
    border-color: var(--border-accent);
    background: var(--accent-dim);
    color: var(--text);
    font-weight: 700;
  }

  .ws-file-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 6px 10px;
  }

  .ws-file-row {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 5px 8px;
    border-radius: 6px;
    cursor: pointer;
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--text-soft);
    user-select: none;
  }

  .ws-file-row:hover {
    background: var(--bg-hover);
    color: var(--text);
  }

  .ws-file-row input {
    appearance: none;
    -webkit-appearance: none;
    width: 14px;
    height: 14px;
    min-width: 14px;
    border-radius: 4px;
    border: 1px solid var(--border-strong);
    background: var(--bg-surface);
    display: grid;
    place-items: center;
    cursor: pointer;
    margin: 0;
    transition: border-color 0.14s ease, background 0.14s ease;
  }

  .ws-file-row input:checked {
    background: var(--accent);
    border-color: var(--accent);
  }

  .ws-file-row input:checked::after {
    content: "";
    width: 4px;
    height: 8px;
    border: solid #06090f;
    border-width: 0 2px 2px 0;
    transform: rotate(45deg) translate(-1px, -1px);
  }

  .mem-stat-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    padding: 8px 10px;
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    font-family: var(--font-mono);
    font-size: 10.5px;
  }

  .mem-fact-card {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
    padding: 8px 10px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--bg-surface);
    font-size: 12px;
  }

  .mem-topic-pill {
    display: inline-block;
    font-family: var(--font-mono);
    font-size: 9.5px;
    text-transform: uppercase;
    color: var(--accent);
    background: var(--accent-dim);
    border: 1px solid var(--border-accent);
    padding: 1px 6px;
    border-radius: 999px;
    margin-bottom: 4px;
  }

  .btn-free-vram {
    height: 22px;
    padding: 0 7px;
    border-radius: 5px;
    border: 1px solid var(--border-accent);
    background: var(--accent-dim);
    color: var(--text);
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 600;
    white-space: nowrap;
    flex-shrink: 0;
    cursor: pointer;
  }

  .btn-free-vram:hover {
    filter: brightness(1.12);
  }

  /* Bottom Telemetry Dock */
  .telemetry-dock {
    padding: 12px 14px;
    border-top: 1px solid var(--border);
    background: rgba(0, 0, 0, 0.22);
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    gap: 9px;
  }

  .tel-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    font-size: 11px;
  }

  .tel-title {
    font-weight: 600;
    color: var(--text-soft);
    letter-spacing: 0.02em;
    text-transform: uppercase;
    font-size: 9.5px;
    white-space: nowrap;
    min-width: 0;
  }

  .health-pill {
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
    border: 1px solid var(--border-strong);
    color: var(--text);
    background: var(--bg-elevated);
    white-space: nowrap;
  }

  .health-pill.heat-warn {
    animation: heatFlash 1.15s ease-in-out infinite;
  }

  .hw-gpu-line {
    font-family: var(--font-sans);
    font-size: 11.5px;
    font-weight: 600;
    color: var(--text);
    line-height: 1.3;
  }

  .hw-vram-line {
    font-family: var(--font-mono);
    font-size: 10.5px;
    color: var(--muted);
  }

  .vram-track {
    width: 100%;
    height: 4px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.08);
    overflow: hidden;
  }

  .vram-fill {
    height: 100%;
    width: 0%;
    background: var(--accent);
    transition: width 0.35s ease;
  }

  .tel-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 6px;
    padding-top: 4px;
    border-top: 1px solid var(--border);
  }

  .tel-cell {
    display: flex;
    flex-direction: column;
    gap: 1px;
  }

  .tel-k {
    font-size: 9.5px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--muted);
  }

  .tel-v {
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 600;
    color: var(--text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  /* ── MAIN STAGE ────────────────────────────────────────── */
  .stage {
    flex: 1;
    min-width: 0;
    height: 100vh;
    display: flex;
    flex-direction: column;
    position: relative;
    transition: width 0.28s cubic-bezier(0.22, 1, 0.36, 1);
  }

  .topbar {
    height: 54px;
    padding: 0 20px;
    border-bottom: 1px solid var(--border);
    background: rgba(9, 10, 15, 0.72);
    backdrop-filter: blur(12px);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-shrink: 0;
    position: relative;
    z-index: 50;
  }

  [data-theme="dark"] .topbar {
    background: rgba(14, 16, 23, 0.68);
  }

  [data-theme="light"] .topbar {
    background: rgba(255, 255, 255, 0.72);
  }

  [data-theme="purple"] .topbar {
    background: rgba(14, 5, 30, 0.56);
  }

  .cc-wrap {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    padding: 20px 24px 36px;
    display: none;
    flex-direction: column;
    gap: 16px;
  }

  .cc-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 14px;
  }

  .cc-card {
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 15px 17px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .cc-card .cc-card {
    background: var(--bg-elevated);
  }

  .cc-kpi-strip {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 10px;
    margin-top: 4px;
  }

  .cc-kpi-cell {
    background: var(--bg-elevated);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px 14px;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .cc-kpi-k {
    font-family: var(--font-mono);
    font-size: 10px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
  }

  .cc-kpi-v {
    font-family: var(--font-display);
    font-size: 18px;
    font-weight: 800;
    color: var(--text);
    letter-spacing: -0.02em;
    overflow-wrap: anywhere;
  }

  @media (max-width: 780px) {
    .cc-kpi-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }

  .latency-outlier {
    display: inline-flex;
    align-items: center;
    padding: 1px 7px;
    border-radius: 999px;
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 700;
    color: #FCA5A5;
    background: rgba(239, 68, 68, 0.14);
    border: 1px solid rgba(239, 68, 68, 0.42);
  }

  .route-graph {
    grid-column: 1 / -1;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--border);
  }
  .route-node {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 3px 9px;
    border-radius: 6px;
    background: var(--bg-surface);
    border: 1px solid var(--border);
    font-family: var(--font-mono);
    font-size: 10.5px;
    color: var(--text-soft);
  }
  .route-node.active {
    border-color: rgba(248, 250, 252, 0.45);
    color: #F8FAFC;
    font-weight: 700;
  }
  .route-arrow {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--muted);
    user-select: none;
  }

  .status-pill {
    display: inline-flex;
    align-items: center;
    padding: 2px 8px;
    border-radius: 999px;
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.05em;
    border: 1px solid var(--border);
  }
  .status-complete { color: #CBD5E1; background: rgba(148, 163, 184, 0.10); border-color: rgba(148, 163, 184, 0.28); }
  .status-running  { color: #93C5FD; background: rgba(59, 130, 246, 0.14); border-color: rgba(59, 130, 246, 0.42); }
  .status-failed   { color: #FCA5A5; background: rgba(239, 68, 68, 0.16); border-color: rgba(239, 68, 68, 0.48); }
  .status-approval { color: #F8FAFC; background: rgba(248, 250, 252, 0.16); border-color: rgba(248, 250, 252, 0.65); }

  .ledger-row { cursor: pointer; transition: background 0.12s ease; }
  .ledger-row:hover td { background: var(--bg-hover); }
  .ledger-detail-row { display: none; }
  .ledger-detail-row.open { display: table-row; }
  .ledger-detail-box {
    background: var(--bg-elevated);
    border: 1px solid var(--border-strong);
    border-radius: 8px;
    padding: 10px 12px;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 10px;
    font-size: 11.5px;
  }

  .telem-gauges {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }
  .telem-sparks {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 10px;
  }
  @media (max-width: 900px) {
    .telem-gauges { grid-template-columns: 1fr; }
    .telem-sparks { grid-template-columns: 1fr; }
  }
  .telem-panel {
    background: var(--bg-elevated);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 11px 13px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    min-width: 0;
  }
  .telem-panel-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .telem-big-val {
    font-family: var(--font-display);
    font-size: 16px;
    font-weight: 800;
    color: var(--text);
  }
  .telem-gauge-track {
    width: 100%;
    height: 7px;
    border-radius: 999px;
    background: var(--bg-surface);
    border: 1px solid var(--border);
    overflow: hidden;
  }
  .telem-gauge-fill {
    height: 100%;
    width: 0%;
    border-radius: 999px;
    background: linear-gradient(90deg, #38BDF8, #818CF8);
    transition: width 0.25s ease;
  }
  .telem-gauge-fill.warn { background: linear-gradient(90deg, #F59E0B, #EF4444); }
  .telem-svg-box {
    width: 100%;
    height: 58px;
    border-radius: 6px;
    background: var(--code-bg);
    border: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    padding: 4px 6px;
  }
  .telem-svg-box canvas { width: 100%; height: 100%; display: block; }
  .telem-hist-wrap {
    width: 100%;
    height: 100%;
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 5px;
    align-items: end;
  }
  .telem-hist-col {
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-end;
    gap: 2px;
    min-width: 0;
  }
  .telem-hist-bar {
    width: 100%;
    min-height: 3px;
    border-radius: 3px 3px 0 0;
    background: #38BDF8;
    transition: height 0.2s ease;
  }
  .telem-hist-bar.warn { background: #F87171; }
  .telem-hist-lbl {
    font-family: var(--font-mono);
    font-size: 8.5px;
    color: var(--muted);
    white-space: nowrap;
  }

  .ledger-artifact-block {
    grid-column: 1 / -1;
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding-top: 6px;
    border-top: 1px solid var(--border);
  }
  .ledger-artifact-pre {
    margin: 0;
    padding: 8px 10px;
    border-radius: 7px;
    background: var(--code-bg);
    border: 1px solid var(--border);
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--text-soft);
    white-space: pre-wrap;
    word-break: break-word;
    max-height: 180px;
    overflow-y: auto;
  }
  .ledger-artifact-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
  }
  .ops-dispatch-bar {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    align-items: center;
  }

  .cc-card-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .cc-title {
    font-family: var(--font-display);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--accent);
  }

  .cc-table {
    width: 100%;
    border-collapse: collapse;
    font-family: var(--font-mono);
    font-size: 11px;
  }

  .cc-table th, .cc-table td {
    text-align: left;
    padding: 6px 8px;
    border-bottom: 1px solid var(--border);
    color: var(--text-soft);
  }

  .cc-table th {
    color: var(--muted);
    font-weight: 600;
    font-size: 10px;
    text-transform: uppercase;
  }

  .topbar-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }

  .icon-btn {
    width: auto;
    height: 32px;
    padding: 0 10px;
    border-radius: 7px;
    border: 1px solid var(--border);
    background: var(--bg-surface);
    color: var(--text-soft);
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    flex-shrink: 0;
    white-space: nowrap;
    transition: all 0.14s ease;
  }

  .icon-btn:hover {
    border-color: var(--border-strong);
    color: var(--text);
  }

  .target-group {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }

  #target-selector {
    height: 32px;
    max-width: min(320px, 38vw);
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--bg-surface);
    color: var(--text);
    padding: 0 26px 0 10px;
    font-family: var(--font-mono);
    font-size: 11.5px;
    line-height: 30px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    outline: none;
    cursor: pointer;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
  }

  #target-selector:hover {
    border-color: var(--border-strong);
  }

  #target-selector:focus {
    border-color: var(--border-accent);
    box-shadow: 0 0 0 2px var(--accent-dim);
  }

  .cmd-trigger {
    height: 32px;
    padding: 0 10px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--bg-surface);
    color: var(--text-soft);
    font-family: var(--font-sans);
    font-size: 12px;
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    white-space: nowrap;
    transition: all 0.14s ease;
  }

  .cmd-trigger:hover {
    border-color: var(--border-accent);
    color: var(--text);
  }

  .topbar-right {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .theme-switch {
    display: flex;
    align-items: center;
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 2px;
    gap: 2px;
  }

  .theme-btn {
    height: 26px;
    padding: 0 10px;
    border: none;
    border-radius: 6px;
    background: transparent;
    color: var(--muted);
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 600;
    white-space: nowrap;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .theme-btn:hover {
    color: var(--text);
    background: var(--bg-hover);
  }

  .theme-btn.active {
    background: var(--bg-elevated);
    color: var(--text);
    border: 1px solid var(--border);
  }

  .btn-clear {
    height: 30px;
    padding: 0 10px;
    border-radius: 7px;
    border: 1px solid var(--border);
    background: transparent;
    color: var(--muted);
    font-size: 12px;
    font-weight: 500;
    cursor: pointer;
  }

  .btn-clear:hover {
    color: var(--text);
    border-color: var(--border-strong);
    background: var(--bg-hover);
  }

  .settings-wrap {
    position: relative;
  }

  .settings-popover {
    position: absolute;
    top: calc(100% + 8px);
    right: 0;
    width: 276px;
    padding: 12px;
    border-radius: 12px;
    border: 1px solid var(--border-strong);
    background: var(--bg-elevated);
    box-shadow: var(--shadow-lg);
    display: none;
    flex-direction: column;
    gap: 12px;
    z-index: 90;
  }

  .settings-popover.open {
    display: flex;
  }

  [data-theme="dark"] .settings-popover {
    background: rgba(18, 21, 30, 0.88);
    backdrop-filter: blur(26px) saturate(170%);
    -webkit-backdrop-filter: blur(26px) saturate(170%);
    border-color: rgba(226, 232, 240, 0.24);
  }

  [data-theme="light"] .settings-popover {
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(26px) saturate(170%);
    -webkit-backdrop-filter: blur(26px) saturate(170%);
    border-color: rgba(15, 23, 42, 0.18);
  }

  [data-theme="purple"] .settings-popover {
    background: rgba(18, 7, 38, 0.88);
    backdrop-filter: blur(26px) saturate(185%);
    -webkit-backdrop-filter: blur(26px) saturate(185%);
    border-color: rgba(192, 132, 252, 0.36);
  }

  .settings-section {
    display: flex;
    flex-direction: column;
    gap: 7px;
  }

  .settings-label {
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
  }

  .settings-tools {
    display: flex;
    flex-direction: column;
    gap: 5px;
  }

  .settings-tool-btn {
    width: 100%;
    text-align: left;
    padding: 7px 10px;
    border-radius: 7px;
    border: 1px solid var(--border);
    background: var(--bg-surface);
    color: var(--text-soft);
    font-family: var(--font-sans);
    font-size: 12px;
    font-weight: 500;
    display: flex;
    align-items: center;
    justify-content: space-between;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .settings-tool-btn:hover {
    border-color: var(--border-strong);
    color: var(--text);
    background: var(--bg-hover);
  }

  /* ── THREAD & MESSAGES ─────────────────────────────────── */
  .thread-wrap {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    padding: 28px 24px 16px;
    scroll-behavior: smooth;
  }

  .thread-inner {
    width: 100%;
    max-width: 820px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .empty-state {
    margin: 32px auto 16px;
    max-width: 640px;
    width: 100%;
    text-align: left;
  }

  .empty-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-family: var(--font-mono);
    font-size: 10.5px;
    color: var(--accent);
    background: var(--accent-dim);
    border: 1px solid var(--border-accent);
    padding: 3px 10px;
    border-radius: 999px;
    margin-bottom: 10px;
  }

  .empty-title {
    margin: 0 0 6px;
    font-family: var(--font-display);
    font-size: 24px;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--text);
  }

  .empty-sub {
    margin: 0 0 14px;
    color: var(--muted);
    font-size: 13.5px;
    line-height: 1.5;
  }

  .frank-hero {
    margin: 0 0 14px;
    padding: 10px 14px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: var(--bg-surface);
    display: flex;
    flex-direction: column;
    gap: 8px;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
  }

  [data-theme="purple"] .frank-hero {
    background: rgba(18, 7, 38, 0.54);
    backdrop-filter: blur(22px) saturate(175%);
    -webkit-backdrop-filter: blur(22px) saturate(175%);
    border-color: rgba(192, 132, 252, 0.34);
    box-shadow: 0 12px 34px rgba(8, 2, 20, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.14);
  }

  .frank-hero-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
  }

  .frank-hero-kicker {
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--text);
  }

  .frank-hero-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 10px;
    padding-top: 10px;
    padding-bottom: 10px;
    border-top: 1px solid var(--border);
    border-bottom: 1px solid var(--border);
  }

  .frank-hero-cell {
    display: flex;
    flex-direction: column;
    gap: 3px;
    min-width: 0;
  }

  .frank-hero-k {
    font-family: var(--font-mono);
    font-size: 9.5px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
  }

  .frank-hero-v {
    font-family: var(--font-mono);
    font-size: 12.5px;
    font-weight: 700;
    color: var(--text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .frank-hero-reason {
    font-size: 12px;
    color: var(--text-soft);
    line-height: 1.45;
  }

  @media (max-width: 640px) {
    .frank-hero-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  .starter-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }

  .starter-card {
    text-align: left;
    padding: 13px 15px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: var(--bg-surface);
    color: var(--text);
    cursor: pointer;
    transition: border-color 0.15s ease, transform 0.15s ease, background 0.15s ease;
  }

  .starter-card:hover {
    border-color: var(--border-accent);
    background: var(--bg-elevated);
    transform: translateY(-1px);
  }

  .starter-k {
    font-family: var(--font-mono);
    font-size: 10.5px;
    color: var(--accent);
    margin-bottom: 4px;
  }

  .starter-t {
    font-size: 13px;
    font-weight: 600;
    color: var(--text);
  }

  .msg {
    display: flex;
    flex-direction: column;
    gap: 8px;
    animation: msgIn 0.18s ease-out;
    position: relative;
  }

  @keyframes msgIn {
    from { opacity: 0; transform: translateY(4px); }
    to { opacity: 1; transform: translateY(0); }
  }

  .msg.user {
    align-self: flex-end;
    max-width: min(78%, 640px);
    min-width: 180px;
    background: var(--user-bg);
    border: 1px solid var(--border-strong);
    border-radius: 14px 14px 3px 14px;
    padding: 11px 15px 12px;
    color: var(--text);
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.18);
  }

  .msg.assistant {
    align-self: stretch;
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--border-accent);
    border-radius: 12px;
    padding: 13px 18px 15px;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.14);
  }

  .msg-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding-bottom: 6px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    margin-bottom: 2px;
  }

  [data-theme="light"] .msg-head {
    border-bottom-color: rgba(15, 23, 42, 0.07);
  }

  .msg-time {
    font-family: var(--font-mono);
    font-size: 10px;
    color: var(--muted);
    font-weight: 500;
  }

  .msg-files-row {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 6px;
  }

  .sent-file-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-family: var(--font-mono);
    font-size: 10.5px;
    padding: 2px 8px;
    border-radius: 6px;
    border: 1px solid var(--border-accent);
    background: var(--accent-dim);
    color: var(--text);
  }

  .meta-tag {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 600;
    color: var(--muted);
  }

  .meta-local { color: var(--green); }
  .meta-cloud { color: var(--accent); }
  .meta-auto  { color: var(--amber); }
  .meta-error { color: var(--red); }

  .msg-copy-btn {
    border: 1px solid var(--border);
    background: var(--bg-surface);
    color: var(--muted);
    border-radius: 5px;
    padding: 2px 8px;
    font-family: var(--font-mono);
    font-size: 10.5px;
    cursor: pointer;
  }

  .msg-copy-btn:hover {
    color: var(--text);
    border-color: var(--border-strong);
  }

  .reasoning-box {
    border: 1px solid var(--border);
    background: var(--bg-surface);
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 12.5px;
  }

  .reasoning-box summary {
    cursor: pointer;
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--muted);
    user-select: none;
  }

  .reasoning-content {
    margin-top: 8px;
    padding-top: 8px;
    border-top: 1px solid var(--border);
    font-family: var(--font-mono);
    font-size: 11.5px;
    color: var(--text-soft);
    white-space: pre-wrap;
    line-height: 1.5;
  }

  /* Markdown styles */
  .md-body {
    color: var(--text);
    font-size: 14px;
    line-height: 1.65;
    word-break: break-word;
  }

  .md-body p { margin: 0 0 10px; }
  .md-body p:last-child { margin-bottom: 0; }
  .md-body h1, .md-body h2, .md-body h3 {
    margin: 14px 0 8px;
    font-weight: 700;
    letter-spacing: -0.015em;
  }
  .md-body h1 { font-size: 18px; }
  .md-body h2 { font-size: 16px; }
  .md-body h3 { font-size: 14.5px; }
  .md-body ul, .md-body ol { margin: 6px 0 10px; padding-left: 20px; }
  .md-body li { margin: 3px 0; }
  .md-body blockquote {
    margin: 8px 0;
    padding: 6px 12px;
    border-left: 2px solid var(--border-strong);
    color: var(--text-soft);
    background: rgba(255, 255, 255, 0.02);
  }
  .md-body code {
    font-family: var(--font-mono);
    font-size: 12.5px;
    padding: 1.5px 5px;
    border-radius: 5px;
    background: var(--code-bg);
    border: 1px solid var(--border);
  }
  .md-body pre {
    position: relative;
    margin: 10px 0;
    border-radius: 9px;
    border: 1px solid var(--border);
    background: var(--code-bg);
    overflow: hidden;
  }
  .code-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 6px 12px;
    background: rgba(255, 255, 255, 0.03);
    border-bottom: 1px solid var(--border);
    font-family: var(--font-mono);
    font-size: 10.5px;
    color: var(--muted);
  }
  .code-copy {
    border: 1px solid var(--border);
    background: transparent;
    color: var(--text-soft);
    border-radius: 4px;
    padding: 2px 7px;
    font-family: var(--font-mono);
    font-size: 10px;
    cursor: pointer;
  }
  .code-copy:hover { color: var(--text); border-color: var(--border-strong); }
  .md-body pre code {
    display: block;
    border: none;
    background: transparent;
    padding: 12px 14px;
    overflow-x: auto;
    line-height: 1.5;
  }

  /* Dual Arena Split Grid */
  .arena-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
  }

  .arena-col {
    border: 1px solid var(--border);
    border-radius: 10px;
    background: var(--bg-surface);
    padding: 12px 14px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    min-width: 0;
  }

  .arena-keep-btn {
    align-self: flex-start;
    height: 28px;
    padding: 0 12px;
    border-radius: 6px;
    border: 1px solid var(--border-accent);
    background: var(--accent-dim);
    color: var(--text);
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
  }

  /* ── FLOATING COMPOSER DOCK ────────────────────────────── */
  .composer-region {
    padding: 8px 24px 20px;
    flex-shrink: 0;
  }

  .composer-card {
    width: 100%;
    max-width: 820px;
    margin: 0 auto;
    border-radius: 14px;
    border: 1px solid var(--border-strong);
    background: var(--bg-surface);
    box-shadow: var(--shadow-lg);
    overflow: hidden;
    transition: border-color 0.16s ease;
  }

  .composer-card:focus-within {
    border-color: var(--border-accent);
  }

  .composer-card.drag-over {
    border-color: var(--accent);
    background: var(--bg-elevated);
  }

  .radar-strip {
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 8px 14px;
    border-bottom: 1px solid var(--border);
    background: rgba(0, 0, 0, 0.22);
    font-family: var(--font-mono);
    font-size: 10.5px;
    color: var(--muted);
    transition: background 0.25s ease, border-color 0.25s ease;
  }

  .radar-strip.frank-pulse {
    background: var(--accent-dim);
    border-bottom-color: var(--border-accent);
  }

  .frank-summary-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    min-width: 0;
  }

  .frank-summary-main {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
    overflow: hidden;
  }

  .frank-tag {
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.08em;
    padding: 2px 6px;
    border-radius: 4px;
    border: 1px solid var(--border-strong);
    color: var(--text);
    background: var(--bg-surface);
    flex-shrink: 0;
  }

  #frank-summary-text {
    font-family: var(--font-sans);
    font-size: 12px;
    font-weight: 500;
    color: var(--text-soft);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .frank-summary-actions {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
  }

  .btn-math-toggle {
    height: 20px;
    padding: 0 7px;
    border-radius: 4px;
    border: 1px solid var(--border);
    background: transparent;
    color: var(--muted);
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .btn-math-toggle:hover,
  .btn-math-toggle.active {
    border-color: var(--border-strong);
    color: var(--text);
    background: var(--bg-surface);
  }

  .radar-items {
    display: flex;
    align-items: center;
    gap: 14px;
    flex-wrap: wrap;
  }

  .radar-items.radar-math-drawer {
    display: none;
    padding-top: 6px;
    border-top: 1px solid var(--border);
  }

  .radar-items.radar-math-drawer.open {
    display: flex;
  }

  .radar-metric {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .radar-metric b {
    color: var(--text-soft);
    font-weight: 600;
  }

  #frank-telemetry-chip {
    padding: 1px 6px;
    border-radius: 5px;
    border: 1px solid transparent;
    transition: border-color 0.25s ease, background 0.25s ease;
  }

  #frank-telemetry-chip.frank-pulse {
    border-color: var(--border-accent);
    background: var(--accent-dim);
  }

  .radar-bar-track {
    width: 48px;
    height: 4px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.09);
    overflow: hidden;
  }

  #rad-mlp-bar {
    height: 100%;
    width: 24%;
    background: var(--accent);
    transition: width 0.22s ease;
  }

  .attach-row {
    display: none;
    flex-wrap: wrap;
    gap: 6px;
    padding: 8px 14px 0;
  }

  .attach-row.visible {
    display: flex;
  }

  .attach-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 9px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: var(--bg-elevated);
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--text-soft);
  }

  .attach-chip button {
    border: none;
    background: transparent;
    color: var(--muted);
    cursor: pointer;
    font-size: 13px;
    padding: 0 2px;
  }

  .attach-chip button:hover { color: var(--red); }

  #prompt-input {
    width: 100%;
    min-height: 54px;
    max-height: 190px;
    resize: none;
    border: none;
    outline: none;
    background: transparent;
    color: var(--text);
    padding: 12px 16px 8px;
    font-family: var(--font-sans);
    font-size: 14px;
    line-height: 1.5;
  }

  #prompt-input::placeholder {
    color: var(--muted);
  }

  .composer-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 12px 10px;
    gap: 10px;
  }

  .footer-left, .footer-right {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .tool-pill {
    height: 30px;
    padding: 0 10px;
    border-radius: 7px;
    border: 1px solid var(--border);
    background: var(--bg-elevated);
    color: var(--text-soft);
    font-size: 12px;
    font-weight: 500;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    transition: all 0.14s ease;
  }

  .tool-pill:hover {
    border-color: var(--border-accent);
    background: var(--accent-dim);
    color: var(--text);
    transform: translateY(-1px);
    box-shadow: 0 2px 10px rgba(56, 189, 248, 0.18);
  }

  .tool-pill.arena-active {
    border-color: var(--border-accent);
    background: var(--accent-dim);
    color: var(--text);
  }

  .btn-send {
    height: 34px;
    padding: 0 18px;
    border-radius: 8px;
    border: 1px solid var(--border-accent);
    background: var(--accent);
    color: #06090f;
    font-family: var(--font-sans);
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: 0.01em;
    cursor: pointer;
    transition: transform 0.16s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.18s ease, background 0.18s ease, border-color 0.18s ease, color 0.18s ease, filter 0.15s ease;
  }

  [data-theme="light"] .vram-track,
  [data-theme="light"] .radar-bar-track {
    background: rgba(0, 0, 0, 0.10);
  }

  [data-theme="light"] .radar-strip {
    background: rgba(0, 0, 0, 0.04);
  }

  [data-theme="dark"] .btn-send {
    background: linear-gradient(135deg, #f8fafc 0%, #cbd5e1 100%);
    color: #090b10;
    border-color: rgba(248, 250, 252, 0.75);
    box-shadow: 0 4px 18px rgba(226, 232, 240, 0.16);
  }

  [data-theme="light"] .btn-send {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    color: #ffffff;
    border-color: rgba(15, 23, 42, 0.72);
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.18);
  }

  [data-theme="purple"] .btn-send {
    background: linear-gradient(135deg, #c084fc 0%, #9333ea 55%, #e879f9 100%);
    color: #ffffff;
    border-color: rgba(232, 121, 249, 0.75);
    box-shadow: 0 0 22px rgba(192, 132, 252, 0.42);
  }

  .btn-send:hover:not(:disabled),
  .btn-send:focus-visible:not(:disabled) {
    background: linear-gradient(135deg, #38bdf8 0%, #818cf8 55%, #c084fc 100%) !important;
    color: #030712 !important;
    border-color: #7dd3fc !important;
    transform: translateY(-2px) scale(1.03);
    box-shadow: 0 0 24px rgba(56, 189, 248, 0.72), 0 6px 18px rgba(0, 0, 0, 0.38) !important;
    filter: brightness(1.06);
  }
  .btn-send:active:not(:disabled) {
    transform: translateY(0) scale(0.99);
  }
  .btn-send:disabled { opacity: 0.45; cursor: not-allowed; }

  .btn-stop {
    display: none;
    height: 32px;
    padding: 0 14px;
    border-radius: 8px;
    border: 1px solid rgba(248, 113, 113, 0.4);
    background: rgba(248, 113, 113, 0.14);
    color: var(--red);
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }

  /* ── COMMAND PALETTE MODAL ─────────────────────────────── */
  .cmd-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.65);
    backdrop-filter: blur(6px);
    display: none;
    align-items: flex-start;
    justify-content: center;
    padding-top: 10vh;
    z-index: 90;
  }

  .cmd-backdrop.open {
    display: flex;
  }

  .cmd-dialog {
    width: min(560px, 92vw);
    border-radius: 14px;
    border: 1px solid var(--border-strong);
    background: var(--bg-surface);
    box-shadow: var(--shadow-lg);
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }

  .cmd-search-wrap {
    padding: 12px 14px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 10px;
  }

  #cmd-search {
    flex: 1;
    border: none;
    outline: none;
    background: transparent;
    color: var(--text);
    font-family: var(--font-sans);
    font-size: 14px;
  }

  .cmd-list {
    max-height: 360px;
    overflow-y: auto;
    padding: 6px;
  }

  .cmd-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 9px 12px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 13px;
    color: var(--text-soft);
  }

  .cmd-item:hover,
  .cmd-item.selected {
    background: var(--bg-active);
    color: var(--text);
  }

  .cmd-group {
    font-family: var(--font-mono);
    font-size: 10px;
    color: var(--muted);
    padding: 1px 6px;
    border: 1px solid var(--border);
    border-radius: 4px;
  }

  /* Carbon Vault — Sovereign Capsules, Merkle Timeline & Zero-Trust Verifier */
  .cv-split-grid {
    display: grid;
    grid-template-columns: 1.05fr 1fr;
    gap: 14px;
    align-items: start;
  }
  @media (max-width: 1120px) {
    .cv-split-grid {
      grid-template-columns: 1fr;
    }
  }
  .cv-chk-chain {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-top: 8px;
  }
  .cv-chk-step {
    padding: 9px 11px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--code-bg);
    display: flex;
    flex-direction: column;
    gap: 4px;
    font-family: var(--font-mono);
    font-size: 11px;
  }
  .cv-chk-step.gate-step {
    border-color: var(--border-accent);
    background: var(--accent-dim);
  }
  .cv-hash-line {
    font-size: 10px;
    color: var(--muted);
    word-break: break-all;
  }
  .cv-check-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 10px;
    padding: 7px 10px;
    border-radius: 7px;
    border: 1px solid var(--border);
    background: var(--bg-surface);
    font-family: var(--font-mono);
    font-size: 11px;
  }
  .cv-check-pass {
    color: var(--text);
    border-color: var(--border-strong);
  }
  .cv-check-fail {
    color: var(--red);
    border-color: var(--red);
    background: rgba(255, 42, 95, 0.08);
  }
  .cv-json-editor {
    width: 100%;
    min-height: 190px;
    max-height: 300px;
    resize: vertical;
    padding: 10px 12px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--code-bg);
    color: var(--text-soft);
    font-family: var(--font-mono);
    font-size: 11px;
    line-height: 1.45;
    outline: none;
  }
  .cv-json-editor:focus {
    border-color: var(--border-accent);
    color: var(--text);
  }
  .thread-gate-card {
    padding: 12px 14px;
    border-radius: 10px;
    border: 1px solid var(--border-accent);
    background: var(--bg-elevated);
    display: flex;
    flex-direction: column;
    gap: 8px;
    font-size: 12.5px;
  }
  .tool-pill.gate-armed {
    border-color: var(--border-accent);
    background: var(--bg-active);
    color: var(--text);
    font-weight: 700;
  }

  /* Toast / Send & Receive Notifications */
  #toast {
    position: fixed;
    top: 64px;
    right: 24px;
    z-index: 140;
    padding: 10px 15px;
    border-radius: 10px;
    border: 1px solid var(--border-strong);
    background: var(--bg-elevated);
    color: var(--text);
    font-size: 12.5px;
    font-weight: 600;
    box-shadow: var(--shadow-lg), 0 0 20px rgba(56, 189, 248, 0.18);
    opacity: 0;
    pointer-events: none;
    transform: translateY(-8px);
    transition: opacity 0.18s ease, transform 0.18s ease, border-color 0.18s ease;
    max-width: min(420px, 88vw);
  }

  #toast.toast-send {
    border-color: var(--amber);
    box-shadow: var(--shadow-lg), 0 0 18px rgba(251, 191, 36, 0.25);
  }

  #toast.toast-recv {
    border-color: var(--green);
    box-shadow: var(--shadow-lg), 0 0 20px rgba(52, 211, 153, 0.28);
  }

  #toast.toast-err {
    border-color: var(--red);
    box-shadow: var(--shadow-lg), 0 0 20px rgba(248, 113, 113, 0.28);
  }

  #toast.show {
    opacity: 1;
    transform: translateY(0);
  }

  @media (max-width: 900px) {
    .sidebar {
      position: fixed;
      left: 0;
      top: 0;
      box-shadow: var(--shadow-lg);
    }
    body.sidebar-collapsed .sidebar,
    .sidebar.collapsed {
      margin-left: 0;
      transform: translateX(-105%);
      opacity: 0;
      pointer-events: none;
    }
    .starter-grid, .arena-grid {
      grid-template-columns: 1fr;
    }
    .cmd-trigger span.hide-sm { display: none; }
  }
</style>
</head>
<body>
<canvas id="quantum-canvas"></canvas>

<div class="studio-shell">
  <!-- LEFT NAVIGATION & TELEMETRY RAIL -->
  <aside class="sidebar" id="sidebar">
    <div class="brand-header">
      <div class="brand-lockup">
        <span class="brand-title">Jupiter Studio</span>
      </div>
      <span class="brand-ver">v2.3.0</span>
    </div>

    <div class="rail-actions">
      <button class="btn-new-session" id="btn-new-session" onclick="newSession()">
        <span>+ New Operation</span>
      </button>

      <div class="rail-tabs" role="tablist">
        <button class="rail-tab active" id="tab-sessions" onclick="switchRailTab('sessions')">Operations</button>
        <button class="rail-tab" id="tab-workspace" onclick="switchRailTab('workspace')">Files</button>
        <button class="rail-tab" id="tab-memory" onclick="switchRailTab('memory')">Frank</button>
      </div>
    </div>

    <!-- Pane 1: Persistent SQLite Chat History -->
    <div class="rail-pane active" id="pane-sessions">
      <div class="session-scroll" id="session-list">
        <div style="padding:18px 10px; color:var(--muted); font-size:12px;">Loading session history...</div>
      </div>
    </div>

    <!-- Pane 2: Sent Files Archive & Workspace Files -->
    <div class="rail-pane" id="pane-workspace">
      <div class="ws-toolbar" id="sent-files-panel" style="border-bottom:1px solid var(--border); padding-bottom:8px;">
        <div class="ws-header-row">
          <span style="font-weight:700; color:var(--text);">Sent in Chats</span>
          <span class="branch-pill" id="sent-files-count">0 saved</span>
        </div>
        <div id="sent-files-archive" style="max-height:110px; overflow-y:auto; display:flex; flex-direction:column; gap:4px; font-size:11px; color:var(--muted);">
          <div>No files sent in chats yet.</div>
        </div>
      </div>
      <div class="ws-toolbar">
        <div class="ws-header-row">
          <span id="ws-file-count">0 files</span>
          <span class="branch-pill" id="ws-branch">main</span>
        </div>
        <input class="ws-input" id="ws-filter-input" type="text" placeholder="Filter repo files..." oninput="renderWorkspaceFileList()" />
        <div class="ws-btn-row">
          <button class="btn-mini" onclick="selectCoreFiles()">Core Files</button>
          <button class="btn-mini" onclick="exportCopilotBundle()">Copilot Bundle</button>
        </div>
      </div>
      <div class="ws-file-scroll" id="workspace-file-list">
        <div style="padding:12px 6px; color:var(--muted); font-size:11.5px;">Indexing workspace...</div>
      </div>
    </div>

    <!-- Pane 3: FrankHub — Memory Vault, EWC Training & Anti-Forgetting Audit -->
    <div class="rail-pane" id="pane-memory">
      <div class="ws-toolbar">
        <div class="ws-header-row" style="margin-bottom:2px;">
          <span style="font-weight:700; color:var(--text); letter-spacing:0.02em;">FrankHub</span>
          <span class="branch-pill" id="frank-hub-badge" title="Frank-v1 Built-In Neural Helper">Frank-v1 · 0 MB VRAM</span>
        </div>
        <div style="font-size:11px; color:var(--muted); line-height:1.35; margin-bottom:2px;">Where Frank learns — Memory Vault, EWC replay &amp; audits.</div>
        <div class="ws-btn-row">
          <button class="btn-mini" id="btn-reclaim-vram" onclick="reclaimVramNow()">Free VRAM &amp; RAM</button>
          <button class="btn-mini" id="btn-train-ewc" onclick="trainContinualModel()">Train Frank</button>
        </div>
        <button class="btn-mini" id="btn-audit-ewc" onclick="runAntiForgettingAudit()" style="width:100%;">Audit Frank (Anti-Forgetting Self-Test)</button>
        <div class="mem-stat-row">
          <div><span style="color:var(--muted);">ENERGY</span> <b id="mem-wh-saved">0.0 Wh</b></div>
          <div><span style="color:var(--muted);">EWC</span> <b id="mem-ewc-status">0 ep</b></div>
        </div>
        <div id="mem-audit-box" style="display:none; padding:7px 9px; border-radius:7px; border:1px solid var(--border-accent); background:var(--accent-dim); font-family:var(--font-mono); font-size:10.5px; color:var(--text);"></div>
        <input class="ws-input" id="mem-topic-input" type="text" placeholder="Memory topic (e.g. hardware, goal)..." />
        <div style="display:flex; gap:6px;">
          <input class="ws-input" id="mem-content-input" type="text" placeholder="Install persistent memory fact..." onkeydown="if(event.key==='Enter') installMemoryFact();" />
          <button class="btn-mini" style="padding:0 10px; white-space:nowrap;" onclick="installMemoryFact()">Pin</button>
        </div>
        <div style="display:flex; gap:6px;">
          <select class="ws-input" id="frank-teach-intent" style="width:108px; padding:0 6px;">
            <option value="fast_code">fast_code</option>
            <option value="architecture">architecture</option>
            <option value="large_design">large_design</option>
            <option value="cheap_bg">cheap_bg</option>
            <option value="vram_reclaim">vram_reclaim</option>
            <option value="memory_pin">memory_pin</option>
          </select>
          <input class="ws-input" id="frank-teach-input" type="text" placeholder="Teach Frank phrasing..." onkeydown="if(event.key==='Enter') teachFrank();" />
          <button class="btn-mini" style="padding:0 8px; white-space:nowrap;" onclick="teachFrank()">Teach</button>
        </div>
      </div>
      <div class="session-scroll" id="memory-fact-list">
        <div style="padding:12px 6px; color:var(--muted); font-size:11.5px;">No persistent memories pinned yet.</div>
      </div>
    </div>

    <!-- Compact Workstation & Policy Telemetry Dock -->
    <div class="telemetry-dock">
      <div class="tel-head">
        <span class="tel-title">System Health</span>
        <div style="display:flex; align-items:center; gap:6px; flex-shrink:0;">
          <button class="btn-free-vram" onclick="reclaimVramNow()" title="Unload idle local models & free RAM/VRAM">Free VRAM</button>
          <span class="health-pill" id="hw-health">98 / A+</span>
        </div>
      </div>
      <div class="hw-gpu-line" id="hw-gpu">Detecting local silicon...</div>
      <div class="hw-vram-line" id="hw-vram">0 / 0 MB</div>
      <div class="vram-track"><div class="vram-fill" id="hw-vram-bar"></div></div>
      <div class="tel-grid">
        <div class="tel-cell">
          <span class="tel-k">Gate</span>
          <span class="tel-v" id="pol-gate">HYDRA</span>
        </div>
        <div class="tel-cell">
          <span class="tel-k">VRAM Saved</span>
          <span class="tel-v" id="pol-vram">0 GB</span>
        </div>
        <div class="tel-cell">
          <span class="tel-k">Cards</span>
          <span class="tel-v" id="pol-cards">0</span>
        </div>
      </div>
    </div>
  </aside>

  <!-- MAIN WORKSPACE STAGE -->
  <main class="stage">
    <header class="topbar">
      <div class="topbar-left">
        <button class="icon-btn" id="btn-toggle-sidebar" onclick="toggleSidebar()" title="Collapse or expand sidebar" aria-expanded="true">Sidebar</button>

        <div class="target-group">
          <select id="target-selector" onchange="onTargetChange()">
            <option value="auto:d3" selected>Frank: Auto (Routes by Intent &amp; Hardware)</option>
            <optgroup label="Jupiter Studio Built-In Helper (0 MB VRAM)" id="opt-studio">
              <option value="studio:frank">Frank-v1 (Built-In EWC Helper Neural Net · Always Offline-Ready)</option>
            </optgroup>
            <optgroup label="AMD Token Lab Cloud (Zero VRAM · Free Grant)" id="opt-tokenlab">
              <option value="cloud:Gemma-4-31B-IT">Gemma-4-31B-IT (Large Design Docs &amp; Vision)</option>
              <option value="cloud:Qwen3.8-27B">Qwen3.8-27B (Code &amp; Surgical Diffs)</option>
              <option value="cloud:DeepSeek-V4.1-Flash">DeepSeek-V4.1-Flash (Architecture Reviews &amp; Logs)</option>
              <option value="cloud:MiniCPM5-2B">MiniCPM5-2B (Cheap Background Tasks)</option>
              <option value="cloud:MiniCPM-V-4.7-35B-A3B">MiniCPM-V-4.7-35B-A3B (Multimodal MoE · Token Lab)</option>
              <option value="cloud:MiniCPM-V-4.7-1B">MiniCPM-V-4.7-1B (Edge Vision 1B · Token Lab)</option>
            </optgroup>
            <optgroup label="Groq Cloud (Free Tier LPU · Ultra-Fast)" id="opt-groq">
              <option value="groq:llama-3.3-70b-versatile">Llama-3.3-70B-Versatile (Groq Fast Coding)</option>
              <option value="groq:qwen/qwen3-32b">Qwen3-32B (Groq Reasoning)</option>
              <option value="groq:qwen/qwen3.8-27b">Qwen3.8-27B (Groq Agents &amp; Code)</option>
              <option value="groq:openai/gpt-oss-120b">GPT-OSS-120B (Open-Weight 120B on Groq LPU)</option>
              <option value="groq:openai/gpt-oss-20b">GPT-OSS-20B (Open-Weight 20B Fast LPU)</option>
              <option value="groq:meta-llama/llama-4-maverick-17b-128e-instruct">Llama-4-Maverick-17B-128E (Multimodal MoE)</option>
              <option value="groq:meta-llama/llama-4-scout-17b-16e-instruct">Llama-4-Scout-17B-16E (Fast Vision &amp; Code)</option>
              <option value="groq:deepseek-r1-distill-llama-70b">DeepSeek-R1-Distill-Llama-70B (Groq Reasoning)</option>
              <option value="groq:gemma2-9b-it">Gemma-2-9B-IT (Groq Compact)</option>
              <option value="groq:llama-3.1-8b-instant">Llama-3.1-8B-Instant (Groq Background)</option>
            </optgroup>
            <optgroup label="NVIDIA NIM Free Developer Cloud" id="opt-nvidia">
              <option value="nv:deepseek-ai/deepseek-r1">DeepSeek-R1 671B (NVIDIA NIM Free Tier)</option>
              <option value="nv:deepseek-ai/deepseek-v3">DeepSeek-V3 685B MoE (NVIDIA NIM Free Tier)</option>
              <option value="nv:meta/llama-3.1-405b-instruct">Llama-3.1-405B-Instruct (NVIDIA NIM Flagship)</option>
              <option value="nv:meta/llama-3.3-70b-instruct">Llama-3.3-70B-Instruct (NVIDIA NIM)</option>
              <option value="nv:nvidia/llama-3.1-nemotron-ultra-253b-v1">Nemotron-Ultra-253B (NVIDIA NIM Reasoning)</option>
              <option value="nv:nvidia/llama-3.3-nemotron-super-49b-v1">Nemotron-Super-49B (NVIDIA NIM)</option>
              <option value="nv:qwen/qwen2.5-coder-32b-instruct">Qwen-2.5-Coder-32B (NVIDIA NIM Code)</option>
              <option value="nv:qwen/qwen2.5-72b-instruct">Qwen-2.5-72B-Instruct (NVIDIA NIM)</option>
              <option value="nv:qwen/qwen-3-235b-a22b">Qwen3-235B-A22B MoE (NVIDIA NIM)</option>
              <option value="nv:mistralai/mistral-large-2-instruct">Mistral-Large-2-Instruct (via NVIDIA NIM Free)</option>
              <option value="nv:mistralai/codestral-22b-instruct-v0.1">Codestral-22B (via NVIDIA NIM Free)</option>
              <option value="nv:google/gemma-3-27b-it">Gemma-3-27B-IT (via NVIDIA NIM Free)</option>
              <option value="nv:microsoft/phi-4-multimodal-instruct">Phi-4-Multimodal-Instruct (NVIDIA NIM)</option>
              <option value="nv:qwen/qwen2.5-7b-instruct">Qwen-2.5-7B (NVIDIA NIM Fast)</option>
            </optgroup>
            <optgroup label="Google Gemini Free Tier API (GEMINI_API_KEY)" id="opt-gemini">
              <option value="gemini:gemini-4-argon">Gemini 4 Argon (Flagship Reasoning · 1M Context)</option>
              <option value="gemini:gemini-3.8-flash">Gemini 3.8 Flash (Fast Coding &amp; Agents)</option>
              <option value="gemini:gemini-3.6-flash">Gemini 3.6 Flash (Balanced Multimodal)</option>
              <option value="gemini:gemini-3.5-flash-lite">Gemini 3.5 Flash-Lite (High-Throughput &amp; Free Tier)</option>
              <option value="gemini:gemma-4-31b-it">Gemma 4 31B IT (Open Model · Gemini API)</option>
              <option value="gemini:gemma-3-27b-it">Gemma 3 27B IT (Open Model · Gemini API)</option>
              <option value="gemini:gemma-3-12b-it">Gemma 3 12B IT (Open Model · Gemini API)</option>
            </optgroup>
            <optgroup label="OpenRouter Free Models ($0.00 :free Tier)" id="opt-openrouter">
              <option value="openrouter:deepseek/deepseek-r1:free">DeepSeek-R1 671B (:free OpenRouter)</option>
              <option value="openrouter:deepseek/deepseek-chat-v3-0324:free">DeepSeek-V3 Chat (:free OpenRouter)</option>
              <option value="openrouter:qwen/qwen3-235b-a22b:free">Qwen3-235B-A22B MoE (:free OpenRouter)</option>
              <option value="openrouter:qwen/qwen-2.5-coder-32b-instruct:free">Qwen-2.5-Coder-32B (:free OpenRouter)</option>
              <option value="openrouter:meta-llama/llama-3.3-70b-instruct:free">Llama-3.3-70B-Instruct (:free OpenRouter)</option>
              <option value="openrouter:meta-llama/llama-4-maverick:free">Llama-4-Maverick (:free OpenRouter)</option>
              <option value="openrouter:google/gemma-3-27b-it:free">Gemma-3-27B-IT (:free OpenRouter)</option>
              <option value="openrouter:mistralai/mistral-small-3.1-24b-instruct:free">Mistral-Small-3.1-24B (:free OpenRouter)</option>
              <option value="openrouter:nvidia/llama-3.1-nemotron-ultra-253b-v1:free">Nemotron-Ultra-253B (:free OpenRouter)</option>
            </optgroup>
            <optgroup label="Cerebras Free Tier (Wafer-Scale Fast Inference)" id="opt-cerebras">
              <option value="cerebras:llama-3.3-70b">Llama-3.3-70B (Cerebras Free Tier)</option>
              <option value="cerebras:qwen-3-32b">Qwen-3-32B (Cerebras Free Tier)</option>
              <option value="cerebras:deepseek-r1-distill-llama-70b">DeepSeek-R1-Distill-70B (Cerebras Free Tier)</option>
              <option value="cerebras:llama3.1-8b">Llama-3.1-8B (Cerebras Background)</option>
            </optgroup>
            <optgroup label="Mistral Cloud (EU · Code &amp; Vision)" id="opt-mistral">
              <option value="mistral:codestral-latest">Codestral (Mistral Code · 256K)</option>
              <option value="mistral:mistral-medium-latest">Mistral Medium (Balanced · Vision · 262K)</option>
              <option value="mistral:mistral-small-latest">Mistral Small (Fast · Vision)</option>
              <option value="mistral:ministral-8b-latest">Ministral 8B (Lightweight · Vision)</option>
              <option value="mistral:open-mistral-nemo">Mistral Nemo 12B (Open Weight)</option>
            </optgroup>
            <optgroup label="OpenAI Cloud (OPENAI_API_KEY)" id="opt-openai">
              <option value="openai:gpt-4o-mini">gpt-4o-mini (OpenAI Fast &amp; Low Cost)</option>
              <option value="openai:gpt-4o">gpt-4o (OpenAI Flagship &amp; Vision)</option>
            </optgroup>
            <optgroup label="DigitalOcean Serverless (AMD MI300X)" id="opt-digitalocean">
              <option value="do:Qwen/Qwen2.5-Coder-32B-Instruct">Qwen-2.5-Coder-32B (MI300X)</option>
              <option value="do:meta-llama/Llama-3.3-70B-Instruct">Llama-3.3-70B (MI300X)</option>
            </optgroup>
            <optgroup label="AMD Lemonade Server (100% Free Local GGUF / NPU)" id="opt-lemonade">
              <option value="lemonade:Qwen3-4B-Instruct-2507-GGUF">Qwen3-4B-Instruct-2507-GGUF (Lemonade Local · 2.5 GB)</option>
              <option value="lemonade:Gemma-4-E2B-it-GGUF">Gemma-4-E2B-it-GGUF (Lemonade Vision · 4.1 GB)</option>
              <option value="lemonade:Llama-3.2-3B-Instruct-GGUF">Llama-3.2-3B-Instruct-GGUF (Lemonade Fast · 2.1 GB)</option>
            </optgroup>
            <optgroup label="DGX Spark / GB10 &amp; 32GB+ Unified Local ($0)" id="opt-spark">
              <option value="ollama:inkling-2-mini">inkling-2-mini (Thinking Machines 26B Looped MoE · 1M Ctx)</option>
              <option value="vllm:Qwen/Qwen3.8-Flash-Next">Qwen3.8-Flash-Next (Local vLLM :8000)</option>
              <option value="vllm:deepseek-ai/DeepSeek-V4.1-Flash">DeepSeek-V4.1-Flash (Local vLLM :8000)</option>
              <option value="flare:Qwen3.8-Flash-Next">Qwen3.8-Flash-Next (NVIDIA Flare :8080)</option>
              <option value="flare:DeepSeek-V4.1-Flash">DeepSeek-V4.1-Flash (NVIDIA Flare :8080)</option>
            </optgroup>
            <optgroup label="Local Models (100% Free Offline / Ollama RTX 3070)" id="opt-ollama">
              <option value="ollama:qwen3:8b">qwen3:8b (Qwen 3 8B · Best 8GB VRAM All-Rounder)</option>
              <option value="ollama:qwen2.5-coder:7b">qwen2.5-coder:7b (Local Coding Accuracy)</option>
              <option value="ollama:qwen2.5-coder:1.5b">qwen2.5-coder:1.5b (Ultra-Fast CPU/GPU)</option>
              <option value="ollama:deepseek-r1:8b">deepseek-r1:8b (DeepSeek R1 8B Reasoning)</option>
              <option value="ollama:deepseek-r1:7b">deepseek-r1:7b (DeepSeek R1 7B Reasoning)</option>
              <option value="ollama:llama3.1:8b">llama3.1:8b (Meta Llama 3.1 8B Instruct)</option>
              <option value="ollama:gemma4:12b">gemma4:12b (Gemma 4 12B · Ollama)</option>
              <option value="ollama:gemma4:26b">gemma4:26b (Gemma 4 Multimodal Local)</option>
              <option value="ollama:gemma3:12b">gemma3:12b (Gemma 3 12B Vision)</option>
              <option value="ollama:gemma3:4b">gemma3:4b (Gemma 3 4B Fast Vision)</option>
              <option value="ollama:mistral:7b">mistral:7b (Mistral 7B Instruct Local)</option>
              <option value="ollama:phi4:14b">phi4:14b (Microsoft Phi-4 14B Reasoning)</option>
              <option value="ollama:minicpm-v:8b">minicpm-v:8b (MiniCPM-V 8B Local Vision &amp; OCR)</option>
              <option value="ollama:llava:7b">llava:7b (LLaVA 7B Multimodal Vision)</option>
              <option value="ollama:bonsai-2:27b">bonsai-2:27b (PrismML Ternary 27B · Low VRAM)</option>
              <option value="ollama:raon-1-nano">raon-1-nano (Game-Loop 1.5B / 256K)</option>
              <option value="ollama:frank:latest">frank:latest (Modelfile.frank · Local Ollama)</option>
            </optgroup>
          </select>
        </div>
      </div>

      <div class="topbar-right">
        <div class="theme-switch" role="group" aria-label="Console Stage">
          <button class="theme-btn active" id="stage-btn-cc" onclick="switchStageView('control')">Mission Control</button>
          <button class="theme-btn" id="stage-btn-ops" onclick="switchStageView('ops')">Chat</button>
          <button class="theme-btn" id="stage-btn-vault" onclick="switchStageView('vault')">Carbon Vault</button>
          <button class="theme-btn" id="stage-btn-wayback" onclick="switchStageView('wayback')">Wayback</button>
          <button class="theme-btn" id="stage-btn-video" onclick="switchStageView('video')">Cloud Video</button>
          <button class="theme-btn" id="stage-btn-hf" onclick="switchStageView('hf')" style="display:none;">HF Models</button>
        </div>
        <div class="settings-wrap">
          <button class="btn-clear" id="btn-settings-menu" onclick="toggleSettingsMenu()" aria-expanded="false" aria-controls="settings-popover">Settings</button>
          <div class="settings-popover" id="settings-popover" role="menu">
            <div class="settings-section">
              <span class="settings-label">Appearance</span>
              <div class="theme-switch" role="group" aria-label="Studio Theme" style="width:100%; justify-content:space-between;">
                <button class="theme-btn" id="theme-light" onclick="setStudioTheme('light')" style="flex:1;">LIGHT</button>
                <button class="theme-btn active" id="theme-dark" onclick="setStudioTheme('dark')" style="flex:1;">DARK</button>
                <button class="theme-btn" id="theme-purple" onclick="setStudioTheme('purple')" style="flex:1;">PURPLE GLASS</button>
              </div>
            </div>
            <div class="settings-section">
              <span class="settings-label">Tools</span>
              <div class="settings-tools">
                <button class="settings-tool-btn" onclick="toggleSettingsMenu(false); openCommandPalette();">
                  <span>Command Palette</span>
                  <span class="kbd-hint">Ctrl+K</span>
                </button>
                <button class="settings-tool-btn" onclick="toggleSettingsMenu(false); switchStageView('vault');">
                  <span>Carbon Vault &amp; Zero-Trust Verifier</span>
                  <span class="kbd-hint">.jproof</span>
                </button>
                <button class="settings-tool-btn" id="btn-run-guide" onclick="toggleSettingsMenu(false); toggleModelRunHelper();">
                  <span>Model Run Guide</span>
                  <span class="kbd-hint">? Run</span>
                </button>
                <button class="settings-tool-btn" onclick="toggleSettingsMenu(false); openFrankHub();">
                  <span>FrankHub &amp; EWC Audit</span>
                  <span class="kbd-hint">Frank</span>
                </button>
              </div>
            </div>
          </div>
        </div>
        <button class="btn-clear" onclick="clearChat()">New</button>
      </div>
    </header>

    <div id="model-run-helper" style="display:none; padding:9px 16px; border-bottom:1px solid var(--border); background:var(--bg-surface); font-size:12px; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap;">
      <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap; min-width:0;">
        <span id="mrh-badge" style="font-family:var(--font-mono); font-size:10.5px; font-weight:700; padding:2px 7px; border-radius:999px; border:1px solid var(--border-accent); color:var(--accent); background:var(--accent-dim);">RUN GUIDE</span>
        <span id="mrh-text" style="color:var(--text-soft);"></span>
        <code id="mrh-cmd" style="display:none; font-family:var(--font-mono); font-size:11px; padding:2px 8px; border-radius:6px; background:var(--bg-elevated); border:1px solid var(--border); color:var(--text); user-select:all;"></code>
      </div>
      <div style="display:flex; align-items:center; gap:6px;">
        <button class="btn-mini" id="mrh-copy" style="display:none; padding:3px 9px;" onclick="copyModelRunCmd()">Copy Command</button>
        <button class="btn-mini" style="padding:3px 8px;" onclick="document.getElementById('model-run-helper').style.display='none'; manualRunHelperOpen=false;">Hide</button>
      </div>
    </div>

    <div id="recovery-banner" style="display:none; padding:9px 16px; border-bottom:1px solid var(--border-accent); background:var(--accent-dim); font-size:12px; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap;">
      <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap; min-width:0;">
        <span style="font-family:var(--font-mono); font-size:10.5px; font-weight:700; padding:2px 8px; border-radius:999px; border:1px solid var(--border-accent); color:var(--accent); background:var(--bg-surface);">CRASH RECOVERY</span>
        <div id="recovery-list" style="display:flex; align-items:center; gap:8px; flex-wrap:wrap; color:var(--text);"></div>
      </div>
      <button class="btn-mini" style="padding:3px 8px;" onclick="document.getElementById('recovery-banner').style.display='none';">Hide</button>
    </div>

    <section class="cc-wrap" id="control-centre-stage">
      <!-- TIER 0: Command Deck ("Operate AI, not Ask AI") -->
      <div class="cc-card" id="cc-command-deck" style="padding:10px 14px; background:var(--bg-rail); border-color:var(--border-accent);">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;">
          <span class="cc-title" style="font-size:11px; letter-spacing:0.12em;">COMMAND DECK · OBSERVE · OPERATE · VERIFY</span>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button class="btn-mini" onclick="document.getElementById('ops-live-objective')?.focus()">/route</button>
            <button class="btn-mini" onclick="loadControlCentre()">/audit</button>
            <button class="btn-mini" onclick="verifyControlLedger()">/verify</button>
            <button class="btn-mini" onclick="switchStageView('vault')">/capsule</button>
            <button class="btn-mini" onclick="switchStageView('wayback')">/wayback</button>
            <button class="btn-mini" onclick="switchStageView('ops')">/chat</button>
          </div>
        </div>
      </div>

      <!-- TIER 1: Hero Health, Active Engine, Spend & Latency Strip -->
      <div class="cc-card" style="background:var(--bg-rail); border-color:var(--border-strong);">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
            <span class="cc-title" style="font-size:13px; color:var(--text);">JUPITER OPERATING CENTRE · Observe · Operate · Verify</span>
            <span class="branch-pill">SEE WHAT HAPPENS BEHIND THE ANSWER</span>
            <span class="branch-pill" id="cc-health-badge">Probing...</span>
            <span class="branch-pill" id="cc-ledger-badge">Ledger Unverified</span>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button class="btn-mini" onclick="verifyControlLedger()">Verify Hash Chain</button>
            <button class="btn-mini" onclick="loadControlCentre()">Refresh</button>
          </div>
        </div>
        <div class="cc-kpi-strip">
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">System Health</span>
            <span class="cc-kpi-v" id="cc-kpi-health">--</span>
            <span id="cc-kpi-health-breakdown" style="font-family:var(--font-mono); font-size:10px; color:var(--muted); margin-top:2px;">Ledger -- · Plane -- · Prov -- · Brk --</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Operations Logged</span>
            <span class="cc-kpi-v" id="cc-kpi-ops">0</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Providers Online</span>
            <span class="cc-kpi-v" id="cc-kpi-providers">0 / 0 ready</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Active Router</span>
            <span class="cc-kpi-v" id="cc-kpi-model" style="font-size:15px;">auto:d3</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Cloud Spend Guard</span>
            <span class="cc-kpi-v">$0.00</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">CPU Gate Latency</span>
            <span class="cc-kpi-v" id="cc-kpi-latency">0.3 ms</span>
          </div>
        </div>
      </div>

      <!-- TIER 1B: Live Hardware Telemetry, Gauges & Sparklines -->
      <div class="cc-card" id="cc-live-telemetry-card">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">Live Hardware Telemetry &amp; Sparklines</span>
            <span class="branch-pill" id="telem-device-pill">Probing GPU...</span>
            <span class="branch-pill" id="telem-live-pill">Sample: --</span>
          </div>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button class="btn-mini active" id="btn-telem-poll" onclick="toggleTelemetryPolling()">Live Poll: ON</button>
            <button class="btn-mini" onclick="loadLiveTelemetry(true)">Sample Now</button>
          </div>
        </div>
        <div class="cc-kpi-strip" style="margin-bottom:10px; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr));" id="cc-capacity-strip">
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Compute Capacity</span>
            <span class="cc-kpi-v" id="cap-compute" style="font-size:14px;">READY</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Memory Capacity</span>
            <span class="cc-kpi-v" id="cap-memory" style="font-size:14px;">READY</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Model Capacity</span>
            <span class="cc-kpi-v" id="cap-model" style="font-size:14px;">READY</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Provider Capacity</span>
            <span class="cc-kpi-v" id="cap-provider" style="font-size:14px;">READY</span>
          </div>
        </div>
        <div class="telem-gauges">
          <div class="telem-panel" id="telem-vram-gauge">
            <div class="telem-panel-head">
              <span class="cc-kpi-k">GPU VRAM Allocation <span class="branch-pill" id="telem-vram-status" style="margin-left:4px;">GREEN</span></span>
              <span class="telem-big-val" id="telem-vram-pct">0%</span>
            </div>
            <div class="telem-gauge-track"><div class="telem-gauge-fill" id="telem-vram-bar"></div></div>
            <div style="font-family:var(--font-mono); font-size:11px; color:var(--text-soft);" id="telem-vram-sub">0 / 0 MB · Free: 0 MB</div>
          </div>
          <div class="telem-panel" id="telem-load-gauge">
            <div class="telem-panel-head">
              <span class="cc-kpi-k">GPU Compute Load &amp; Thermals <span class="branch-pill" id="telem-load-status" style="margin-left:4px;">GREEN</span></span>
              <span class="telem-big-val" id="telem-load-pct">0%</span>
            </div>
            <div class="telem-gauge-track"><div class="telem-gauge-fill" id="telem-load-bar"></div></div>
            <div style="font-family:var(--font-mono); font-size:11px; color:var(--text-soft);" id="telem-load-sub">Temp: -- °C · Power: -- W · Host RAM: --%</div>
          </div>
        </div>
        <div class="telem-sparks">
          <div class="telem-panel">
            <div class="telem-panel-head">
              <span class="cc-kpi-k">VRAM &amp; Load History</span>
              <span style="font-family:var(--font-mono); font-size:10.5px; color:var(--muted);" id="telem-gpu-spark-meta">0 samples</span>
            </div>
            <div class="telem-svg-box" id="telem-spark-gpu"></div>
          </div>
          <div class="telem-panel">
            <div class="telem-panel-head">
              <span class="cc-kpi-k">Token Throughput (tok/s)</span>
              <span style="font-family:var(--font-mono); font-size:10.5px; color:var(--muted);" id="telem-tps-meta">avg 0.0 · peak 0.0</span>
            </div>
            <div class="telem-svg-box" id="telem-spark-tps"></div>
          </div>
          <div class="telem-panel">
            <div class="telem-panel-head">
              <span class="cc-kpi-k">Latency Distribution</span>
              <span style="font-family:var(--font-mono); font-size:10.5px; color:var(--muted);" id="telem-lat-percentiles">p50 -- · p95 -- · p99 --</span>
            </div>
            <div class="telem-svg-box" id="telem-spark-lat"></div>
          </div>
        </div>
      </div>

      <!-- TIER 2: First-Class Universal Connector ("You don't migrate. You plug in.") -->
      <div class="cc-card" id="cc-universal-connector" style="border-color:var(--border-accent);">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">Connect Your Tools (10-Second Universal Connector)</span>
            <span class="branch-pill">ACP stdio + Registry</span>
            <span class="branch-pill">OpenAI /v1</span>
            <span class="branch-pill">Embeddings /v1/embeddings</span>
            <span class="branch-pill">Anthropic /v1/messages</span>
            <span class="branch-pill">MCP stdio</span>
          </div>
          <button class="btn-mini" onclick="copyConnectorSnippet()">Copy Config</button>
        </div>
        <div style="font-size:12px; color:var(--text-soft);">
          You don't migrate — you plug in. Connect Zed (ACP), JetBrains IDEs (ACP), Cursor, Claude, Open WebUI, Continue, or Python in 10 seconds at $0.00.
        </div>
        <div id="cc-connector-tabs" style="display:flex; gap:6px; flex-wrap:wrap;">
          <button class="btn-mini active" data-conn="cursor" onclick="selectConnectorTab('cursor', this)">Cursor</button>
          <button class="btn-mini" data-conn="zed_acp" onclick="selectConnectorTab('zed_acp', this)">Zed (ACP Native)</button>
          <button class="btn-mini" data-conn="jetbrains_acp" onclick="selectConnectorTab('jetbrains_acp', this)">JetBrains IDEs (ACP)</button>
          <button class="btn-mini" data-conn="claude" onclick="selectConnectorTab('claude', this)">Claude Code / Desktop</button>
          <button class="btn-mini" data-conn="openwebui" onclick="selectConnectorTab('openwebui', this)">Open WebUI</button>
          <button class="btn-mini" data-conn="continue" onclick="selectConnectorTab('continue', this)">Continue.dev (VS Code)</button>
          <button class="btn-mini" data-conn="python" onclick="selectConnectorTab('python', this)">Python &amp; Jupyter</button>
        </div>
        <pre id="cc-connector-snippet" style="margin:0; padding:11px 13px; border-radius:8px; background:var(--code-bg); border:1px solid var(--border); font-family:var(--font-mono); font-size:11px; color:var(--text); overflow-x:auto; line-height:1.5;"></pre>
      </div>

      <!-- TIER 3: Providers, Circuit Breakers & 5-Tier Sovereign Hardware Fabric -->
      <div class="cc-grid">
        <div class="cc-card">
          <div class="cc-card-head">
            <span class="cc-title">Resource Fabric</span>
          </div>
          <div id="cc-providers-grid" style="display:flex; flex-wrap:wrap; gap:6px;"></div>
        </div>

        <div class="cc-card">
          <div class="cc-card-head">
            <span class="cc-title">Circuit Breakers</span>
            <button class="btn-mini" onclick="resetCircuitBreakers()">Reset All</button>
          </div>
          <table class="cc-table">
            <thead>
              <tr><th>Resource</th><th>State</th><th>Failures</th><th>Action</th></tr>
            </thead>
            <tbody id="cc-breakers-body"></tbody>
          </table>
        </div>
      </div>

      <div class="cc-card">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">5-Tier Sovereign Hardware Fabric &amp; Boring Numbers</span>
            <span class="branch-pill" id="fab-rss-pill">Process RAM: -- MB</span>
            <span class="branch-pill" id="fab-vram-pill">Compute VRAM: 0.0 MB</span>
            <span class="branch-pill" id="fab-sysram-pill">Host RAM Free: -- MB</span>
            <span class="branch-pill" id="fab-wsl-pill">WSL2 Sidecar: Probing...</span>
          </div>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button class="btn-mini" id="btn-wsl-pin4" onclick="pinWslSidecar(4)" title="Write processors=4 into .wslconfig with automatic .bak backup">Fence WSL2 (4 Cores)</button>
            <button class="btn-mini" onclick="loadFabricTelemetry(true)">Probe Fabric</button>
          </div>
        </div>
        <div id="fab-mux-note" style="font-size:11.5px; color:var(--text-soft);">Probing CPU threads, GPU accelerators, and storage tiers...</div>
        <div style="overflow-x:auto;">
          <table class="cc-table">
            <thead>
              <tr><th>Volume</th><th>Label / FS</th><th>Tier</th><th>Free / Total</th><th>Recommended Role</th></tr>
            </thead>
            <tbody id="fab-storage-body"></tbody>
          </table>
        </div>
        <div id="fab-storage-recs" style="font-family:var(--font-mono); font-size:11px; color:var(--muted);"></div>
      </div>

      <!-- TIER 3B: AMD Developer Cloud (MI300X 192GB) Tunnel & Provisioning -->
      <div class="cc-card" id="cc-devcloud-card">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">AMD Developer Cloud · MI300X 192GB Tunnel (:8000)</span>
            <span class="branch-pill" id="dc-tunnel-pill">Tunnel: Probing...</span>
            <span class="branch-pill" id="dc-ssh-pill">SSH Key: Checking...</span>
          </div>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button class="btn-mini" onclick="copyDevCloudPubkey()">Copy SSH Pubkey</button>
            <button class="btn-mini" onclick="copyDevCloudCmd()">Copy Tunnel Cmd</button>
            <button class="btn-mini" onclick="loadDevCloudStatus()">Re-Probe :8000</button>
          </div>
        </div>
        <div style="font-family:var(--font-mono); font-size:11px; color:var(--text-soft);" id="dc-spec-line">
          Spec: gpu-mi300x1-192gb-devcloud · Image: amddeveloperclou-rocm102 · Region: atl1
        </div>
        <div style="font-family:var(--font-mono); font-size:11px; color:var(--muted);" id="dc-models-line">
          Run <code>./scripts/connect_amd_devcloud.sh &lt;DROPLET_IP&gt;</code> to forward MI300X vLLM (:8000) into Jupiter Studio.
        </div>
      </div>

      <!-- TIER 4: Explorable Operations Run Ledger, Gateway & Plugin Packs -->

      <div class="cc-grid">
        <div class="cc-card">
          <div class="cc-card-head">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
              <span class="cc-title">Failover Gateway (/v1) &amp; Prompt Cache</span>
              <span class="branch-pill" id="gw-cache-pill">Cache: 0 hits</span>
              <span class="branch-pill" id="gw-tokens-pill">0 tok saved</span>
            </div>
            <button class="btn-mini" onclick="clearGatewayCache()">Clear Cache</button>
          </div>
          <div style="font-family:var(--font-mono); font-size:11px; color:var(--text-soft);">
            OpenAI: <code>/v1/chat/completions</code> · Embeddings: <code>/v1/embeddings</code> · Anthropic: <code>/v1/messages</code> · Cooldowns: <span id="gw-cooldown-text">None active</span>
          </div>
          <div style="overflow-x:auto;">
            <table class="cc-table">
              <thead>
                <tr><th>Time</th><th>Requested</th><th>Resolved Route</th><th>Flags</th><th>Latency</th></tr>
              </thead>
              <tbody id="gw-events-body"></tbody>
            </table>
          </div>
        </div>

        <div class="cc-card">
          <div class="cc-card-head">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
              <span class="cc-title">User-Space Resource Shedder</span>
              <span class="branch-pill" id="win-res-reclaim-pill">Reclaimable: 0.0 MB</span>
            </div>
            <div style="display:flex; gap:6px; flex-wrap:wrap;">
              <button class="btn-mini" onclick="loadOsResources()">Scan Hogs</button>
              <button class="btn-mini" onclick="shedOsResource('all')">Quiet Mode</button>
            </div>
          </div>
          <div style="font-size:11.5px; color:var(--text-soft);">
            Opt-in allowlisted user-space background targets only (Widgets, Copilot overlay, Search UI cache, Game Bar, Steam WebHelper, idle Ollama VRAM). OS kernel &amp; IDE processes are denylist-protected.
          </div>
          <table class="cc-table">
            <thead>
              <tr><th>Target</th><th>Footprint</th><th>Action</th></tr>
            </thead>
            <tbody id="cc-win-resources-body"></tbody>
          </table>
        </div>
      </div>

      <div class="cc-card">
        <div class="cc-card-head">
          <span class="cc-title">Declarative Plugin Packs (Zero Arbitrary Exec)</span>
        </div>
        <div id="cc-plugins-grid" class="cc-grid"></div>
        <div id="cc-plugin-approval" style="display:none; padding:9px 12px; border-radius:8px; border:1px solid var(--border-accent); background:var(--accent-dim); align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap;">
          <span id="cc-plugin-approval-text" style="font-size:12px; color:var(--text);"></span>
          <div style="display:flex; gap:6px;">
            <button class="btn-mini" onclick="confirmPendingPluginOp()">Approve &amp; Execute</button>
            <button class="btn-mini" onclick="cancelPendingPluginOp()">Cancel</button>
          </div>
        </div>
        <pre id="cc-plugin-output" style="display:none; margin:0; padding:10px 12px; border-radius:8px; background:var(--code-bg); border:1px solid var(--border); font-family:var(--font-mono); font-size:11px; color:var(--text-soft); overflow:auto; max-height:220px;"></pre>
      </div>

      <div class="cc-card">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">Activity Log (Flight Recorder)</span>
            <span class="branch-pill">Click any row to inspect outputs &amp; artifacts</span>
          </div>
          <button class="btn-mini" id="btn-ledger-demo" onclick="toggleLedgerDemoMode()" title="Swap personal history rows for clean benchmark showcase examples before screenshots">Demo Safe: OFF</button>
        </div>
        <div class="ops-dispatch-bar">
          <input class="ws-input" id="ops-live-objective" type="text" placeholder="Execute or dry-run an objective directly in Flight Recorder..." style="flex:1; min-width:240px;" onkeydown="if(event.key==='Enter') dispatchLiveOperation(false);" />
          <label style="display:inline-flex; align-items:center; gap:5px; font-family:var(--font-mono); font-size:11px; color:var(--text-soft); cursor:pointer;" title="When checked, execute through the routed cloud/local/MI300X gateway instead of fast local Frank-v1">
            <input type="checkbox" id="ops-exec-model" />
            <span>Route Live Model</span>
          </label>
          <button class="btn-mini" onclick="dispatchLiveOperation(false)">Execute Live</button>
          <button class="btn-mini" onclick="dispatchLiveOperation(true)">Plan Dry-Run</button>
        </div>
        <div id="ops-live-result" style="display:none; padding:9px 11px; border-radius:8px; border:1px solid var(--border-accent); background:var(--bg-elevated); font-size:11.5px;"></div>
        <div style="overflow-x:auto;">
          <table class="cc-table">
            <thead>
              <tr><th>Op ID</th><th>Objective</th><th>Intent</th><th>Resource</th><th>Guard</th><th>Status</th><th>Latency</th></tr>
            </thead>
            <tbody id="cc-ledger-body"></tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="cc-wrap" id="cloud-video-stage">
      <div class="cc-card">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
            <span class="cc-title">Cloud Video Offload Studio</span>
            <span class="branch-pill" id="vid-vram-pill">0 MB Local VRAM</span>
            <span class="branch-pill" id="vid-analyzer-pill">Analyzer: Checking...</span>
            <span class="branch-pill" id="vid-generator-pill">Generator: Checking...</span>
            <span class="branch-pill" id="vid-storage-pill">Output: Checking...</span>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button class="btn-mini" onclick="loadCloudVideoStage()">Refresh</button>
          </div>
        </div>
      </div>

      <div class="cc-grid">
        <div class="cc-card">
          <div class="cc-card-head">
            <span class="cc-title">1. Cloud Video Analyzer &amp; Scene Indexer</span>
            <span class="branch-pill">CPU Gate -&gt; Token Lab</span>
          </div>
          <div style="font-size:12px; color:var(--text-soft);">
            Samples keyframes in your browser on CPU, drops static/duplicate frames via MemoryOS delta gating, and offloads only scene transitions to AMD Token Lab (0 MB RTX VRAM).
          </div>
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
            <input type="file" id="vid-file-input" accept="video/*" style="display:none;" onchange="onVideoFileChosen(this.files && this.files[0])" />
            <button class="btn-mini" onclick="document.getElementById('vid-file-input').click()">Choose Video (.mp4 / .mov / .webm)</button>
            <select class="ws-input" id="vid-analyze-model" style="width:auto; min-width:210px; padding:0 8px;">
              <option value="cloud:MiniCPM-V-4.7-35B-A3B">MiniCPM-V-4.7-35B-A3B (Token Lab · $0 Grant)</option>
              <option value="cloud:MiniCPM-V-4.7-1B">MiniCPM-V-4.7-1B (Fast Vision · Token Lab)</option>
              <option value="cloud:Gemma-4-31B-IT">Gemma-4-31B-IT (Deep Vision · Token Lab)</option>
              <option value="ollama:hf.co/unsloth/gemma-4-E2B-it-GGUF">Gemma 4 E2B GGUF (HF Local Vision · $0.00)</option>
              <option value="ollama:gemma4:26b">gemma4:26b (Local Ollama Vision · $0.00)</option>
              <option value="hf:Qwen/Qwen3.8-27B">Qwen 3.8 27B Vision (HF Router)</option>
              <option value="gemini:gemini-3.8-flash">Gemini 3.8 Flash (Google Gemini API)</option>
            </select>
            <select class="ws-input" id="vid-sample-interval" style="width:auto; padding:0 8px;" title="Sample interval in seconds">
              <option value="2">Every 2s</option>
              <option value="4" selected>Every 4s</option>
              <option value="8">Every 8s</option>
            </select>
            <select class="ws-input" id="vid-max-frames" style="width:auto; padding:0 8px;" title="Max keyframes sent to cloud">
              <option value="4">Max 4 cloud</option>
              <option value="8" selected>Max 8 cloud</option>
              <option value="12">Max 12 cloud</option>
            </select>
          </div>
          <video id="vid-preview-player" controls style="display:none; width:100%; max-height:240px; border-radius:8px; border:1px solid var(--border); background:#000;"></video>
          <canvas id="vid-sample-canvas" style="display:none;"></canvas>
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
            <input class="ws-input" id="vid-prompt-hint" type="text" placeholder="Focus hint (e.g. Archive Signal VHS cuts, guitars, studio gear)..." style="flex:1; min-width:200px;" />
            <label style="display:inline-flex; align-items:center; gap:5px; font-size:11.5px; color:var(--text-soft); cursor:pointer;">
              <input type="checkbox" id="vid-save-vault" checked /> Save to Vault
            </label>
            <button class="btn-send" id="btn-vid-analyze" onclick="runCloudVideoAnalyze()" style="height:30px;">Analyze Video in Cloud</button>
          </div>
          <div id="vid-analyze-status" style="font-family:var(--font-mono); font-size:11px; color:var(--muted);">Pick a local video clip to sample and index in the cloud.</div>
          <div id="vid-analyze-metrics" style="display:none; padding:8px 10px; border-radius:8px; border:1px solid var(--border); background:var(--code-bg); font-family:var(--font-mono); font-size:11px; color:var(--text-soft);"></div>
          <div id="vid-scene-results" style="display:flex; flex-direction:column; gap:6px; max-height:260px; overflow-y:auto;"></div>
        </div>

        <div class="cc-card">
          <div class="cc-card-head">
            <span class="cc-title">2. Multi-Provider Cloud Video Generator</span>
            <span class="branch-pill" id="vid-gen-dest-pill">0 MB VRAM -&gt; ./outputs/video</span>
          </div>
          <div id="vid-gen-setup-note" style="display:none; padding:8px 10px; border-radius:8px; border:1px solid var(--border-accent); background:var(--accent-dim); font-size:11.5px; color:var(--text);"></div>
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
            <select class="ws-input" id="vid-gen-target" style="flex:1; min-width:230px; padding:0 8px;" onchange="onVideoGenTargetChange()">
              <option value="gemini:gemini-omni-1.2-flash" selected>Gemini Omni 1.2 Flash (Google Cloud)</option>
              <option value="fal:fal-ai/wan-25-preview/text-to-video">Wan 2.5 Preview (fal.ai Draft · ~$0.05/s)</option>
              <option value="fal:fal-ai/pika/v2.2/text-to-video">Pika 2.2 (fal.ai Fast Draft · ~$0.04/s)</option>
              <option value="fal:fal-ai/kling-video/v2.1/standard/text-to-video">Kling 2.1 Standard (fal.ai · ~$0.11/s)</option>
              <option value="replicate:wan-video/wan-2.5-t2v">Wan 2.5 T2V (Replicate · ~$0.05/s)</option>
              <option value="replicate:runwayml/gen4-turbo">Runway Gen-4 Turbo (Replicate · ~$0.12/s)</option>
              <option value="replicate:luma/ray-2">Luma Ray 2 (Replicate · ~$0.24/s)</option>
              <option value="hf:Wan-AI/Wan2.2-TI2V-5B">Wan 2.2 TI2V 5B (Hugging Face Open-Weight · ~$0.05/s)</option>
              <option value="hf:Wan-AI/Wan2.2-T2V-A14B">Wan 2.2 T2V A14B MoE (Hugging Face Open-Weight · ~$0.08/s)</option>
            </select>
            <button class="btn-mini" onclick="applyVideoPreset('draft')" title="Low-cost quick preview preset">Draft 360p · 5s</button>
            <button class="btn-mini" onclick="applyVideoPreset('hero')" title="Full HD flagship render preset">Hero 1080p · 10s</button>
          </div>
          <textarea class="ws-input" id="vid-gen-prompt" rows="3" style="height:74px; padding:8px 10px; font-family:var(--font-sans); resize:vertical;" placeholder="Describe a video scene to generate in the cloud (e.g. Analog CRT studio rack glowing in deep monochrome shadow, slow push-in)..."></textarea>
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
            <select class="ws-input" id="vid-gen-aspect" style="width:auto; padding:0 8px;">
              <option value="16:9" selected>16:9 Landscape</option>
              <option value="9:16">9:16 Portrait</option>
            </select>
            <select class="ws-input" id="vid-gen-res" style="width:auto; padding:0 8px;" onchange="updateVideoCostEstimate()">
              <option value="360p">360p Fast</option>
              <option value="720p" selected>720p HD</option>
              <option value="1080p">1080p Full HD</option>
              <option value="4k">4K Ultra HD</option>
            </select>
            <select class="ws-input" id="vid-gen-duration" style="width:auto; padding:0 8px;" onchange="updateVideoCostEstimate()">
              <option value="3">3s</option>
              <option value="5" selected>5s</option>
              <option value="8">8s</option>
              <option value="10">10s</option>
              <option value="15">15s</option>
            </select>
            <label style="display:inline-flex; align-items:center; gap:5px; font-family:var(--font-mono); font-size:11px; color:var(--muted);">
              Cap $:
              <input class="ws-input" id="vid-gen-max-usd" type="number" min="0" step="0.25" value="0.00" style="width:76px; padding:0 6px;" oninput="updateVideoCostEstimate()" />
            </label>
            <input class="ws-input" id="vid-gen-prev-id" type="text" placeholder="Optional previous_interaction_id (Omni edit/extend)..." style="flex:1; min-width:150px;" />
          </div>
          <div id="vid-gen-cost-bar" style="padding:7px 10px; border-radius:8px; border:1px solid var(--border); background:var(--code-bg); font-family:var(--font-mono); font-size:11px; color:var(--text-soft);">
            Pre-Flight Estimate: $0.50 USD (5s x $0.10/s) · Cap $0.00 (HARD ZERO-SPEND LOCK)
          </div>
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap; font-size:11px; color:var(--muted);">
            <label style="display:inline-flex; align-items:center; gap:4px;">First frame: <input type="file" id="vid-gen-first-frame" accept="image/*" style="max-width:155px; font-size:10.5px;" /></label>
            <label style="display:inline-flex; align-items:center; gap:4px;">Last frame: <input type="file" id="vid-gen-last-frame" accept="image/*" style="max-width:155px; font-size:10.5px;" /></label>
            <button class="btn-send" id="btn-vid-generate" onclick="runCloudVideoGenerate()" style="height:30px; margin-left:auto;">Generate in Cloud</button>
          </div>
          <div style="font-size:11px; color:var(--muted);">Text-to-video &amp; image-to-video run in cloud (0 MB VRAM); uploading source videos for Omni edits is regionally restricted in UK/EEA/Switzerland.</div>
          <div id="vid-gen-status" style="font-family:var(--font-mono); font-size:11px; color:var(--muted);">Ready. Outputs stream directly to external drive.</div>
        </div>
      </div>

      <div class="cc-grid">
        <div class="cc-card">
          <div class="cc-card-head">
            <span class="cc-title">Indexed Scene MemoryVault Search</span>
            <div style="display:flex; gap:6px;">
              <input class="ws-input" id="vid-scene-search" type="text" placeholder="Search scenes (e.g. guitar, dusk)..." style="width:200px;" onkeydown="if(event.key==='Enter') searchIndexedScenes();" />
              <button class="btn-mini" onclick="searchIndexedScenes()">Search Vault</button>
            </div>
          </div>
          <div id="vid-vault-scenes" style="display:flex; flex-direction:column; gap:6px; max-height:240px; overflow-y:auto;"></div>
        </div>

        <div class="cc-card">
          <div class="cc-card-head">
            <span class="cc-title">Cloud Video Output Gallery</span>
            <button class="btn-mini" onclick="loadCloudVideoStage()">Reload Clips</button>
          </div>
          <div id="vid-outputs-grid" style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:10px;"></div>
        </div>
      </div>

      <div class="cc-card">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">Auditable Video Spend &amp; Savings Ledger</span>
            <span class="branch-pill" id="vid-ledger-spend-pill">Est. Spend: $0.00</span>
            <span class="branch-pill" id="vid-ledger-gated-pill">Frames Gated: 0</span>
            <span class="branch-pill" id="vid-ledger-chain-pill">SHA-256 Valid</span>
          </div>
          <button class="btn-mini" onclick="loadVideoSpendLedger()">Refresh Ledger</button>
        </div>
        <div style="overflow-x:auto;">
          <table class="cc-table">
            <thead>
              <tr><th>Type</th><th>Provider / Model</th><th>Scope</th><th>Est. Cost</th><th>Local VRAM</th><th>Ledger Event</th></tr>
            </thead>
            <tbody id="vid-ledger-body"></tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="cc-wrap" id="hf-hub-stage">
      <div class="cc-card">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">Hugging Face Open-Weight Model Hub</span>
            <span class="branch-pill" id="hf-billing-pill">HF Billing: Checking...</span>
            <span class="branch-pill" id="hf-lock-pill">Spend Lock: Cap $0.00</span>
            <span class="branch-pill" id="hf-cache-pill">On Disk: 0 models ($0.00)</span>
            <span class="branch-pill" id="hf-ollama-pill">Ollama: Checking...</span>
          </div>
          <div style="display:flex; gap:6px;">
            <button class="btn-mini" onclick="loadHfHubStage()">Refresh Hub</button>
            <button class="btn-mini" onclick="switchStageView('ops')">Back to Chat</button>
          </div>
        </div>
        <div id="hf-safety-banner" style="padding:8px 10px; border-radius:8px; border:1px solid var(--border-accent); background:var(--code-bg); font-family:var(--font-mono); font-size:11px; color:var(--text-soft);">
          Public Hugging Face Hub Explorer ($0.00) · Calibrated for AMD Ryzen 7 5800H (16 GB RAM) + NVIDIA RTX 3070 (8 GB VRAM). Pull GGUF weights straight into Local Ollama at $0.00 or inspect open-weight video/vision models under your hard zero-spend lock.
        </div>
        <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-top:4px;">
          <input class="ws-input" id="hf-search-input" type="text" placeholder="Search huggingface.co/models (e.g. qwen3, gemma-4, wan2.2, ltx-video, kokoro, gguf)..." style="flex:1; min-width:240px;" onkeydown="if(event.key==='Enter'){event.preventDefault(); searchHfHubModels();}" />
          <select class="ws-input" id="hf-sort-select" style="width:auto; padding:0 8px;" onchange="searchHfHubModels()">
            <option value="trendingScore" selected>Trending Now</option>
            <option value="downloads">Most Downloads</option>
            <option value="likes">Most Likes</option>
          </select>
          <label style="display:inline-flex; align-items:center; gap:5px; font-size:11.5px; color:var(--text-soft); cursor:pointer;">
            <input type="checkbox" id="hf-warm-only" onchange="searchHfHubModels()" /> Live Serverless Only
          </label>
          <button class="btn-send" onclick="searchHfHubModels()" style="height:30px;">Search Hub</button>
        </div>
        <div id="hf-task-pills" style="display:flex; gap:6px; flex-wrap:wrap; margin-top:2px;">
          <button class="btn-mini active" data-hftask="8gb-gguf" onclick="selectHfTask('8gb-gguf')">8GB Local GGUF ($0.00)</button>
          <button class="btn-mini" data-hftask="text-to-video" onclick="selectHfTask('text-to-video')">Text-to-Video</button>
          <button class="btn-mini" data-hftask="image-text-to-text" onclick="selectHfTask('image-text-to-text')">Vision / Video VLM</button>
          <button class="btn-mini" data-hftask="text-generation" onclick="selectHfTask('text-generation')">Coding &amp; Reasoning</button>
          <button class="btn-mini" data-hftask="text-to-speech" onclick="selectHfTask('text-to-speech')">Voice &amp; TTS</button>
        </div>
        <div id="hf-action-status" style="font-family:var(--font-mono); font-size:11px; color:var(--muted);"></div>
        <div id="hf-models-grid" style="display:grid; grid-template-columns:repeat(auto-fit, minmax(290px, 1fr)); gap:10px;"></div>
      </div>

      <div class="cc-card">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">Already Downloaded in Local Hugging Face Cache ($0.00)</span>
            <span class="branch-pill" id="hf-disk-total-pill">0.0 MB on Disk</span>
          </div>
        </div>
        <div style="overflow-x:auto;">
          <table class="cc-table">
            <thead>
              <tr><th>Repository</th><th>Format</th><th>Size</th><th>8GB RTX 3070 Fit</th><th>Cache Location</th><th>Action ($0.00)</th></tr>
            </thead>
            <tbody id="hf-local-cache-body"></tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="cc-wrap" id="carbon-vault-stage" style="display:none;">
      <!-- TIER 1: Sovereign Proof Capsules, Drain Control & Neural Replay KPI Strip -->
      <div class="cc-card" style="background:var(--bg-rail); border-color:var(--border-strong);">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
            <span class="cc-title" style="font-size:13px; color:var(--text);">Carbon Vault · Sovereign Proof Capsules &amp; Ledger Gates</span>
            <span class="branch-pill" id="cv-drain-badge">TRAFFIC: ACTIVE</span>
            <span class="branch-pill" id="cv-ledger-badge">LEDGER: VERIFYING</span>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button class="btn-mini" id="btn-cv-drain" onclick="toggleVaultDrain()">Drain Node</button>
            <button class="btn-mini" id="btn-cv-resume-all" onclick="resumeVaultDrained()">Resume Checkpoints</button>
            <button class="btn-mini" onclick="loadCarbonVault()">Refresh</button>
          </div>
        </div>
        <div style="font-size:12px; color:var(--text-soft);">
          Every run seals RFC-6962 Merkle checkpoints anchored into the SHA-256 ledger and embeds Frank-v1's 3,246 IEEE-754 float64 weights (~12 KB) so any third party can re-derive routing &amp; gate proofs offline in &lt;2 ms without trusting Jupiter.
        </div>
        <div class="cc-kpi-strip">
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Sealed Capsules</span>
            <span class="cc-kpi-v" id="cv-kpi-total">0</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Pending HITL Gates</span>
            <span class="cc-kpi-v" id="cv-kpi-gates">0</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Drained Checkpoints</span>
            <span class="cc-kpi-v" id="cv-kpi-drained">0</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Node State</span>
            <span class="cc-kpi-v" id="cv-kpi-drain-mode" style="font-size:15px;">ACTIVE</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Frank-v1 Weights</span>
            <span class="cc-kpi-v" id="cv-kpi-weights" style="font-size:14px;">--</span>
          </div>
          <div class="cc-kpi-cell">
            <span class="cc-kpi-k">Proof Spec</span>
            <span class="cc-kpi-v" style="font-size:14px;">RFC-6962 · FP64</span>
          </div>
        </div>
      </div>

      <!-- TIER 2: Seal & Dispatch Ledger-Gated Capsule -->
      <div class="cc-card" style="border-color:var(--border-accent);">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">Seal &amp; Dispatch Checkpointed Run</span>
            <span class="branch-pill">Enforced Through ImmutableLedger</span>
            <span class="branch-pill">0 MB GPU VRAM</span>
          </div>
        </div>
        <div class="ops-dispatch-bar">
          <input class="ws-input" id="cv-dispatch-input" type="text" placeholder="Enter an objective to seal into a deterministic Proof Capsule (e.g. Refactor router.py failover logic)..." style="flex:1; min-width:240px;" onkeydown="if(event.key==='Enter') dispatchVaultCapsule();" />
          <label style="display:inline-flex; align-items:center; gap:5px; font-family:var(--font-mono); font-size:11px; color:var(--text-soft); cursor:pointer;" title="Halt after SEALED_PLAN and require a SHA-256 ledger approval event before execution">
            <input type="checkbox" id="cv-req-gate" checked />
            <span>Require Ledger HITL Gate</span>
          </label>
          <label style="display:inline-flex; align-items:center; gap:5px; font-family:var(--font-mono); font-size:11px; color:var(--text-soft); cursor:pointer;">
            <input type="checkbox" id="cv-prefer-local" />
            <span>Prefer Local</span>
          </label>
          <label style="display:inline-flex; align-items:center; gap:5px; font-family:var(--font-mono); font-size:11px; color:var(--text-soft); cursor:pointer;">
            <input type="checkbox" id="cv-exec-model" />
            <span>Route Live Model</span>
          </label>
          <button class="btn-send" style="height:30px;" onclick="dispatchVaultCapsule()">Seal &amp; Dispatch</button>
        </div>
        <div id="cv-dispatch-status" style="display:none; padding:9px 11px; border-radius:8px; border:1px solid var(--border-accent); background:var(--bg-elevated); font-family:var(--font-mono); font-size:11px;"></div>
      </div>

      <!-- TIER 3: Active Ledger Gates & Drained Checkpoints Queue -->
      <div class="cc-card" id="cv-queue-card">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">Active Ledger HITL Gates &amp; Drained Checkpoints</span>
            <span class="branch-pill" id="cv-queue-pill">0 awaiting action</span>
          </div>
        </div>
        <div id="cv-queue-list" style="display:flex; flex-direction:column; gap:8px;">
          <div style="color:var(--muted); font-size:12px;">No runs currently paused at a Ledger Gate or Node Drain checkpoint.</div>
        </div>
      </div>

      <!-- TIER 4: Split Capsule Merkle Explorer + Zero-Trust Third-Party Verifier & Tamper Lab -->
      <div class="cv-split-grid">
        <div class="cc-card">
          <div class="cc-card-head">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
              <span class="cc-title">Sealed Capsules &amp; Checkpoint Chain</span>
              <span class="branch-pill">Click row to inspect Merkle proof</span>
            </div>
          </div>
          <div style="overflow-x:auto; max-height:260px; overflow-y:auto;">
            <table class="cc-table">
              <thead>
                <tr><th>Op ID</th><th>Objective</th><th>Route</th><th>Status</th><th>Steps</th><th>Action</th></tr>
              </thead>
              <tbody id="cv-capsules-body"></tbody>
            </table>
          </div>
          <div id="cv-capsule-detail" style="margin-top:8px; padding-top:8px; border-top:1px solid var(--border);">
            <div style="color:var(--muted); font-size:12px;">Select any sealed capsule above (or send a chat / dispatch) to inspect its checkpoint SHA-256 chain and Merkle root.</div>
          </div>
        </div>

        <div class="cc-card" style="border-color:var(--border-strong);">
          <div class="cc-card-head">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
              <span class="cc-title">Zero-Trust Third-Party Verifier &amp; Tamper Lab</span>
              <span class="branch-pill" id="cv-verdict-pill">Awaiting .jproof</span>
            </div>
            <div style="display:flex; gap:6px; flex-wrap:wrap;">
              <input type="file" id="cv-upload-jproof" accept=".json,application/json" style="display:none;" onchange="handleVaultFileUpload(this.files); this.value='';" />
              <button class="btn-mini" onclick="document.getElementById('cv-upload-jproof').click()">Load .jproof File</button>
              <button class="btn-send" style="height:28px; padding:0 11px;" onclick="runZeroTrustVerifier()">Verify Proof</button>
            </div>
          </div>
          <div style="font-size:11.5px; color:var(--text-soft);">
            Stateless verification: re-computes every SHA-256 link, RFC-6962 Merkle inclusion path, and re-executes Frank-v1's 3,246 float64 neural forward pass + planner from the JSON below with zero DB trust.
          </div>
          <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center;">
            <span style="font-family:var(--font-mono); font-size:10.5px; color:var(--muted);">ADVERSARIAL LAB:</span>
            <button class="btn-mini" onclick="simulateCapsuleTamper('route')" title="Mutate primary_target in SEALED_PLAN without matching neural forward pass">Tamper Route</button>
            <button class="btn-mini" onclick="simulateCapsuleTamper('output')" title="Flip 1 byte in SEALED_OUTPUT preview">Tamper Output</button>
            <button class="btn-mini" onclick="simulateCapsuleTamper('gate')" title="Strip LEDGER_GATE_APPROVED to simulate an unauthorized gate bypass">Forge Gate Bypass</button>
            <button class="btn-mini" onclick="restoreCleanCapsule()">Restore Clean</button>
          </div>
          <textarea class="cv-json-editor" id="cv-verifier-json" spellcheck="false" placeholder="Load a capsule from the left table or upload any .jproof.json bundle to verify offline..."></textarea>
          <div id="cv-verifier-report" style="display:flex; flex-direction:column; gap:6px;"></div>
          <div style="display:flex; align-items:center; justify-content:space-between; gap:8px; padding:7px 10px; border-radius:7px; border:1px solid var(--border); background:var(--code-bg); font-family:var(--font-mono); font-size:10.5px; color:var(--muted);">
            <span id="cv-cli-cmd">python -B -m src.memoryos.carbon_capsule verify capsule.jproof.json</span>
            <button class="btn-mini" style="padding:2px 8px;" onclick="copyToClipboard(document.getElementById('cv-cli-cmd').textContent)">Copy CLI</button>
          </div>
        </div>
      </div>

      <!-- TIER 5: Frank GitHub Issue Fixer & Public Glass Box Trust Receipts -->
      <div class="cc-card" id="cv-issue-fixer-card" style="border-color:var(--border-accent);">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">Frank GitHub Issue Fixer &amp; Public Glass Box Trust Receipts</span>
            <span class="branch-pill">Isolated Git Worktree</span>
            <span class="branch-pill">Safe Test Gate</span>
            <span class="branch-pill">Adversarial Consensus</span>
            <span class="branch-pill" id="tr-kpi-pill">0 receipts · $0.00</span>
          </div>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button class="btn-mini" onclick="loadTrustReceipts()">Refresh Receipts</button>
          </div>
        </div>
        <div style="font-size:12px; color:var(--text-soft);">
          Open mathematical verification vs opaque corporate "trust us" wrappers: AI has been deterministic computation since chess engines challenged Garry Kasparov in the late 1980s. Dispatch Frank inside an isolated <code>git worktree</code>, enforce a real test gate + dual-model consensus review, and export a shareable SHA-256 <code>.jtrust.json</code> receipt.
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
          <input class="ws-input" id="if-issue-ref" type="text" placeholder="GitHub issue (e.g. JupiterIsland/memoryos#1) or local issue title..." style="flex:1.2; min-width:240px;" />
          <input class="ws-input" id="if-test-cmd" type="text" value="python -B -m unittest tests/test_frank.py" placeholder="Allowlisted test gate (e.g. python -B -m unittest tests/test_frank.py)" style="flex:1; min-width:230px; font-family:var(--font-mono); font-size:11px;" />
          <label style="display:inline-flex; align-items:center; gap:5px; font-family:var(--font-mono); font-size:11px; color:var(--text-soft); cursor:pointer;" title="Invoke routed primary solver + Adversarial Principal Reviewer through Studio gateway">
            <input type="checkbox" id="if-exec-model" />
            <span>Live Solver + Reviewer</span>
          </label>
          <button class="btn-send" style="height:30px;" id="btn-if-dispatch" onclick="dispatchFrankIssueFix()">Fix in Worktree &amp; Seal Receipt</button>
        </div>
        <textarea class="ws-input" id="if-issue-body" rows="2" style="height:56px; padding:7px 10px; font-family:var(--font-sans); resize:vertical;" placeholder="Optional issue details, reproduction steps, or acceptance criteria..."></textarea>
        <div id="if-dispatch-status" style="display:none; padding:8px 10px; border-radius:8px; border:1px solid var(--border-accent); background:var(--bg-elevated); font-family:var(--font-mono); font-size:11px;"></div>

        <div class="cv-split-grid">
          <div style="display:flex; flex-direction:column; gap:8px;">
            <span class="cc-kpi-k">Issued Glass Box Trust Receipts (Click to share or verify)</span>
            <div style="overflow-x:auto; max-height:230px; overflow-y:auto;">
              <table class="cc-table">
                <thead>
                  <tr><th>Receipt ID</th><th>Subject</th><th>Grade</th><th>Review</th><th>Action</th></tr>
                </thead>
                <tbody id="tr-receipts-body">
                  <tr><td colspan="5" style="color:var(--muted);">No Trust Receipts minted yet.</td></tr>
                </tbody>
              </table>
            </div>
          </div>

          <div style="display:flex; flex-direction:column; gap:8px;">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
              <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                <span class="cc-kpi-k">Shareable GitHub Trust Receipt</span>
                <span class="branch-pill" id="tr-verify-pill">Ready</span>
              </div>
              <div style="display:flex; gap:6px; flex-wrap:wrap;">
                <button class="btn-mini" onclick="copyCurrentTrustMarkdown()">Copy GitHub Markdown</button>
                <button class="btn-mini" onclick="downloadCurrentTrustReceipt()">Download .jtrust.json</button>
                <button class="btn-mini" onclick="verifyCurrentTrustReceipt()">Verify SHA-256</button>
              </div>
            </div>
            <textarea class="cv-json-editor" id="tr-markdown-preview" spellcheck="false" style="min-height:165px;" placeholder="Dispatch an issue fix above or click 'Trust Receipt' on any capsule to generate a shareable GitHub Markdown & .jtrust.json receipt..."></textarea>
          </div>
        </div>
      </div>
    </section>

    <div id="wayback-stage" class="cc-wrap" style="display:none;">
      <div class="cc-card" style="background:var(--bg-rail); border-color:var(--border-strong);">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
            <span class="cc-title" style="font-size:13px; color:var(--text);">Wayback Time Machine · Old Site Media &amp; Preservation Mode Recovery</span>
            <span class="branch-pill" id="wb-status-pill">CDX: READY</span>
            <span class="branch-pill" id="wb-count-pill">0 Snapshots</span>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button class="btn-mini" onclick="loadWaybackBundles()">Refresh Bundles</button>
            <button class="btn-mini" onclick="switchStageView('ops')">Back to Chat</button>
          </div>
        </div>
        <div style="font-size:12px; color:var(--text-soft);">
          Scan Wayback CDX archives, recover raw snapshots with SSRF guards and SHA-256 provenance, preserve verbatim headings (e.g. <code>.:news:.</code>), index with Mistral, and export static shareable <code>.zip</code> bundles.
        </div>
        <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-top:4px;">
          <input class="ws-input" id="wb-domain" type="text" placeholder="paul-draper.net" style="flex:1; min-width:220px;" onkeydown="if(event.key==='Enter'){event.preventDefault(); scanWaybackCdx();}" />
          <input class="ws-input" id="wb-from-year" type="text" placeholder="From (e.g. 2003)" style="width:110px;" />
          <input class="ws-input" id="wb-to-year" type="text" placeholder="To (e.g. 2010)" style="width:110px;" />
          <select class="ws-input" id="wb-media-filter" style="width:auto; padding:0 8px;">
            <option value="all" selected>All Media</option>
            <option value="audio">Audio</option>
            <option value="video">Video</option>
            <option value="image">Image</option>
            <option value="html">HTML</option>
            <option value="document">Document</option>
            <option value="archive">Archive</option>
          </select>
          <button class="btn-send" id="wb-scan-btn" onclick="scanWaybackCdx()" style="height:30px;">Scan Wayback CDX</button>
        </div>
        <div id="wb-action-status" style="font-family:var(--font-mono); font-size:11px; color:var(--muted);"></div>
      </div>

      <div class="cc-card">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">CDX Snapshot Results</span>
            <label style="display:inline-flex; align-items:center; gap:5px; font-size:11.5px; color:var(--text-soft); cursor:pointer;">
              <input type="checkbox" id="wb-download-media" checked /> Download Media Files
            </label>
          </div>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button class="btn-mini" onclick="toggleAllWaybackSnapshots(true)">Select All</button>
            <button class="btn-mini" onclick="toggleAllWaybackSnapshots(false)">Clear</button>
            <button class="btn-send" id="wb-recover-btn" onclick="recoverSelectedWayback()" style="height:26px; font-size:11px;">Recover Selected &amp; Build Bundle</button>
          </div>
        </div>
        <div style="overflow-x:auto; max-height:320px; overflow-y:auto;">
          <table class="cc-table">
            <thead>
              <tr>
                <th style="width:28px;"><input type="checkbox" id="wb-select-all" onchange="toggleAllWaybackSnapshots(this.checked)" /></th>
                <th>Type</th>
                <th>Timestamp</th>
                <th>Original URL</th>
                <th>Size</th>
              </tr>
            </thead>
            <tbody id="wb-snapshots-body">
              <tr><td colspan="5" style="color:var(--muted); font-size:11.5px;">Enter a domain or URL above and click Scan Wayback CDX.</td></tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="cc-card">
        <div class="cc-card-head">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="cc-title">Mistral Archival Index &amp; Preservation Mode</span>
            <span class="branch-pill" id="wb-mistral-provider">Model: Standby</span>
          </div>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button class="btn-mini" id="wb-mistral-btn" onclick="runMistralArchivalIndex()">Mistral Archival Index</button>
          </div>
        </div>
        <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:10px;">
          <div>
            <div style="font-size:11px; font-family:var(--font-mono); color:var(--muted); margin-bottom:4px;">PRESERVED HEADINGS (VERBATIM)</div>
            <div id="wb-preserved-headings" style="padding:8px 10px; border-radius:6px; border:1px solid var(--border); background:var(--code-bg); font-family:var(--font-mono); font-size:11.5px; color:var(--text-soft); min-height:110px; max-height:220px; overflow-y:auto;">
              Recover HTML snapshots or run Mistral Archival Index to inspect preserved headings.
            </div>
          </div>
          <div>
            <div style="font-size:11px; font-family:var(--font-mono); color:var(--muted); margin-bottom:4px;">MISTRAL ARCHIVAL SUMMARY</div>
            <textarea class="cv-json-editor" id="wb-mistral-summary" spellcheck="false" style="min-height:110px;" placeholder="Click 'Mistral Archival Index' to summarize recovered metadata &amp; media tracks..."></textarea>
          </div>
        </div>
      </div>

      <div class="cc-card">
        <div class="cc-card-head">
          <span class="cc-title">Recovered Share Bundles (memory/wayback)</span>
          <span class="branch-pill" id="wb-bundles-count">0 Bundles</span>
        </div>
        <div style="overflow-x:auto;">
          <table class="cc-table">
            <thead>
              <tr><th>Bundle ID</th><th>Domain</th><th>Files</th><th>Bytes</th><th>Created (UTC)</th><th>Export</th></tr>
            </thead>
            <tbody id="wb-bundles-body">
              <tr><td colspan="6" style="color:var(--muted); font-size:11.5px;">No recovered bundles yet.</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <section class="thread-wrap" id="chat-log">
      <div class="thread-inner" id="thread-inner">
        <div class="empty-state" id="empty-state">
          <div class="empty-badge">ROUTER FIRST · PERSONAL AI CONTROL PLANE</div>
          <h1 class="empty-title">Jupiter Studio</h1>
          <p class="empty-sub">
            Frank analyzes your request, picks the best compute engine, and keeps your local VRAM free.
          </p>

          <div class="frank-hero" id="frank-hero-card">
            <div class="frank-hero-head">
              <span class="frank-hero-kicker">FRANK ROUTER · <span id="fh-model" style="color:var(--accent);">Frank: Auto</span> · <span id="fh-intent" style="color:var(--text-soft);">Ready</span></span>
              <div style="display:flex; gap:6px; align-items:center;">
                <span class="branch-pill" id="fh-vram">Local GPU Free</span>
                <span class="branch-pill" id="fh-lat">&lt; 1 ms</span>
                <span class="branch-pill" id="fh-badge">0 MB VRAM · EWC</span>
              </div>
            </div>
            <div class="frank-hero-reason" id="fh-reason" style="display:none;">
              Type an objective below — Frank classifies intent on CPU in under a millisecond and routes automatically.
            </div>
          </div>

          <div class="starter-grid">
            <button class="starter-card" onclick="useStarter('Audit the MemoryOS repository architecture and highlight the highest-leverage improvements.')">
              <div class="starter-k">ARCHITECTURE OPS</div>
              <div class="starter-t">Audit system design &amp; bottlenecks</div>
            </button>
            <button class="starter-card" onclick="useStarter('Inspect local hardware VRAM headroom and recommend an optimal silicon allocation policy.')">
              <div class="starter-k">SILICON TELEMETRY</div>
              <div class="starter-t">Check VRAM &amp; compute pool health</div>
            </button>
            <button class="starter-card" onclick="openFrankHub(); runAntiForgettingAudit();">
              <div class="starter-k">FRANKHUB AUDIT</div>
              <div class="starter-t">Run live EWC anti-forgetting check</div>
            </button>
            <button class="starter-card" onclick="selectCoreFiles(); switchRailTab('workspace'); showToast('Core workspace files attached.');">
              <div class="starter-k">WORKSPACE CONTEXT</div>
              <div class="starter-t">Attach core repository files</div>
            </button>
          </div>
        </div>
      </div>
    </section>

    <section class="composer-region" id="composer-region">
      <div class="composer-card" id="composer-card">
        <div class="radar-strip" id="frank-radar-strip">
          <div class="frank-summary-row">
            <div class="frank-summary-main">
              <span class="frank-tag">FRANK</span>
              <span id="frank-summary-text">Ready — routes by intent &amp; keeps local VRAM free</span>
            </div>
            <div class="frank-summary-actions">
              <button class="btn-math-toggle" id="btn-toggle-math" onclick="toggleMathDrawer()" aria-expanded="false" title="Show or hide raw MLP, token, and Frank Softmax telemetry">Math</button>
              <span id="stream-status" style="color:var(--muted);">Idle</span>
            </div>
          </div>
          <div class="radar-math-drawer radar-items" id="radar-math-drawer">
            <div class="radar-metric">
              <span>MLP</span>
              <div class="radar-bar-track"><div id="rad-mlp-bar"></div></div>
              <b id="rad-mlp">Ready</b>
            </div>
            <div class="radar-metric"><span>ROUTE</span> <b id="rad-route">auto:d3</b></div>
            <div class="radar-metric"><span>DRAFT</span> <b id="rad-tok">0 tok</b></div>
            <div class="radar-metric" id="frank-telemetry-chip" title="Frank-v1 onboard neural intent classifier (0 MB VRAM)">
              <span>FRANK</span> <b id="rad-frank">-- (--%)</b>
            </div>
            <div class="radar-metric"><span>VRAM</span> <b id="rad-vram">0.0 GB</b></div>
          </div>
        </div>

        <div class="attach-row" id="attachment-preview"></div>

        <textarea
          id="prompt-input"
          rows="2"
          placeholder="Ask anything or state an objective... (Enter to send, Shift+Enter for newline, Ctrl+K for models)"
          oninput="autoGrowPrompt(this); scheduleSpeculativeRadar();"
          onkeydown="handleComposerKey(event)"
        ></textarea>

        <div class="composer-footer">
          <div class="footer-left">
            <input type="file" id="upload-file-input" multiple style="display:none;" onchange="addFilesFromList(this.files); this.value='';" />
            <input type="file" id="upload-image-input" accept="image/*" style="display:none;" onchange="addFilesFromList(this.files); this.value='';" />

            <button class="tool-pill" id="upload-file-btn" onclick="document.getElementById('upload-file-input').click()">+ File</button>
            <button class="tool-pill" id="upload-image-btn" onclick="document.getElementById('upload-image-input').click()">+ Image</button>
            <button class="tool-pill" id="btn-arena" onclick="toggleDualArena()">Dual Arena</button>
            <button class="tool-pill" id="btn-ledger-gate" onclick="toggleLedgerGateMode()" title="Require cryptographic operator approval in ImmutableLedger before executing model">Ledger Gate</button>
          </div>

          <div class="footer-right">
            <button class="btn-stop" id="btn-stop" onclick="stopGeneration()">Stop</button>
            <button class="btn-send" id="btn-send" onclick="sendPrompt()">Send</button>
          </div>
        </div>
      </div>
    </section>
  </main>
</div>

<!-- COMMAND PALETTE OVERLAY -->
<div class="cmd-backdrop" id="cmd-backdrop" onclick="if (event.target === this) closeCommandPalette();">
  <div class="cmd-dialog">
    <div class="cmd-search-wrap">
      <span style="font-family:var(--font-mono); color:var(--accent); font-size:12px;">&gt;_</span>
      <input id="cmd-search" type="text" placeholder="Jump to model target, theme, or studio action..." oninput="renderCommandPalette()" onkeydown="handlePaletteKey(event)" />
      <span class="kbd-hint">ESC</span>
    </div>
    <div class="cmd-list" id="cmd-list"></div>
  </div>
</div>

<div id="toast" role="status" aria-live="polite"></div>

<script>
const SENSITIVE_BASENAMES = new Set([
  ".env", ".htpasswd", "id_rsa", "id_ed25519", "id_ecdsa", "id_dsa",
  "credentials.json", "secrets.json", "service_account.json", ".npmrc", ".pypirc", ".netrc"
]);
const SENSITIVE_EXTS = [".env", ".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".kdbx"];

let activeSessionId = null;
let chatHistory = [];
let allWorkspaceFiles = [];
let selectedFiles = [];
let uploadedFiles = [];
let currentAttachedImage = null;
let currentAbortController = null;
let dualArenaMode = false;
let radarTimer = null;
let quantumPulse = 0.0;
let currentTheme = "dark";
let activeStageView = "ops";
let pendingPluginOp = null;

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function isSafeImageDataUri(uri) {
  if (!uri || typeof uri !== "string") return false;
  return /^data:image\/(?:png|jpeg|jpg|gif|webp);base64,[A-Za-z0-9+/=]+$/i.test(uri.trim());
}

function isSensitiveFilename(name) {
  const clean = String(name || "").split(/[\\/]/).pop().trim().replace(/[. ]+$/, "").toLowerCase();
  if (!clean) return false;
  if (clean.startsWith(".env")) return true;
  if (SENSITIVE_BASENAMES.has(clean)) return true;
  return SENSITIVE_EXTS.some((ext) => clean.endsWith(ext));
}

let toastTimer = null;
function showToast(msg, variant = "") {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = String(msg || "");
  el.classList.remove("toast-send", "toast-recv", "toast-err");
  if (variant === "send") el.classList.add("toast-send");
  else if (variant === "recv") el.classList.add("toast-recv");
  else if (variant === "err") el.classList.add("toast-err");
  el.classList.add("show");
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("show"), 3200);
}

function playUiChime(kind = "send") {
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.connect(gain);
    gain.connect(ctx.destination);
    const now = ctx.currentTime;
    if (kind === "send") {
      osc.type = "sine";
      osc.frequency.setValueAtTime(440, now);
      osc.frequency.exponentialRampToValueAtTime(587.33, now + 0.08);
      gain.gain.setValueAtTime(0.04, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.09);
      osc.start(now);
      osc.stop(now + 0.095);
    } else if (kind === "recv") {
      osc.type = "triangle";
      osc.frequency.setValueAtTime(587.33, now);
      osc.frequency.setValueAtTime(880, now + 0.065);
      gain.gain.setValueAtTime(0.055, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.16);
      osc.start(now);
      osc.stop(now + 0.165);
    } else if (kind === "err") {
      osc.type = "sawtooth";
      osc.frequency.setValueAtTime(220, now);
      gain.gain.setValueAtTime(0.04, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
      osc.start(now);
      osc.stop(now + 0.145);
    }
    setTimeout(() => { try { ctx.close(); } catch (_) {} }, 250);
  } catch (_) {}
}

function notifyMessageEvent(kind, label, detail = "") {
  if (kind === "send") {
    playUiChime("send");
    showToast(`↗ Sending to ${label}...`, "send");
  } else if (kind === "recv") {
    playUiChime("recv");
    const suffix = detail ? ` (${detail})` : "";
    showToast(`✓ Reply received from ${label}${suffix}`, "recv");
    if (document.hidden) {
      document.title = `● Reply Ready — Jupiter Studio`;
    }
  } else if (kind === "err") {
    playUiChime("err");
    showToast(`⚠ ${label}${detail ? ": " + detail : ""}`, "err");
  }
}

window.addEventListener("focus", () => {
  if (document.title.startsWith("●")) {
    document.title = "MemoryOS // Jupiter Studio";
  }
});

function formatLatencyMs(ms) {
  const n = Number(ms || 0);
  if (!Number.isFinite(n) || n <= 0) return "";
  if (n >= 1000) return `${(n / 1000).toFixed(1)}s`;
  return `${Math.round(n)} ms`;
}

function formatMetaLabelDisplay(raw) {
  const s = String(raw || "").trim();
  if (!s) return "Assistant";
  return s.replace(/(\d+(?:\.\d+)?)\s*ms\b/, (_, num) => formatLatencyMs(parseFloat(num)));
}

function formatClockTime(isoOrNow) {
  try {
    const dt = isoOrNow ? new Date(isoOrNow) : new Date();
    if (isNaN(dt.getTime())) return "";
    return dt.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  } catch (_) {
    return "";
  }
}

function renderSentFilePillsFromMeta(metaStr) {
  const raw = String(metaStr || "").trim();
  if (!raw) return "";
  const parts = raw.split("|").map((p) => p.trim()).filter(Boolean);
  if (!parts.length) return "";
  const pills = parts.map((p) => {
    if (p.startsWith("file:")) {
      return `<span class="sent-file-pill" title="Uploaded file saved in session">📎 ${escapeHtml(p.slice(5))}</span>`;
    }
    if (p.startsWith("ws:")) {
      return `<span class="sent-file-pill" title="Workspace file attached">📁 ${escapeHtml(p.slice(3))}</span>`;
    }
    if (p.startsWith("img:")) {
      return `<span class="sent-file-pill" title="Attached image">🖼 Image attached</span>`;
    }
    return `<span class="sent-file-pill">📎 ${escapeHtml(p)}</span>`;
  }).join("");
  return `<div class="msg-files-row">${pills}</div>`;
}

function renderSentFilesArchive(files) {
  const box = document.getElementById("sent-files-archive");
  const cnt = document.getElementById("sent-files-count");
  if (!box) return;
  const list = Array.isArray(files) ? files : [];
  if (cnt) cnt.textContent = `${list.length} saved`;
  if (!list.length) {
    box.innerHTML = `<div style="color:var(--muted);">No files sent in chats yet.</div>`;
    return;
  }
  box.innerHTML = list.slice(0, 30).map((f) => {
    const icon = f.source === "workspace" ? "📁" : (f.source === "image" ? "🖼" : "📎");
    const kb = f.size_bytes ? ` · ${(Number(f.size_bytes) / 1024).toFixed(1)} KB` : "";
    return `<div style="display:flex; align-items:center; justify-content:space-between; gap:6px; padding:3px 6px; border-radius:6px; background:var(--bg-surface); border:1px solid var(--border); cursor:pointer;" onclick="openSession('${escapeHtml(f.session_id || "")}')" title="Click to open chat session (${escapeHtml(f.saved_path || f.filename)})">
      <span style="color:var(--text); white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${icon} ${escapeHtml(f.filename || "file")}${kb}</span>
      <span style="font-family:var(--font-mono); font-size:9.5px; color:var(--muted); flex-shrink:0;">${escapeHtml(formatRelativeIso(f.created_at))}</span>
    </div>`;
  }).join("");
}

async function copyToClipboard(text) {
  try {
    await navigator.clipboard.writeText(String(text || ""));
    showToast("Copied to clipboard");
  } catch (_) {
    showToast("Clipboard unavailable");
  }
}

function copyCodeBlock(btn) {
  const pre = btn ? btn.closest("pre") : null;
  const code = pre ? pre.querySelector("code") : null;
  if (code) copyToClipboard(code.innerText || code.textContent || "");
}
window.copyCodeBlock = copyCodeBlock;

function renderMarkdown(md) {
  let src = String(md || "").replace(/\r\n/g, "\n");
  const codeBlocks = [];
  src = src.replace(/```([A-Za-z0-9_+-]*)\n([\s\S]*?)```/g, (_, lang, body) => {
    const idx = codeBlocks.length;
    const safeLang = escapeHtml(lang || "code");
    const safeBody = escapeHtml(body.replace(/\n$/, ""));
    codeBlocks.push(
      `<pre><div class="code-bar"><span>${safeLang}</span><button class="code-copy" onclick="copyCodeBlock(this)">Copy</button></div><code>${safeBody}</code></pre>`
    );
    return `@@CODEBLOCK_${idx}@@`;
  });

  const lines = src.split("\n");
  const out = [];
  let inList = false;

  const formatInline = (text) => {
    let s = escapeHtml(text);
    s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
    s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/\*([^*]+)\*/g, "<em>$1</em>");
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer" style="color:var(--accent);">$1</a>');
    return s;
  };

  for (const line of lines) {
    const trimmed = line.trim();
    const cbMatch = /^@@CODEBLOCK_(\d+)@@$/.exec(trimmed);
    if (cbMatch) {
      if (inList) { out.push("</ul>"); inList = false; }
      out.push(codeBlocks[Number(cbMatch[1])] || "");
      continue;
    }
    if (/^[-*] /.test(trimmed)) {
      if (!inList) { out.push("<ul>"); inList = true; }
      out.push(`<li>${formatInline(trimmed.slice(2))}</li>`);
      continue;
    }
    if (inList) { out.push("</ul>"); inList = false; }
    if (/^### /.test(trimmed)) { out.push(`<h3>${formatInline(trimmed.slice(4))}</h3>`); continue; }
    if (/^## /.test(trimmed)) { out.push(`<h2>${formatInline(trimmed.slice(3))}</h2>`); continue; }
    if (/^# /.test(trimmed)) { out.push(`<h1>${formatInline(trimmed.slice(2))}</h1>`); continue; }
    if (/^> /.test(trimmed)) { out.push(`<blockquote>${formatInline(trimmed.slice(2))}</blockquote>`); continue; }
    if (!trimmed) { continue; }
    out.push(`<p>${formatInline(line)}</p>`);
  }
  if (inList) out.push("</ul>");

  return out.join("").replace(/@@CODEBLOCK_(\d+)@@/g, (_, idx) => codeBlocks[Number(idx)] || "");
}

/* ── THEME (LIGHT / DARK / PURPLE GLASS) & MATRIX CANVAS ─ */
function setStudioTheme(themeName) {
  let mode = String(themeName || "dark").toLowerCase();
  if (mode === "surprise" || mode === "purple-glass") mode = "purple";
  if (mode === "quantum" || mode === "radeon" || mode === "atari") mode = "dark";
  if (!["light", "dark", "purple"].includes(mode)) mode = "dark";

  currentTheme = mode;
  document.documentElement.setAttribute("data-theme", mode);
  localStorage.setItem("jupiter_studio_theme", mode);

  ["light", "dark", "purple"].forEach((t) => {
    const b = document.getElementById("theme-" + t);
    if (b) b.classList.toggle("active", t === mode);
  });
}

function initQuantumCanvas() {
  const canvas = document.getElementById("quantum-canvas");
  if (!canvas || !canvas.getContext) return;
  const ctx = canvas.getContext("2d");
  const resize = () => {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
  };
  resize();
  window.addEventListener("resize", resize);

  let phase = 0;
  function frame() {
    phase += 0.014;
    quantumPulse = Math.max(0, quantumPulse * 0.94);
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const step = 34;
    const baseRgb = currentTheme === "light"
      ? "0, 0, 0"
      : currentTheme === "purple"
        ? "192, 132, 252"
        : "255, 255, 255";

    for (let x = 18; x < canvas.width; x += step) {
      for (let y = 18; y < canvas.height; y += step) {
        const wave = Math.sin(x * 0.012 + phase) * Math.cos(y * 0.012 - phase * 0.7);
        const alpha = (currentTheme === "light" ? 0.045 : 0.032) + Math.max(0, wave) * (0.045 + quantumPulse * 0.09);
        ctx.fillStyle = `rgba(${baseRgb}, ${alpha.toFixed(3)})`;
        ctx.fillRect(x, y, 1.5, 1.5);
      }
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

/* ── STAGE SWITCH, CRASH RECOVERY & CONTROL CENTRE ──────── */
let currentVideoFileObj = null;
let currentVideoBlobUrl = null;

let activeHfTask = "8gb-gguf";

function switchStageView(view) {
  activeStageView = view === "control" ? "control" : (view === "vault" ? "vault" : (view === "wayback" ? "wayback" : (view === "video" ? "video" : (view === "hf" ? "hf" : "ops"))));
  const isOps = activeStageView === "ops";
  const isVault = activeStageView === "vault";
  const isWayback = activeStageView === "wayback";
  const isVideo = activeStageView === "video";
  const isHf = activeStageView === "hf";
  const isCC = activeStageView === "control";
  const chatEl = document.getElementById("chat-log");
  const compEl = document.getElementById("composer-region");
  const vaultEl = document.getElementById("carbon-vault-stage");
  const wbEl = document.getElementById("wayback-stage");
  const vidEl = document.getElementById("cloud-video-stage");
  const hfEl = document.getElementById("hf-hub-stage");
  const ccEl = document.getElementById("control-centre-stage");
  if (chatEl) chatEl.style.display = isOps ? "flex" : "none";
  if (compEl) compEl.style.display = isOps ? "block" : "none";
  if (vaultEl) vaultEl.style.display = isVault ? "flex" : "none";
  if (wbEl) wbEl.style.display = isWayback ? "flex" : "none";
  if (vidEl) vidEl.style.display = isVideo ? "flex" : "none";
  if (hfEl) hfEl.style.display = isHf ? "flex" : "none";
  if (ccEl) ccEl.style.display = isCC ? "flex" : "none";
  document.getElementById("stage-btn-ops")?.classList.toggle("active", isOps);
  document.getElementById("stage-btn-vault")?.classList.toggle("active", isVault);
  document.getElementById("stage-btn-wayback")?.classList.toggle("active", isWayback);
  document.getElementById("stage-btn-video")?.classList.toggle("active", isVideo);
  document.getElementById("stage-btn-hf")?.classList.toggle("active", isHf);
  document.getElementById("stage-btn-cc")?.classList.toggle("active", isCC);
  if (isCC) {
    loadControlCentre();
    startTelemetryPolling();
  } else {
    stopTelemetryPolling();
  }
  if (isVault) loadCarbonVault();
  if (isWayback) loadWaybackStage();
  if (isVideo) loadCloudVideoStage();
  if (isHf) loadHfHubStage();
}

let wbLastSnapshots = [];
let wbLastRecoveredManifest = null;

function loadWaybackStage() {
  loadWaybackBundles();
}

async function scanWaybackCdx() {
  const domain = (document.getElementById("wb-domain")?.value || "").trim();
  if (!domain) {
    showToast("Enter a domain or URL to scan.");
    return;
  }
  const fromYear = (document.getElementById("wb-from-year")?.value || "").trim();
  const toYear = (document.getElementById("wb-to-year")?.value || "").trim();
  const mediaFilter = (document.getElementById("wb-media-filter")?.value || "all").trim();
  const statusEl = document.getElementById("wb-action-status");
  const pillEl = document.getElementById("wb-status-pill");
  if (pillEl) pillEl.textContent = "CDX: SCANNING...";
  if (statusEl) statusEl.textContent = `Querying Wayback CDX for ${domain}...`;

  try {
    const res = await fetch("/api/wayback/scan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        url_or_domain: domain,
        match_type: "prefix",
        from_year: fromYear,
        to_year: toYear,
        media_filter: mediaFilter,
        limit: 150,
      }),
    });
    const data = await res.json();
    if (!data.ok) {
      if (pillEl) pillEl.textContent = "CDX: ERROR";
      if (statusEl) statusEl.textContent = data.error || "CDX scan failed.";
      return;
    }
    wbLastSnapshots = Array.isArray(data.snapshots) ? data.snapshots : [];
    if (pillEl) pillEl.textContent = "CDX: OK";
    const countPill = document.getElementById("wb-count-pill");
    if (countPill) countPill.textContent = `${wbLastSnapshots.length} Snapshots`;
    if (statusEl) statusEl.textContent = `Found ${wbLastSnapshots.length} deduplicated snapshots for ${data.query || domain}.`;
    renderWaybackSnapshotsTable();
  } catch (err) {
    if (pillEl) pillEl.textContent = "CDX: ERROR";
    if (statusEl) statusEl.textContent = `Scan error: ${err}`;
  }
}

function renderWaybackSnapshotsTable() {
  const body = document.getElementById("wb-snapshots-body");
  if (!body) return;
  if (!wbLastSnapshots.length) {
    body.innerHTML = '<tr><td colspan="5" style="color:var(--muted); font-size:11.5px;">No snapshots matched the current filter.</td></tr>';
    return;
  }
  body.innerHTML = wbLastSnapshots.map((s, idx) => {
    const mtype = escapeHtml(String(s.media_type || "other").toUpperCase());
    const ts = escapeHtml(String(s.timestamp || ""));
    const orig = escapeHtml(String(s.original || ""));
    const bytes = Number(s.length || 0);
    return `<tr>
      <td><input type="checkbox" class="wb-snap-cb" data-idx="${idx}" checked /></td>
      <td><span class="branch-pill">${mtype}</span></td>
      <td style="font-family:var(--font-mono); font-size:11px;">${ts}</td>
      <td style="font-family:var(--font-mono); font-size:11px; word-break:break-all;">${orig}</td>
      <td style="font-family:var(--font-mono); font-size:11px;">${bytes}</td>
    </tr>`;
  }).join("");
}

function toggleAllWaybackSnapshots(checked) {
  const master = document.getElementById("wb-select-all");
  if (master) master.checked = !!checked;
  document.querySelectorAll(".wb-snap-cb").forEach((cb) => { cb.checked = !!checked; });
}

async function recoverSelectedWayback() {
  const selected = [];
  document.querySelectorAll(".wb-snap-cb:checked").forEach((cb) => {
    const idx = Number(cb.getAttribute("data-idx"));
    if (Number.isInteger(idx) && wbLastSnapshots[idx]) {
      selected.push(wbLastSnapshots[idx]);
    }
  });
  if (!selected.length) {
    showToast("Select at least one snapshot to recover.");
    return;
  }
  const rawDomain = (document.getElementById("wb-domain")?.value || "archive").trim();
  const domainLabel = rawDomain.replace(/[^A-Za-z0-9_-]+/g, "_").replace(/^_+|_+$/g, "") || "archive";
  const downloadMedia = !!document.getElementById("wb-download-media")?.checked;
  const statusEl = document.getElementById("wb-action-status");
  if (statusEl) statusEl.textContent = `Recovering ${selected.length} snapshots with SSRF & SHA-256 verification...`;

  try {
    const res = await fetch("/api/wayback/recover", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        snapshots: selected,
        domain_label: domainLabel,
        download_media: downloadMedia,
      }),
    });
    const data = await res.json();
    if (!data.ok) {
      if (statusEl) statusEl.textContent = data.error || "Recovery failed.";
      return;
    }
    wbLastRecoveredManifest = data.manifest || null;
    renderPreservedHeadingsFromManifest(wbLastRecoveredManifest);
    if (statusEl) statusEl.textContent = `Bundle ${data.bundle_id} created: ${data.recovered_count} recovered, ${data.failed_count} failed.`;
    loadWaybackBundles();
  } catch (err) {
    if (statusEl) statusEl.textContent = `Recovery error: ${err}`;
  }
}

function renderPreservedHeadingsFromManifest(manifest) {
  const el = document.getElementById("wb-preserved-headings");
  if (!el) return;
  const items = (manifest && Array.isArray(manifest.items)) ? manifest.items : [];
  const headings = [];
  const seen = new Set();
  items.forEach((it) => {
    (it.preserved_headings || []).forEach((h) => {
      const txt = typeof h === "string" ? h : (h && h.text ? h.text : "");
      if (txt && !seen.has(txt)) {
        seen.add(txt);
        headings.push(txt);
      }
    });
  });
  if (!headings.length) {
    el.textContent = "No verbatim headings extracted in this batch.";
    return;
  }
  el.innerHTML = headings.map((h) => `<div>&bull; <code>${escapeHtml(h)}</code></div>`).join("");
}

async function runMistralArchivalIndex() {
  const domain = (document.getElementById("wb-domain")?.value || "").trim();
  const items = (wbLastRecoveredManifest && Array.isArray(wbLastRecoveredManifest.items)) ? wbLastRecoveredManifest.items : [];
  const headings = [];
  const mediaUrls = [];
  items.forEach((it) => {
    (it.preserved_headings || []).forEach((h) => headings.push(h));
    if (it.original) mediaUrls.push(it.original);
  });
  if (!mediaUrls.length && wbLastSnapshots.length) {
    wbLastSnapshots.slice(0, 30).forEach((s) => {
      if (s.original) mediaUrls.push(s.original);
    });
  }
  const preservedInfo = {
    title: domain || "Wayback Archive",
    headings,
    media_urls: mediaUrls,
    text_blocks: items.map((it) => `${it.timestamp} [${it.media_type}] ${it.original}`),
  };
  const providerEl = document.getElementById("wb-mistral-provider");
  const summaryEl = document.getElementById("wb-mistral-summary");
  if (providerEl) providerEl.textContent = "Model: Indexing...";

  try {
    const res = await fetch("/api/wayback/summarize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        preserved_info: preservedInfo,
        domain,
        prefer_nim: true,
      }),
    });
    const data = await res.json();
    if (!data.ok) {
      if (providerEl) providerEl.textContent = "Model: Error";
      if (summaryEl) summaryEl.value = data.error || "Mistral archival indexing failed.";
      return;
    }
    if (providerEl) providerEl.textContent = `Model: ${data.provider || "mistral"} (${data.model || "auto"})`;
    if (summaryEl) summaryEl.value = data.summary || "";
  } catch (err) {
    if (providerEl) providerEl.textContent = "Model: Error";
    if (summaryEl) summaryEl.value = `Error: ${err}`;
  }
}

async function loadWaybackBundles() {
  const body = document.getElementById("wb-bundles-body");
  const pill = document.getElementById("wb-bundles-count");
  try {
    const res = await fetch("/api/wayback/bundles");
    const data = await res.json();
    const bundles = Array.isArray(data.bundles) ? data.bundles : [];
    if (pill) pill.textContent = `${bundles.length} Bundles`;
    if (!body) return;
    if (!bundles.length) {
      body.innerHTML = '<tr><td colspan="6" style="color:var(--muted); font-size:11.5px;">No recovered bundles yet.</td></tr>';
      return;
    }
    body.innerHTML = bundles.map((b) => {
      const bid = escapeHtml(String(b.bundle_id || ""));
      const dom = escapeHtml(String(b.domain_label || "-"));
      const files = Number(b.total_files || 0);
      const bytes = Number(b.total_bytes || 0);
      const created = escapeHtml(String(b.created_utc || ""));
      return `<tr>
        <td style="font-family:var(--font-mono); font-size:11px;">${bid}</td>
        <td>${dom}</td>
        <td style="font-family:var(--font-mono); font-size:11px;">${files}</td>
        <td style="font-family:var(--font-mono); font-size:11px;">${bytes}</td>
        <td style="font-family:var(--font-mono); font-size:11px;">${created}</td>
        <td><button class="btn-mini" onclick="downloadWaybackBundle('${encodeURIComponent(String(b.bundle_id || ""))}')">Download Share .zip</button></td>
      </tr>`;
    }).join("");
  } catch (err) {
    if (body) body.innerHTML = `<tr><td colspan="6" style="color:var(--muted);">Failed to load bundles: ${escapeHtml(String(err))}</td></tr>`;
  }
}

function downloadWaybackBundle(encodedBundleId) {
  window.open(`/api/wayback/bundles/${encodedBundleId}/export`, "_blank", "noopener");
}

function selectHfTask(task) {
  activeHfTask = task || "8gb-gguf";
  document.querySelectorAll("#hf-task-pills button[data-hftask]").forEach((btn) => {
    btn.classList.toggle("active", btn.getAttribute("data-hftask") === activeHfTask);
  });
  searchHfHubModels();
}

function routeHfModelToChat(targetVal, labelText) {
  const sel = document.getElementById("target-selector");
  if (!sel || !targetVal) return;
  let existing = Array.from(sel.options).find((o) => o.value === targetVal);
  if (!existing) {
    const grpId = targetVal.startsWith("ollama:") ? "opt-ollama" : "opt-hf";
    const grp = document.getElementById(grpId) || sel;
    const opt = document.createElement("option");
    opt.value = targetVal;
    opt.textContent = labelText || targetVal;
    grp.appendChild(opt);
  }
  sel.value = targetVal;
  onTargetChange();
  switchStageView("ops");
}

function routeHfModelToVideo(targetVal, labelText, isAnalyzer) {
  if (isAnalyzer) {
    const anSel = document.getElementById("vid-analyze-model");
    if (anSel && targetVal) {
      if (!Array.from(anSel.options).some((o) => o.value === targetVal)) {
        const opt = document.createElement("option");
        opt.value = targetVal;
        opt.textContent = labelText || targetVal;
        anSel.appendChild(opt);
      }
      anSel.value = targetVal;
    }
    switchStageView("video");
    return;
  }
  switchStageView("video");
  setTimeout(() => {
    const genSel = document.getElementById("vid-gen-target");
    if (genSel && targetVal) {
      if (!Array.from(genSel.options).some((o) => o.value === targetVal)) {
        const opt = document.createElement("option");
        opt.value = targetVal;
        opt.textContent = labelText || targetVal;
        genSel.appendChild(opt);
      }
      genSel.value = targetVal;
      onVideoGenTargetChange();
    }
  }, 180);
}

async function pullAndSelectHfGguf(btnEl) {
  const repoId = btnEl?.getAttribute("data-repo") || "";
  const statusEl = document.getElementById("hf-action-status");
  if (!repoId) return;
  const origTxt = btnEl.textContent;
  btnEl.disabled = true;
  btnEl.textContent = "Pulling $0 GGUF...";
  if (statusEl) {
    statusEl.style.color = "var(--text-soft)";
    statusEl.textContent = `Pulling hf.co/${repoId} into Local Ollama (127.0.0.1:11434 · $0.00)...`;
  }
  try {
    const res = await fetch("/api/hf/ollama-pull", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ repo_id: repoId }),
    });
    const d = await res.json();
    if (!res.ok || !d.ok) {
      if (statusEl) {
        statusEl.style.color = "var(--warning, #d97706)";
        statusEl.textContent = d.error || `Could not pull ${repoId}. Run in terminal: ollama run hf.co/${repoId}`;
      }
      return;
    }
    if (statusEl) {
      statusEl.style.color = "var(--success, #16a34a)";
      statusEl.textContent = `Pulled ${d.ollama_model} ($0.00) -> routed into Chat selector!`;
    }
    routeHfModelToChat(d.studio_target, `${d.ollama_model} (HF Local GGUF · $0)`);
  } catch (err) {
    if (statusEl) {
      statusEl.style.color = "var(--warning, #d97706)";
      statusEl.textContent = `Ollama pull error: ${err.message || err}`;
    }
  } finally {
    btnEl.disabled = false;
    btnEl.textContent = origTxt;
  }
}

function renderHfModelsGrid(models) {
  const grid = document.getElementById("hf-models-grid");
  if (!grid) return;
  if (!Array.isArray(models) || !models.length) {
    grid.innerHTML = `<div style="font-size:12px; color:var(--muted);">No Hugging Face models matched this filter.</div>`;
    return;
  }
  grid.innerHTML = models.map((m) => {
    const fit = m.hardware_fit || {};
    const fitColor = fit.tier === "fits_8gb_local" ? "var(--success, #16a34a)" : (fit.tier === "hybrid_cpu_gpu" ? "var(--warning, #d97706)" : "var(--text-soft)");
    const provList = Array.isArray(m.live_providers) && m.live_providers.length
      ? `Providers: ${m.live_providers.join(", ")}`
      : "Weights on HF Hub";
    const diskBadge = m.cached_locally
      ? `<span class="branch-pill" style="border-color:var(--success, #16a34a); color:var(--success, #16a34a);">ON DISK · $0</span>`
      : "";

    let actionsHtml = "";
    if (m.is_gguf && m.ollama_target) {
      const chatLbl = `${m.id} (HF Local GGUF · $0)`;
      actionsHtml += `<button class="btn-mini" data-target="${escapeHtml(m.ollama_target)}" data-label="${escapeHtml(chatLbl)}" onclick="routeHfModelToChat(this.dataset.target, this.dataset.label)">Select in Chat ($0)</button>`;
      actionsHtml += `<button class="btn-mini" data-repo="${escapeHtml(m.id)}" onclick="pullAndSelectHfGguf(this)">Ollama Pull ($0)</button>`;
      if (m.is_vision) {
        actionsHtml += `<button class="btn-mini" data-target="${escapeHtml(m.ollama_target)}" data-label="${escapeHtml(chatLbl)}" onclick="routeHfModelToVideo(this.dataset.target, this.dataset.label, true)">Video VLM ($0)</button>`;
      }
    } else if (m.is_video && m.video_target) {
      const vidLbl = `${m.id} (HF Open-Weight Video)`;
      actionsHtml += `<button class="btn-mini" data-target="${escapeHtml(m.video_target)}" data-label="${escapeHtml(vidLbl)}" onclick="routeHfModelToVideo(this.dataset.target, this.dataset.label, false)">Open in Video Stage</button>`;
    } else {
      const hfLbl = `${m.id} (HF Router)`;
      actionsHtml += `<button class="btn-mini" data-target="${escapeHtml(m.hf_router_target)}" data-label="${escapeHtml(hfLbl)}" onclick="routeHfModelToChat(this.dataset.target, this.dataset.label)">Route via HF</button>`;
      if (m.is_vision) {
        actionsHtml += `<button class="btn-mini" data-target="${escapeHtml(m.hf_router_target)}" data-label="${escapeHtml(hfLbl)}" onclick="routeHfModelToVideo(this.dataset.target, this.dataset.label, true)">Use as Video VLM</button>`;
      }
    }
    if (m.url && String(m.url).startsWith("https://huggingface.co/")) {
      actionsHtml += `<a class="btn-mini" href="${escapeHtml(m.url)}" target="_blank" rel="noopener noreferrer" style="text-decoration:none; display:inline-flex; align-items:center;">HF Card</a>`;
    }

    return `
      <div style="padding:10px; border-radius:8px; border:1px solid var(--border); background:var(--bg-surface); display:flex; flex-direction:column; gap:6px;">
        <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:6px;">
          <div style="font-family:var(--font-mono); font-size:11.5px; font-weight:600; color:var(--text); word-break:break-all;">${escapeHtml(m.id)}</div>
          ${diskBadge}
        </div>
        <div style="font-family:var(--font-mono); font-size:10.5px; color:${fitColor};">${escapeHtml(fit.label || "")}</div>
        <div style="font-family:var(--font-mono); font-size:10px; color:var(--muted);">
          ${escapeHtml(m.pipeline_tag || "model")} · DL ${Number(m.downloads || 0).toLocaleString()} · Likes ${Number(m.likes || 0).toLocaleString()}
        </div>
        <div style="font-family:var(--font-mono); font-size:10px; color:var(--text-soft);">${escapeHtml(provList)}</div>
        <div style="display:flex; gap:5px; flex-wrap:wrap; margin-top:auto; padding-top:4px;">${actionsHtml}</div>
      </div>
    `;
  }).join("");
}

async function searchHfHubModels() {
  const q = (document.getElementById("hf-search-input")?.value || "").trim();
  const sort = document.getElementById("hf-sort-select")?.value || "trendingScore";
  const warm = document.getElementById("hf-warm-only")?.checked ? "1" : "0";
  const grid = document.getElementById("hf-models-grid");
  if (grid) grid.innerHTML = `<div style="font-family:var(--font-mono); font-size:11px; color:var(--muted);">Querying huggingface.co/models ($0.00 public Hub API)...</div>`;
  try {
    const params = new URLSearchParams({ q, task: activeHfTask, sort, warm_only: warm, limit: "12" });
    const res = await fetch(`/api/hf/models?${params.toString()}`);
    if (res.ok) {
      const d = await res.json();
      renderHfModelsGrid(d.models || []);
    }
  } catch (err) {
    if (grid) grid.innerHTML = `<div style="font-size:11.5px; color:var(--muted);">Hub search error: ${escapeHtml(String(err))}</div>`;
  }
}

async function loadHfHubStage() {
  searchHfHubModels();
  try {
    const res = await fetch("/api/hf/status");
    if (!res.ok) return;
    const d = await res.json();
    const s = d.safety || {};
    const billPill = document.getElementById("hf-billing-pill");
    const lockPill = document.getElementById("hf-lock-pill");
    const cachePill = document.getElementById("hf-cache-pill");
    const olPill = document.getElementById("hf-ollama-pill");
    const banner = document.getElementById("hf-safety-banner");
    const diskPill = document.getElementById("hf-disk-total-pill");
    const tbody = document.getElementById("hf-local-cache-body");

    if (billPill) {
      billPill.textContent = !s.can_pay ? "HF Card: NONE ($0.00 SAFE)" : "HF Card: ATTACHED";
    }
    if (lockPill) {
      lockPill.textContent = s.zero_spend_locked ? "Spend Lock: HARD $0.00" : "Spend Lock: Custom";
    }
    const cacheCount = Number(d.local_cache?.count || 0);
    const cacheMb = Number(d.local_cache?.total_size_mb || 0);
    if (cachePill) cachePill.textContent = `On Disk: ${cacheCount} repos ($0.00)`;
    if (diskPill) diskPill.textContent = `${cacheMb.toFixed(1)} MB on Disk`;
    if (olPill) olPill.textContent = d.ollama?.live ? `Local Ollama: LIVE (${(d.ollama.models || []).length})` : "Local Ollama: OFFLINE";
    if (banner && s.billing_summary) {
      banner.textContent = `${s.billing_summary} · RTX 3070 (8 GB VRAM) Hardware-Fit Active.`;
    }
    if (tbody) {
      const localList = Array.isArray(d.local_cache?.models) ? d.local_cache.models : [];
      if (!localList.length) {
        tbody.innerHTML = `<tr><td colspan="6" style="color:var(--muted);">No local Hugging Face repositories found in cache.</td></tr>`;
      } else {
        tbody.innerHTML = localList.map((item) => {
          const fmt = item.is_gguf ? "GGUF ($0 Ollama)" : (item.has_safetensors ? "Safetensors" : "Hub Snapshot");
          const actBtn = item.ollama_target
            ? `<button class="btn-mini" data-target="${escapeHtml(item.ollama_target)}" data-label="${escapeHtml(item.id + ' (Local Disk · $0)')}" onclick="routeHfModelToChat(this.dataset.target, this.dataset.label)">Use in Chat ($0)</button>`
            : `<span style="font-family:var(--font-mono); font-size:10.5px; color:var(--muted);">Local Cache</span>`;
          return `
            <tr>
              <td style="font-family:var(--font-mono); font-size:11px;">${escapeHtml(item.id)}</td>
              <td>${escapeHtml(fmt)}</td>
              <td style="font-family:var(--font-mono);">${Number(item.size_mb || 0).toFixed(1)} MB</td>
              <td style="font-family:var(--font-mono); font-size:10.5px;">${escapeHtml(item.hardware_fit?.label || "")}</td>
              <td style="font-family:var(--font-mono); font-size:10px; color:var(--muted);">${escapeHtml(item.cache_dir || "")}</td>
              <td>${actBtn}</td>
            </tr>
          `;
        }).join("");
      }
    }
  } catch (_) {}
}

function readImageInputAsDataUri(fileInputEl) {
  return new Promise((resolve, reject) => {
    const f = fileInputEl && fileInputEl.files && fileInputEl.files[0];
    if (!f) { resolve(null); return; }
    const reader = new FileReader();
    reader.onload = () => resolve(typeof reader.result === "string" ? reader.result : null);
    reader.onerror = () => reject(new Error("Could not read image frame"));
    reader.readAsDataURL(f);
  });
}

function onVideoFileChosen(file) {
  if (!file) return;
  currentVideoFileObj = file;
  if (currentVideoBlobUrl) {
    try { URL.revokeObjectURL(currentVideoBlobUrl); } catch (_) {}
  }
  currentVideoBlobUrl = URL.createObjectURL(file);
  const player = document.getElementById("vid-preview-player");
  const st = document.getElementById("vid-analyze-status");
  if (player) {
    player.src = currentVideoBlobUrl;
    player.style.display = "block";
  }
  if (st) st.textContent = `Loaded '${file.name}' (${(file.size / (1024 * 1024)).toFixed(2)} MB). Ready to CPU-gate & analyze in cloud.`;
}

function seekVideoPreview(sec) {
  const player = document.getElementById("vid-preview-player");
  if (player && player.src) {
    try {
      player.currentTime = Math.max(0, Number(sec) || 0);
      player.play().catch(() => {});
    } catch (_) {}
  }
}

async function extractFramesFromVideoFile(file, intervalSec = 4, maxSampled = 24) {
  const player = document.getElementById("vid-preview-player");
  const canvas = document.getElementById("vid-sample-canvas");
  if (!player || !canvas || !canvas.getContext) throw new Error("Canvas video sampler unavailable");
  if (!currentVideoBlobUrl) {
    currentVideoBlobUrl = URL.createObjectURL(file);
    player.src = currentVideoBlobUrl;
    player.style.display = "block";
  }

  await new Promise((resolve, reject) => {
    if (player.readyState >= 1 && Number.isFinite(player.duration) && player.duration > 0) {
      resolve();
      return;
    }
    const onMeta = () => { player.removeEventListener("error", onErr); resolve(); };
    const onErr = () => { player.removeEventListener("loadedmetadata", onMeta); reject(new Error("Browser could not decode video metadata")); };
    player.addEventListener("loadedmetadata", onMeta, { once: true });
    player.addEventListener("error", onErr, { once: true });
  });

  const duration = Number.isFinite(player.duration) && player.duration > 0 ? player.duration : 10;
  const step = Math.max(1, Number(intervalSec) || 4);
  const timestamps = [];
  for (let t = 0; t < duration && timestamps.length < maxSampled; t += step) {
    timestamps.push(Math.min(duration - 0.05, Math.max(0, Number(t.toFixed(2)))));
  }
  if (!timestamps.length) timestamps.push(0);

  const srcW = player.videoWidth || 640;
  const srcH = player.videoHeight || 360;
  const targetW = Math.min(480, Math.max(240, srcW));
  const targetH = Math.max(135, Math.round(targetW * (srcH / Math.max(1, srcW))));
  canvas.width = targetW;
  canvas.height = targetH;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });

  const tiny = document.createElement("canvas");
  tiny.width = 64;
  tiny.height = 36;
  const tinyCtx = tiny.getContext("2d", { willReadFrequently: true });

  const frames = [];
  let prevTinyData = null;

  for (const ts of timestamps) {
    await new Promise((resolve) => {
      const doneSeek = () => resolve();
      player.addEventListener("seeked", doneSeek, { once: true });
      player.currentTime = ts;
    });
    ctx.drawImage(player, 0, 0, targetW, targetH);
    tinyCtx.drawImage(player, 0, 0, 64, 36);
    const imgData = tinyCtx.getImageData(0, 0, 64, 36).data;

    let mseSum = 0;
    let lumaSum = 0;
    let lumaMax = 0;
    const nPx = 64 * 36;
    const lumaVals = new Float32Array(nPx);
    for (let i = 0; i < nPx; i++) {
      const idx = i * 4;
      const luma = 0.299 * imgData[idx] + 0.587 * imgData[idx + 1] + 0.114 * imgData[idx + 2];
      lumaVals[i] = luma;
      lumaSum += luma;
      if (luma > lumaMax) lumaMax = luma;
      if (prevTinyData) {
        const dR = imgData[idx] - prevTinyData[idx];
        const dG = imgData[idx + 1] - prevTinyData[idx + 1];
        const dB = imgData[idx + 2] - prevTinyData[idx + 2];
        mseSum += (dR * dR + dG * dG + dB * dB) / 3.0;
      }
    }
    const meanLuma = lumaSum / nPx;
    let varSum = 0;
    for (let i = 0; i < nPx; i++) {
      const diff = lumaVals[i] - meanLuma;
      varSum += diff * diff;
    }
    const mseDelta = prevTinyData ? Number((mseSum / nPx).toFixed(3)) : 255.0;
    prevTinyData = new Uint8ClampedArray(imgData);

    frames.push({
      timestamp_s: ts,
      data_uri: canvas.toDataURL("image/jpeg", 0.78),
      mse_delta: mseDelta,
      metrics: {
        brightness: Number((meanLuma / 255.0).toFixed(4)),
        contrast: Number(Math.min(1.0, Math.sqrt(varSum / nPx) / 128.0).toFixed(4)),
        intensity: Number((lumaMax / 255.0).toFixed(4)),
      },
    });
  }
  return frames;
}

function getStoredVideoInteractionMap() {
  try {
    const raw = localStorage.getItem("jupiter_video_interaction_ids");
    const parsed = raw ? JSON.parse(raw) : {};
    return parsed && typeof parsed === "object" ? parsed : {};
  } catch (_) {
    return {};
  }
}

function storeVideoInteractionId(filename, interactionId) {
  if (!filename || !interactionId) return;
  try {
    const map = getStoredVideoInteractionMap();
    map[String(filename)] = String(interactionId);
    localStorage.setItem("jupiter_video_interaction_ids", JSON.stringify(map));
  } catch (_) {}
}

function useVideoInteractionId(btn) {
  const iid = btn?.dataset?.iid || "";
  const prevEl = document.getElementById("vid-gen-prev-id");
  if (prevEl && iid) {
    prevEl.value = iid;
    prevEl.focus();
    showToast("Loaded previous_interaction_id for cloud edit/extend");
  }
}

function renderVideoSceneList(targetEl, scenes, clickable = true) {
  if (!targetEl) return;
  if (!Array.isArray(scenes) || !scenes.length) {
    targetEl.innerHTML = `<div style="font-size:11.5px; color:var(--muted);">No indexed scenes matched yet.</div>`;
    return;
  }
  targetEl.innerHTML = scenes.map((s) => {
    const rawTs = Number(s.timestamp_s);
    const safeTs = Number.isFinite(rawTs) ? rawTs : 0;
    return `
    <div style="padding:8px 10px; border-radius:8px; border:1px solid var(--border); background:var(--bg-surface); ${clickable ? "cursor:pointer;" : ""}" ${clickable ? `onclick="seekVideoPreview(${safeTs})"` : ""}>
      <div style="display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:3px;">
        <span class="mem-topic-pill" style="margin:0;">${escapeHtml(s.timestamp_label || "00:00")} · ${escapeHtml(s.video_name || s.video_slug || "clip")}</span>
        <span style="font-family:var(--font-mono); font-size:10px; color:var(--muted);">${s.mood ? escapeHtml(s.mood) : ""}</span>
      </div>
      <div style="font-weight:600; font-size:12px; color:var(--text);">${escapeHtml(s.label || "Scene Marker")}</div>
      <div style="font-size:11.5px; color:var(--text-soft); margin-top:2px;">${escapeHtml(s.summary || "")}</div>
    </div>
  `;
  }).join("");
}

let cachedVideoCatalog = [];

function syncVideoGenSetupBanner() {
  const sel = document.getElementById("vid-gen-target");
  const setupBox = document.getElementById("vid-gen-setup-note");
  if (!sel || !setupBox) return;
  const targetVal = sel.value || "gemini:gemini-omni-1.2-flash";
  const match = cachedVideoCatalog.find((c) => c.target === targetVal);
  if (match && !match.ready) {
    setupBox.style.display = "block";
    setupBox.textContent = `Add ${match.env_var}=your_key to .env and restart Jupiter Studio to run ${match.label} (0 MB VRAM).`;
  } else if (!cachedVideoCatalog.length) {
    setupBox.style.display = "none";
  } else {
    setupBox.style.display = "none";
  }
}

function onVideoGenTargetChange() {
  syncVideoGenSetupBanner();
  updateVideoCostEstimate();
}

function applyVideoPreset(kind) {
  const sel = document.getElementById("vid-gen-target");
  const resEl = document.getElementById("vid-gen-res");
  const durEl = document.getElementById("vid-gen-duration");
  if (kind === "draft") {
    if (resEl) resEl.value = "360p";
    if (durEl) durEl.value = "5";
    const draftPref = cachedVideoCatalog.find((c) => c.tier === "draft" && c.ready)
      || cachedVideoCatalog.find((c) => c.ready)
      || cachedVideoCatalog.find((c) => c.tier === "draft");
    if (sel && draftPref) sel.value = draftPref.target;
    showToast("Applied Draft preset (360p · 5s · low cost)");
  } else {
    if (resEl) resEl.value = "1080p";
    if (durEl) durEl.value = "10";
    const heroPref = cachedVideoCatalog.find((c) => c.tier === "hero" && c.ready)
      || cachedVideoCatalog.find((c) => c.ready)
      || cachedVideoCatalog.find((c) => c.target === "gemini:gemini-omni-1.2-flash");
    if (sel && heroPref) sel.value = heroPref.target;
    showToast("Applied Hero preset (1080p · 10s · flagship)");
  }
  onVideoGenTargetChange();
}

async function updateVideoCostEstimate() {
  const bar = document.getElementById("vid-gen-cost-bar");
  const target = document.getElementById("vid-gen-target")?.value || "gemini:gemini-omni-1.2-flash";
  const resolution = document.getElementById("vid-gen-res")?.value || "720p";
  const duration = Number(document.getElementById("vid-gen-duration")?.value || 5);
  const rawCap = (document.getElementById("vid-gen-max-usd")?.value || "").trim();
  if (!bar) return;
  try {
    const qs = new URLSearchParams({ target, duration: String(duration), resolution });
    if (rawCap !== "") qs.set("max_budget_usd", rawCap);
    const res = await fetch(`/api/video/estimate?${qs.toString()}`);
    if (!res.ok) return;
    const est = await res.json();
    const estUsd = Number(est.estimated_cost_usd || 0).toFixed(2);
    const rateUsd = Number(est.rate_per_sec_usd || 0).toFixed(2);
    const capTxt = est.max_budget_usd != null ? `Cap $${Number(est.max_budget_usd).toFixed(2)}` : "No Cap";
    const statusTxt = est.within_budget ? "WITHIN CAP" : "OVER CAP (BLOCKED)";
    bar.style.borderColor = est.within_budget ? "var(--border)" : "var(--red)";
    bar.style.color = est.within_budget ? "var(--text-soft)" : "var(--red)";
    bar.textContent = `Pre-Flight Estimate: $${estUsd} USD (${est.duration_s}s ${est.resolution} x $${rateUsd}/s · ${est.provider}) | ${capTxt} · ${statusTxt}`;
  } catch (_) {}
}

function renderVideoSpendLedger(data) {
  const spendPill = document.getElementById("vid-ledger-spend-pill");
  const gatedPill = document.getElementById("vid-ledger-gated-pill");
  const chainPill = document.getElementById("vid-ledger-chain-pill");
  const body = document.getElementById("vid-ledger-body");
  const s = data?.summary || {};
  if (spendPill) spendPill.textContent = `Est. Spend: $${Number(s.total_est_spend_usd || 0).toFixed(2)}`;
  if (gatedPill) gatedPill.textContent = `Frames Gated: ${Number(s.total_frames_skipped || 0)}`;
  if (chainPill) chainPill.textContent = data?.ledger_valid === false ? "SHA-256 ALERT" : `SHA-256 Valid (${Number(data?.event_count || 0)})`;
  if (!body) return;
  const entries = Array.isArray(data?.entries) ? data.entries : [];
  if (!entries.length) {
    body.innerHTML = `<tr><td colspan="6" style="color:var(--muted);">No cloud video jobs recorded in control_plane_ledger yet.</td></tr>`;
    return;
  }
  body.innerHTML = entries.map((e) => {
    const isGen = e.event === "cloud_video_generate";
    const kind = isGen ? "GENERATE" : "ANALYZE";
    const scope = isGen
      ? `${Number(e.duration_s || 0)}s · ${e.resolution || "720p"}`
      : `Skipped ${Number(e.frames_skipped || 0)}/${Number(e.frames_total || 0)}`;
    const costStr = isGen ? `$${Number(e.est_cost_usd || 0).toFixed(2)}` : "$0.00 (Gated)";
    return `
      <tr>
        <td>${escapeHtml(kind)}</td>
        <td>${escapeHtml(e.provider || "")} · ${escapeHtml(e.model || "")}</td>
        <td>${escapeHtml(scope)}</td>
        <td>${escapeHtml(costStr)}</td>
        <td>${Number(e.local_vram_mb || 0)} MB</td>
        <td>${escapeHtml(e.event_id || "")}</td>
      </tr>
    `;
  }).join("");
}

async function loadVideoSpendLedger() {
  try {
    const res = await fetch("/api/video/ledger");
    if (res.ok) renderVideoSpendLedger(await res.json());
  } catch (_) {}
}

async function loadCloudVideoStage() {
  try {
    const [stRes, scRes, ldRes] = await Promise.all([
      fetch("/api/video/status"),
      fetch("/api/video/scenes"),
      fetch("/api/video/ledger"),
    ]);
    if (stRes.ok) {
      const d = await stRes.json();
      const anPill = document.getElementById("vid-analyzer-pill");
      const genPill = document.getElementById("vid-generator-pill");
      const storPill = document.getElementById("vid-storage-pill");
      const destPill = document.getElementById("vid-gen-dest-pill");
      const outGrid = document.getElementById("vid-outputs-grid");
      const targetSel = document.getElementById("vid-gen-target");
      const anReady = Boolean(d.analyzer?.ready);
      const genReady = Boolean(d.generator?.ready);
      if (anPill) anPill.textContent = `Analyzer: ${anReady ? "READY (Cloud)" : "OFFLINE"}`;
      if (genPill) genPill.textContent = `Video Gen: ${genReady ? "READY (Cloud)" : "SET API KEY"}`;
      if (storPill) storPill.textContent = `Output: ${d.generator?.output_dir || "./outputs/video"}`;
      if (destPill) destPill.textContent = `0 MB VRAM -> ${d.generator?.output_dir || "./outputs/video"}`;

      cachedVideoCatalog = Array.isArray(d.generator?.catalog) ? d.generator.catalog : [];
      if (targetSel && cachedVideoCatalog.length) {
        const prevVal = targetSel.value;
        targetSel.innerHTML = cachedVideoCatalog.map((item) => {
          const badge = item.ready ? "READY" : `SET ${item.env_var}`;
          return `<option value="${escapeHtml(item.target)}">${escapeHtml(item.label)} [${escapeHtml(badge)}]</option>`;
        }).join("");
        if (cachedVideoCatalog.some((c) => c.target === prevVal)) targetSel.value = prevVal;
      }
      syncVideoGenSetupBanner();
      updateVideoCostEstimate();

      if (outGrid) {
        const vids = Array.isArray(d.outputs) ? d.outputs : [];
        const iidMap = getStoredVideoInteractionMap();
        if (!vids.length) {
          outGrid.innerHTML = `<div style="font-size:11.5px; color:var(--muted);">No cloud-generated .mp4 clips saved yet.</div>`;
        } else {
          outGrid.innerHTML = vids.map((v) => {
            const safeUrl = String(v.video_url || "").startsWith("/api/video/outputs/") ? v.video_url : "";
            const storedIid = v.interaction_id || iidMap[String(v.filename || "")] || "";
            const iidBtn = storedIid
              ? `<button class="btn-mini" data-iid="${escapeHtml(storedIid)}" onclick="useVideoInteractionId(this)" style="margin-top:2px;">Use Interaction ID</button>`
              : "";
            return `
              <div style="padding:8px; border-radius:8px; border:1px solid var(--border); background:var(--bg-surface); display:flex; flex-direction:column; gap:6px;">
                ${safeUrl ? `<video controls preload="metadata" src="${escapeHtml(safeUrl)}" style="width:100%; max-height:160px; border-radius:6px; background:#000;"></video>` : ""}
                <div style="font-family:var(--font-mono); font-size:10.5px; color:var(--text); word-break:break-all;">${escapeHtml(v.filename || "clip.mp4")}</div>
                <div style="font-family:var(--font-mono); font-size:10px; color:var(--muted);">${Number(v.size_mb || 0)} MB · 0 MB Local VRAM</div>
                ${iidBtn}
              </div>
            `;
          }).join("");
        }
      }
    }
    if (scRes.ok) {
      const sd = await scRes.json();
      renderVideoSceneList(document.getElementById("vid-vault-scenes"), sd.scenes || [], false);
    }
    if (ldRes.ok) {
      renderVideoSpendLedger(await ldRes.json());
    }
  } catch (_) {}
}

async function runCloudVideoAnalyze() {
  const btn = document.getElementById("btn-vid-analyze");
  const st = document.getElementById("vid-analyze-status");
  const met = document.getElementById("vid-analyze-metrics");
  const listEl = document.getElementById("vid-scene-results");
  if (!currentVideoFileObj) {
    showToast("Choose a video file first");
    return;
  }
  const target = document.getElementById("vid-analyze-model")?.value || "cloud:MiniCPM-V-4.7-35B-A3B";
  const intervalSec = Number(document.getElementById("vid-sample-interval")?.value || 4);
  const maxCloud = Number(document.getElementById("vid-max-frames")?.value || 8);
  const promptHint = document.getElementById("vid-prompt-hint")?.value || "";
  const saveVault = Boolean(document.getElementById("vid-save-vault")?.checked);

  if (btn) btn.disabled = true;
  if (st) st.textContent = "Sampling keyframes on CPU & computing pixel MSE deltas...";
  try {
    const frames = await extractFramesFromVideoFile(currentVideoFileObj, intervalSec, 24);
    if (st) st.textContent = `Sending ${frames.length} sampled frames through CPU gate -> ${target} (0 MB VRAM)...`;
    const res = await fetch("/api/video/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        video_name: currentVideoFileObj.name,
        target,
        prompt_hint: promptHint,
        max_cloud_frames: maxCloud,
        save_to_vault: saveVault,
        frames,
      }),
    });
    const d = await res.json();
    if (!res.ok || !d.ok) throw new Error(d.error || `HTTP ${res.status}`);
    if (st) st.textContent = `Indexed ${d.scenes?.length || 0} scene(s) via ${d.model} [${d.provider}] in ${Math.round(d.total_ms || 0)} ms.`;
    if (met) {
      met.style.display = "block";
      met.textContent = `Sampled: ${d.frames_total} | CPU Gate Skipped: ${d.frames_skipped} (${d.frames_skipped_pct}%) | Cloud Offloaded: ${d.frames_offloaded} | Gate Latency: ${d.gate_ms} ms | Local VRAM: ${d.local_vram_mb} MB`;
    }
    renderVideoSceneList(listEl, d.scenes || [], true);
    loadCloudVideoStage();
    loadMemoryVault();
    showToast(`Cloud video indexed (${d.frames_skipped_pct}% static frames skipped)`);
  } catch (err) {
    if (st) st.textContent = `Analyze failed: ${err.message || err}`;
    showToast(err.message || "Cloud video analysis failed");
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function searchIndexedScenes() {
  const q = (document.getElementById("vid-scene-search")?.value || "").trim();
  try {
    const res = await fetch(`/api/video/scenes?q=${encodeURIComponent(q)}`);
    if (!res.ok) return;
    const d = await res.json();
    renderVideoSceneList(document.getElementById("vid-vault-scenes"), d.scenes || [], false);
  } catch (_) {}
}

async function runCloudVideoGenerate() {
  const btn = document.getElementById("btn-vid-generate");
  const st = document.getElementById("vid-gen-status");
  const prompt = (document.getElementById("vid-gen-prompt")?.value || "").trim();
  if (!prompt) {
    showToast("Enter a video generation prompt");
    return;
  }
  const target = document.getElementById("vid-gen-target")?.value || "gemini:gemini-omni-1.2-flash";
  const aspect_ratio = document.getElementById("vid-gen-aspect")?.value || "16:9";
  const resolution = document.getElementById("vid-gen-res")?.value || "720p";
  const duration = Number(document.getElementById("vid-gen-duration")?.value || 5);
  const previous_interaction_id = (document.getElementById("vid-gen-prev-id")?.value || "").trim() || null;
  const rawCap = (document.getElementById("vid-gen-max-usd")?.value || "").trim();
  const max_budget_usd = rawCap !== "" ? Number(rawCap) : null;

  if (btn) btn.disabled = true;
  if (st) st.textContent = `Dispatching ${target} job to cloud (0 MB Local VRAM)...`;
  try {
    const first_frame_data_uri = await readImageInputAsDataUri(document.getElementById("vid-gen-first-frame"));
    const last_frame_data_uri = await readImageInputAsDataUri(document.getElementById("vid-gen-last-frame"));
    const res = await fetch("/api/video/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        target,
        prompt,
        aspect_ratio,
        resolution,
        duration,
        max_budget_usd,
        first_frame_data_uri,
        last_frame_data_uri,
        previous_interaction_id,
      }),
    });
    const d = await res.json();
    if (!res.ok || !d.ok) throw new Error(d.error || d.setup_hint || `HTTP ${res.status}`);
    if (st) {
      const iid = d.interaction_id ? ` · ID: ${d.interaction_id}` : "";
      const est = d.estimated_cost_usd != null ? ` · Est. $${Number(d.estimated_cost_usd).toFixed(2)}` : "";
      st.textContent = `Saved ${d.filename} (${(Number(d.size_bytes || 0) / (1024 * 1024)).toFixed(2)} MB${est}) · 0 MB Local VRAM${iid}`;
    }
    if (d.interaction_id) {
      storeVideoInteractionId(d.filename, d.interaction_id);
      const prevEl = document.getElementById("vid-gen-prev-id");
      if (prevEl) prevEl.value = d.interaction_id;
    }
    loadCloudVideoStage();
    loadMemoryVault();
    showToast(`Cloud video saved: ${d.filename}`);
  } catch (err) {
    if (st) st.textContent = `Generate notice: ${err.message || err}`;
    showToast(err.message || "Cloud video generation unavailable");
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function loadRecoveryBanner() {
  const banner = document.getElementById("recovery-banner");
  const listEl = document.getElementById("recovery-list");
  if (!banner || !listEl) return;
  try {
    const res = await fetch("/api/ops/recovery");
    if (!res.ok) return;
    const data = await res.json();
    const items = Array.isArray(data.recoverable) ? data.recoverable : [];
    if (!items.length) {
      banner.style.display = "none";
      listEl.innerHTML = "";
      return;
    }
    listEl.innerHTML = "";
    items.slice(0, 4).forEach((item) => {
      const chip = document.createElement("div");
      chip.style.cssText = "display:inline-flex; align-items:center; gap:6px; padding:3px 8px; border-radius:7px; border:1px solid var(--border); background:var(--bg-surface); font-size:11.5px;";
      const lbl = document.createElement("span");
      lbl.textContent = `${item.state || "RECOVERING"}: ${String(item.objective || item.operation_id).slice(0, 56)}`;
      const btnRes = document.createElement("button");
      btnRes.className = "btn-mini";
      btnRes.style.padding = "2px 7px";
      btnRes.textContent = "Resume";
      btnRes.onclick = () => resumeRecoveredOp(item.operation_id, item.objective || "");
      const btnDis = document.createElement("button");
      btnDis.className = "btn-mini";
      btnDis.style.padding = "2px 7px";
      btnDis.textContent = "Dismiss";
      btnDis.onclick = () => dismissRecoveredOp(item.operation_id);
      chip.append(lbl, btnRes, btnDis);
      listEl.appendChild(chip);
    });
    banner.style.display = "flex";
  } catch (_) {}
}

async function resumeRecoveredOp(opId, objective) {
  await dismissRecoveredOp(opId, true);
  switchStageView("ops");
  const inp = document.getElementById("prompt-input");
  if (inp && objective) {
    inp.value = objective;
    autoGrowPrompt(inp);
    sendPrompt();
  }
}

async function dismissRecoveredOp(opId, quiet = false) {
  try {
    await fetch("/api/ops/recovery/dismiss", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ operation_id: opId }),
    });
    if (!quiet) showToast(`Dismissed recovery entry ${opId}`);
    loadRecoveryBanner();
    if (activeStageView === "control") loadControlCentre();
  } catch (_) {}
}

async function loadControlCentre() {
  try {
    const [hRes, pRes, lRes, mRes] = await Promise.all([
      fetch("/api/control-plane/health"),
      fetch("/api/plugins"),
      fetch("/api/ops/ledger"),
      fetch("/api/models"),
    ]);
    if (hRes.ok) {
      const h = await hRes.json();
      const hb = document.getElementById("cc-health-badge");
      if (hb) hb.textContent = `${String(h.status || "healthy").toUpperCase()} · ${Math.round(h.latency_ms || 0)} ms`;
      const lb = document.getElementById("cc-ledger-badge");
      const led = h.subsystems?.ledger || {};
      if (lb) lb.textContent = `${led.valid ? "LEDGER VALID" : "LEDGER ALERT"} · ${Number(led.event_count || 0)} events`;
      const kpiH = document.getElementById("cc-kpi-health");
      const openBreakers = (Array.isArray(h.breakers) ? h.breakers : []).filter((b) => String(b.state || "").toUpperCase() === "OPEN").length;
      const provOnline = Array.isArray(h.subsystems?.providers?.online) ? h.subsystems.providers.online.length : 0;
      let healthScore = 0;
      const ptsLedger = led.valid ? 30 : 0;
      const ptsPlane = String(h.status || "").toLowerCase() === "healthy" ? 25 : 0;
      const ptsProv = provOnline > 0 ? 25 : 10;
      const ptsBrk = Math.max(0, 20 - openBreakers * 5);
      healthScore = ptsLedger + ptsPlane + ptsProv + ptsBrk;
      const band = healthScore >= 85 ? "GREEN" : (healthScore >= 60 ? "AMBER" : "RED");
      if (kpiH) kpiH.textContent = `${healthScore} / 100 · ${band}`;
      const kpiHb = document.getElementById("cc-kpi-health-breakdown");
      if (kpiHb) kpiHb.textContent = `Ledger ${ptsLedger}/30 · Plane ${ptsPlane}/25 · Prov ${ptsProv}/25 · Brk ${ptsBrk}/20`;
      const capProv = document.getElementById("cap-provider");
      if (capProv) capProv.textContent = provOnline > 0 ? `${provOnline} ONLINE · GREEN` : "LOCAL ONLY · AMBER";
      const capMod = document.getElementById("cap-model");
      const selCount = document.getElementById("target-selector")?.options?.length || 0;
      if (capMod) capMod.textContent = selCount > 0 ? `${selCount} TARGETS · GREEN` : "STANDBY · AMBER";
      const kpiM = document.getElementById("cc-kpi-model");
      const selEl = document.getElementById("target-selector");
      if (kpiM && selEl) kpiM.textContent = selEl.value || "auto:d3";
      const kpiL = document.getElementById("cc-kpi-latency");
      if (kpiL) kpiL.textContent = formatLedgerLatency(h.latency_ms || 0);

      const bBody = document.getElementById("cc-breakers-body");
      if (bBody) {
        const breakers = Array.isArray(h.breakers) ? h.breakers : [];
        if (!breakers.length) {
          bBody.innerHTML = `<tr><td colspan="4" style="color:var(--muted);">All providers nominal (no tripped breakers recorded yet).</td></tr>`;
        } else {
          bBody.innerHTML = "";
          breakers.forEach((b) => {
            const tr = document.createElement("tr");
            tr.innerHTML = `<td>${escapeHtml(b.name)}</td><td>${escapeHtml(b.state)}</td><td>${Number(b.failures || 0)} / ${Number(b.failure_threshold || 5)}</td><td></td>`;
            const rstBtn = document.createElement("button");
            rstBtn.className = "btn-mini";
            rstBtn.style.padding = "2px 8px";
            rstBtn.textContent = "Reset";
            rstBtn.onclick = () => resetCircuitBreakers(b.name);
            tr.lastElementChild.appendChild(rstBtn);
            bBody.appendChild(tr);
          });
        }
      }
    }

    if (mRes.ok) {
      const m = await mRes.json();
      const pGrid = document.getElementById("cc-providers-grid");
      const provEntries = Object.entries(m.providers || {}).filter(([k]) => k !== "auto");
      const readyCount = provEntries.filter(([, info]) => Boolean(info && info.ready)).length;
      const kpiProv = document.getElementById("cc-kpi-providers");
      if (kpiProv) kpiProv.textContent = `${readyCount} / ${provEntries.length} ready`;
      if (pGrid) {
        pGrid.innerHTML = "";
        provEntries.forEach(([k, info]) => {
          const pill = document.createElement("span");
          pill.className = "branch-pill";
          if (info?.ready) {
            pill.style.borderColor = "rgba(248, 250, 252, 0.55)";
            pill.style.background = "rgba(248, 250, 252, 0.11)";
            pill.style.color = "#F8FAFC";
            pill.style.fontWeight = "700";
          } else {
            pill.style.borderColor = "var(--border)";
            pill.style.color = "var(--muted)";
          }
          pill.title = info?.reason || "Ready";
          pill.textContent = `${k}: ${info?.ready ? "READY" : "OFFLINE"}`;
          pGrid.appendChild(pill);
        });
      }
    }

    if (pRes.ok) {
      const p = await pRes.json();
      const plugGrid = document.getElementById("cc-plugins-grid");
      if (plugGrid) {
        plugGrid.innerHTML = "";
        (p.loaded || []).forEach((pack) => {
          const card = document.createElement("div");
          card.className = "cc-card";
          const policyText = pack.require_human_approval ? "Approval Required" : "Auto-Approved Read-Only";
          card.innerHTML = `
            <div class="cc-card-head">
              <strong style="color:var(--text);">${escapeHtml(pack.name)}</strong>
              <span class="branch-pill">${escapeHtml(policyText)}</span>
            </div>
            <div style="font-size:11px; color:var(--muted); font-family:var(--font-mono);">SDK v${escapeHtml(pack.sdk_version)} · ${escapeHtml((pack.permissions || []).join(", "))}</div>
          `;
          const btnRow = document.createElement("div");
          btnRow.style.cssText = "display:flex; flex-wrap:wrap; gap:6px; margin-top:4px;";
          (pack.operations || []).forEach((opName) => {
            const b = document.createElement("button");
            b.className = "btn-mini";
            b.textContent = `Run ${opName.split(".").pop()}`;
            b.onclick = () => runPluginOperation(opName, false);
            btnRow.appendChild(b);
          });
          card.appendChild(btnRow);
          plugGrid.appendChild(card);
        });
      }
    }

    if (lRes.ok) {
      const l = await lRes.json();
      lastLedgerRuns = Array.isArray(l.runs) ? l.runs : [];
      const kpiOps = document.getElementById("cc-kpi-ops");
      if (kpiOps) {
        const totalOps = typeof l.total_runs === "number" ? l.total_runs : lastLedgerRuns.length;
        kpiOps.textContent = String(totalOps);
      }
      renderOperationsLedger();
    }
    renderConnectorSnippet(activeConnectorTab);
    await Promise.all([
      loadLiveTelemetry(false),
      loadDevCloudStatus(),
      loadFabricTelemetry(false),
      loadGatewayTelemetry(),
      loadOsResources(),
    ]);
  } catch (_) {}
}

let telemetryPollTimer = null;
let telemetryPollEnabled = true;

function startTelemetryPolling() {
  stopTelemetryPolling();
  if (!telemetryPollEnabled) return;
  telemetryPollTimer = setInterval(() => {
    if (activeStageView === "control" && !document.hidden) {
      loadLiveTelemetry(false);
    }
  }, 4000);
}

function stopTelemetryPolling() {
  if (telemetryPollTimer) {
    clearInterval(telemetryPollTimer);
    telemetryPollTimer = null;
  }
}

function toggleTelemetryPolling() {
  telemetryPollEnabled = !telemetryPollEnabled;
  const btn = document.getElementById("btn-telem-poll");
  if (btn) {
    btn.textContent = telemetryPollEnabled ? "Live Poll: ON" : "Live Poll: PAUSED";
    btn.classList.toggle("active", telemetryPollEnabled);
  }
  if (telemetryPollEnabled && activeStageView === "control") {
    loadLiveTelemetry(true);
    startTelemetryPolling();
  } else {
    stopTelemetryPolling();
  }
}

function renderSparklineCanvas(containerEl, values, strokeColor, emptyText, secondaryValues = null, secondaryColor = "#38BDF8") {
  if (!containerEl) return;
  const nums = (Array.isArray(values) ? values : []).map((v) => Number(v)).filter((v) => Number.isFinite(v));
  if (!nums.length) {
    containerEl.innerHTML = `<span style="font-family:var(--font-mono); font-size:10.5px; color:var(--muted);">${escapeHtml(emptyText || "Awaiting samples...")}</span>`;
    return;
  }
  let canvas = containerEl.querySelector("canvas");
  if (!canvas) {
    containerEl.innerHTML = "";
    canvas = document.createElement("canvas");
    containerEl.appendChild(canvas);
  }
  const rectW = Math.max(220, containerEl.clientWidth || 240);
  const rectH = Math.max(48, containerEl.clientHeight || 50);
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  canvas.width = Math.round(rectW * dpr);
  canvas.height = Math.round(rectH * dpr);
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, rectW, rectH);

  const series = nums.length === 1 ? [nums[0], nums[0]] : nums;
  const secNums = Array.isArray(secondaryValues)
    ? secondaryValues.map((v) => Number(v)).filter((v) => Number.isFinite(v))
    : [];
  const secSeries = secNums.length ? (secNums.length === 1 ? [secNums[0], secNums[0]] : secNums) : [];
  const combined = secSeries.length ? series.concat(secSeries) : series;
  const minV = Math.min(...combined);
  const maxV = Math.max(...combined);
  const span = Math.max(1e-6, maxV - minV);
  const padX = 6;
  const padY = 6;
  const toPoints = (arr) => arr.map((v, i) => {
    const x = padX + (i / Math.max(1, arr.length - 1)) * (rectW - padX * 2);
    const norm = (maxV === minV) ? 0.5 : (v - minV) / span;
    const y = (rectH - padY) - norm * (rectH - padY * 2);
    return [x, y];
  });

  const pts = toPoints(series);
  ctx.beginPath();
  ctx.moveTo(padX, rectH - 2);
  pts.forEach(([x, y]) => ctx.lineTo(x, y));
  ctx.lineTo(rectW - padX, rectH - 2);
  ctx.closePath();
  ctx.globalAlpha = 0.16;
  ctx.fillStyle = strokeColor;
  ctx.fill();
  ctx.globalAlpha = 1.0;

  ctx.beginPath();
  pts.forEach(([x, y], i) => {
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.strokeStyle = strokeColor;
  ctx.lineWidth = 2;
  ctx.lineJoin = "round";
  ctx.lineCap = "round";
  ctx.stroke();

  if (secSeries.length) {
    const secPts = toPoints(secSeries);
    ctx.beginPath();
    secPts.forEach(([x, y], i) => {
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.strokeStyle = secondaryColor;
    ctx.lineWidth = 1.5;
    ctx.setLineDash([4, 3]);
    ctx.stroke();
    ctx.setLineDash([]);
  }
}

function renderLatencyHistogramBars(containerEl, buckets) {
  if (!containerEl) return;
  const arr = Array.isArray(buckets) ? buckets : [];
  if (!arr.length || arr.every((b) => Number(b.count || 0) === 0)) {
    containerEl.innerHTML = `<span style="font-family:var(--font-mono); font-size:10.5px; color:var(--muted);">No latency samples yet</span>`;
    return;
  }
  const maxC = Math.max(1, ...arr.map((b) => Number(b.count || 0)));
  const colsHtml = arr.map((b, i) => {
    const cnt = Number(b.count || 0);
    const pct = cnt > 0 ? Math.max(14, Math.round((cnt / maxC) * 100)) : 6;
    const warnCls = i >= arr.length - 1 && cnt > 0 ? " warn" : "";
    const op = cnt > 0 ? "0.9" : "0.22";
    const lbl = String(b.label || "");
    return `
      <div class="telem-hist-col" title="${escapeHtml(lbl)}: ${cnt} run(s)">
        <div class="telem-hist-bar${warnCls}" style="height:${pct}%; opacity:${op};"></div>
        <span class="telem-hist-lbl">${escapeHtml(lbl)}</span>
      </div>
    `;
  }).join("");
  containerEl.innerHTML = `<div class="telem-hist-wrap">${colsHtml}</div>`;
}

async function loadLiveTelemetry(force = false) {
  try {
    const res = await fetch(`/api/telemetry/live?force=${force ? "1" : "0"}`);
    if (!res.ok) return;
    const d = await res.json();
    const cur = d.current || {};
    const hist = Array.isArray(d.history) ? d.history : [];
    const tp = d.throughput || {};
    const lat = d.latency || {};

    const devPill = document.getElementById("telem-device-pill");
    const livePill = document.getElementById("telem-live-pill");
    if (devPill) devPill.textContent = `${cur.device_name || "Host CPU"} (${String(cur.vendor || "cpu").toUpperCase()})`;
    if (livePill) livePill.textContent = `Sample: ${cur.ts || "--"}`;

    const vramPct = Number(cur.vram_pct || 0);
    const vramPctEl = document.getElementById("telem-vram-pct");
    const vramBarEl = document.getElementById("telem-vram-bar");
    const vramSubEl = document.getElementById("telem-vram-sub");
    const vramStEl = document.getElementById("telem-vram-status");
    if (vramPctEl) vramPctEl.textContent = `${vramPct.toFixed(1)}%`;
    if (vramStEl) {
      const vb = vramPct >= 88 ? "RED" : (vramPct >= 70 ? "AMBER" : "GREEN");
      vramStEl.textContent = vb;
      vramStEl.style.color = vb === "RED" ? "#f87171" : (vb === "AMBER" ? "#fbbf24" : "#34d399");
    }
    if (vramBarEl) {
      vramBarEl.style.width = `${Math.max(0, Math.min(100, vramPct))}%`;
      vramBarEl.classList.toggle("warn", vramPct >= 82);
    }
    if (vramSubEl) {
      vramSubEl.textContent = `${Number(cur.used_vram_mb || 0)} / ${Number(cur.total_vram_mb || 0)} MB · Free: ${Number(cur.free_vram_mb || 0)} MB`;
    }

    const loadPct = Number(cur.utilization_pct || 0);
    const loadPctEl = document.getElementById("telem-load-pct");
    const loadBarEl = document.getElementById("telem-load-bar");
    const loadSubEl = document.getElementById("telem-load-sub");
    const loadStEl = document.getElementById("telem-load-status");
    if (loadPctEl) loadPctEl.textContent = `${loadPct.toFixed(1)}%`;
    if (loadStEl) {
      const lb = (loadPct >= 88 || (cur.temperature_c != null && Number(cur.temperature_c) >= 82)) ? "RED" : (loadPct >= 70 ? "AMBER" : "GREEN");
      loadStEl.textContent = lb;
      loadStEl.style.color = lb === "RED" ? "#f87171" : (lb === "AMBER" ? "#fbbf24" : "#34d399");
    }
    const capComp = document.getElementById("cap-compute");
    if (capComp) {
      const cb = loadPct >= 88 ? "CONSTRAINED · RED" : (loadPct >= 70 ? "BUSY · AMBER" : "READY · GREEN");
      capComp.textContent = cb;
    }
    const capMem = document.getElementById("cap-memory");
    if (capMem) {
      const freeMb = Number(cur.free_vram_mb || 0);
      const mb = vramPct >= 88 ? "TIGHT · RED" : (vramPct >= 70 ? "GUARDED · AMBER" : (freeMb > 0 ? `${freeMb} MB FREE · GREEN` : "CPU ZERO-VRAM · GREEN"));
      capMem.textContent = mb;
    }
    if (loadBarEl) {
      loadBarEl.style.width = `${Math.max(0, Math.min(100, loadPct))}%`;
      loadBarEl.classList.toggle("warn", loadPct >= 85 || (cur.temperature_c != null && Number(cur.temperature_c) >= 78));
    }
    if (loadSubEl) {
      const tempTxt = cur.temperature_c != null ? `${Number(cur.temperature_c).toFixed(0)} °C` : "-- °C";
      const pwrTxt = cur.power_watts != null ? `${Number(cur.power_watts).toFixed(1)} W` : "-- W";
      loadSubEl.textContent = `Temp: ${tempTxt} · Power: ${pwrTxt} · Host RAM: ${Number(cur.system_ram_used_pct || 0).toFixed(1)}%`;
    }

    const gpuMetaEl = document.getElementById("telem-gpu-spark-meta");
    const gpuBox = document.getElementById("telem-spark-gpu");
    if (gpuMetaEl) gpuMetaEl.textContent = `${hist.length} sample(s) · VRAM ${vramPct.toFixed(0)}% · Load ${loadPct.toFixed(0)}%`;
    if (gpuBox) {
      const sparkVals = hist.map((x) => Number(cur.total_vram_mb > 0 ? x.vram_pct : x.ram_used_pct || 0));
      const loadVals = hist.map((x) => Number(x.utilization_pct || 0));
      renderSparklineCanvas(gpuBox, sparkVals, "#818CF8", "Collecting hardware samples...", loadVals, "#38BDF8");
    }

    const tpsMetaEl = document.getElementById("telem-tps-meta");
    const tpsBox = document.getElementById("telem-spark-tps");
    if (tpsMetaEl) tpsMetaEl.textContent = `avg ${Number(tp.avg_tps || 0).toFixed(1)} · peak ${Number(tp.peak_tps || 0).toFixed(1)}`;
    if (tpsBox) {
      renderSparklineCanvas(tpsBox, tp.tps_series || [], "#34D399", "Run a chat turn to chart tok/s");
    }

    const latPctEl = document.getElementById("telem-lat-percentiles");
    const latBox = document.getElementById("telem-spark-lat");
    if (latPctEl) {
      latPctEl.textContent = `p50 ${formatLedgerLatency(lat.p50_ms || 0)} · p95 ${formatLedgerLatency(lat.p95_ms || 0)} · p99 ${formatLedgerLatency(lat.p99_ms || 0)}`;
    }
    if (latBox) {
      renderLatencyHistogramBars(latBox, lat.buckets || []);
    }
  } catch (_) {}
}

let cachedDevCloudStatus = null;

async function loadDevCloudStatus() {
  try {
    const res = await fetch("/api/devcloud/status");
    if (!res.ok) return;
    const d = await res.json();
    cachedDevCloudStatus = d;
    const tunPill = document.getElementById("dc-tunnel-pill");
    const sshPill = document.getElementById("dc-ssh-pill");
    const specEl = document.getElementById("dc-spec-line");
    const modEl = document.getElementById("dc-models-line");
    if (tunPill) {
      tunPill.textContent = d.tunnel_active ? "Tunnel :8000 CONNECTED" : "Tunnel :8000 STANDBY";
      tunPill.style.borderColor = d.tunnel_active ? "rgba(52, 211, 153, 0.55)" : "var(--border)";
    }
    if (sshPill) {
      if (!d.ssh_binary_found) sshPill.textContent = "SSH Client MISSING";
      else sshPill.textContent = d.ssh_key_ready ? "SSH Pubkey READY" : "SSH Pubkey MISSING";
    }
    if (specEl && d.droplet_spec) {
      specEl.textContent = `Spec: ${d.droplet_spec.size} (${d.droplet_spec.vram_gb} GB HBM3) · Image: ${d.droplet_spec.image} · Region: ${d.droplet_spec.region}`;
    }
    if (modEl) {
      const mods = Array.isArray(d.remote_models) ? d.remote_models : [];
      modEl.textContent = mods.length
        ? `Live MI300X Models on :8000 -> ${mods.join(", ")}`
        : `Standby — run ${d.connect_cmd || "./scripts/connect_amd_devcloud.sh <DROPLET_IP>"} to forward MI300X vLLM (:8000).`;
    }
  } catch (_) {}
}

function copyDevCloudCmd() {
  const cmd = cachedDevCloudStatus?.connect_cmd || "./scripts/connect_amd_devcloud.sh <DROPLET_IP> Qwen/Qwen2.5-72B-Instruct";
  copyToClipboard(cmd);
}

function copyDevCloudPubkey() {
  const key = cachedDevCloudStatus?.ssh_pubkey || "";
  if (!key) {
    showToast("No ~/.ssh/id_ed25519.pub found yet (run ssh-keygen -t ed25519)");
    return;
  }
  copyToClipboard(key);
}

let lastLedgerRuns = [];
let ledgerDemoMode = false;

function getLedgerActiveRuns() {
  const demoRuns = [
    {
      op_id: "op-demo-01",
      objective: "Evaluate d3 intent routing & GPU headroom",
      intent: "architecture",
      intent_confidence: 0.94,
      executed_target: "cloud:DeepSeek-V4.1-Flash",
      model_used: "DeepSeek-V4.1-Flash",
      fallback_chain: ["groq:llama-3.3-70b-versatile", "gemini:gemini-3.5-flash-lite"],
      rationale: "Frank-v1 classified architecture reasoning (94% conf); selected free AMD Token Lab tier with 0 MB local VRAM impact.",
      hardware_guard: "0 MB VRAM · Cap $0.00",
      status: "COMPLETE",
      latency_ms: 412,
      output_preview: "Architecture review complete: d3 routed 100% of heavy context off RTX 3070 (0 MB compute VRAM), preserving 6,172 MB free.",
      reasoning_trace: "1. Frank-v1 intent='architecture' (94.0% conf)\n2. Guard=0 MB VRAM · Cap $0.00\n3. Dispatched -> cloud:DeepSeek-V4.1-Flash (412 ms)",
      artifacts: [
        { type: "plan", label: "Plan op-demo-01", detail: "architecture -> cloud:DeepSeek-V4.1-Flash" },
        { type: "trace", label: "0 MB Local VRAM", detail: "Cloud offload verified" },
      ],
    },
    {
      op_id: "op-demo-02",
      objective: "Generate 768d CPU embeddings via local Ollama",
      intent: "embeddings",
      intent_confidence: 0.99,
      executed_target: "ollama:nomic-embed-text",
      model_used: "nomic-embed-text",
      fallback_chain: ["studio:hash_768d"],
      rationale: "Local vector indexing pinned to CPU (`num_gpu=0`) to preserve 100% of RX 7600 XT VRAM for inference.",
      hardware_guard: "num_gpu=0 · 0 MB VRAM",
      status: "COMPLETE",
      latency_ms: 19,
      output_preview: "Generated 768-dim L2-normalized embedding vector in 19 ms on CPU (`num_gpu=0`, 0 MB VRAM delta).",
      reasoning_trace: "1. /v1/embeddings -> nomic-embed-text\n2. Enforced num_gpu=0, num_thread=4\n3. Returned 768d vector",
      artifacts: [{ type: "embedding", label: "768d CPU Vector", detail: "ollama:nomic-embed-text" }],
    },
    {
      op_id: "op-demo-03",
      objective: "Run hardware audit & thermal ceiling check",
      intent: "vram_reclaim",
      intent_confidence: 0.96,
      executed_target: "studio:frank",
      model_used: "Frank-v1",
      fallback_chain: [],
      rationale: "Read-only system telemetry executed in-process on CPU gate without invoking external model providers.",
      hardware_guard: "Read-Only Telemetry",
      status: "COMPLETE",
      latency_ms: 0.3,
      output_preview: "Hardware audit nominal: VRAM headroom healthy, thermal ceiling < 78C, compute VRAM leak = 0.0 MB.",
      reasoning_trace: "1. Frank-v1 classified vram_reclaim (96% conf)\n2. In-process CPU audit in 0.3 ms",
      artifacts: [{ type: "telemetry", label: "GPU + RAM Snapshot", detail: "0.0 MB compute VRAM" }],
    },
    {
      op_id: "op-demo-04",
      objective: "Fence WSL2 background sidecar to 4 Ryzen threads",
      intent: "wsl_pin",
      intent_confidence: 0.91,
      executed_target: "plugin:fabric.pin_wsl",
      model_used: "fabric.pin_wsl",
      fallback_chain: ["studio:frank"],
      rationale: "Declarative plugin pack paused at zero-arbitrary-exec approval gate pending operator confirmation.",
      hardware_guard: "Approval Required",
      status: "APPROVAL_REQUIRED",
      latency_ms: 0,
      output_preview: "Awaiting operator approval to update ~/.wslconfig [wsl2] processors=4 (with .wslconfig.bak backup).",
      reasoning_trace: "1. DeclarativePluginLoader policy check\n2. require_human_approval=true -> paused safely",
      artifacts: [{ type: "policy", label: "Approval Gate", detail: "fabric.pin_wsl" }],
    },
    {
      op_id: "op-demo-05",
      objective: "Test 402 billing failover & slow-outlier guard",
      intent: "fast_code",
      intent_confidence: 0.89,
      executed_target: "groq:llama-3.3-70b-versatile",
      model_used: "llama-3.3-70b-versatile",
      fallback_chain: ["nvidia:deepseek-r1", "gemini:gemini-3.5-flash-lite"],
      rationale: "Primary endpoint returned HTTP 402 pre-paid credit exhaustion; tripped circuit breaker and flagged latency outlier.",
      hardware_guard: "Cooldown Skip · Failover OK",
      status: "FAILED",
      latency_ms: 42100,
      output_preview: "[HTTP 402] Provider credit exhaustion detected; circuit breaker opened & cooldown recorded.",
      reasoning_trace: "1. Primary call returned HTTP 402\n2. CooldownRing recorded 600s skip\n3. Latency outlier (>=10s) flagged",
      artifacts: [{ type: "breaker", label: "Breaker Tripped", detail: "HTTP 402 Cooldown" }],
    },
  ];
  return ledgerDemoMode ? demoRuns : lastLedgerRuns;
}

function getLedgerStatusClass(st) {
  const s = String(st || "").toUpperCase();
  if (s.includes("FAIL") || s.includes("ERR")) return "status-failed";
  if (s.includes("RUN")) return "status-running";
  if (s.includes("APPROV")) return "status-approval";
  return "status-complete";
}

function toggleLedgerDemoMode() {
  ledgerDemoMode = !ledgerDemoMode;
  const btn = document.getElementById("btn-ledger-demo");
  if (btn) {
    btn.textContent = ledgerDemoMode ? "Demo Safe: ON" : "Demo Safe: OFF";
    btn.classList.toggle("active", ledgerDemoMode);
  }
  renderOperationsLedger();
}

function renderLedgerArtifactPills(runObj, sessionSummary = null) {
  const artArr = Array.isArray(runObj?.artifacts) ? runObj.artifacts.slice() : [];
  if (sessionSummary && typeof sessionSummary.message_count === "number") {
    artArr.push({
      type: "thread",
      label: `${sessionSummary.message_count} msg(s) · ${(sessionSummary.sent_files || []).length} file(s)`,
      detail: sessionSummary.session?.title || runObj?.session_id || "",
    });
  }
  if (!artArr.length) {
    return `<span style="color:var(--muted); font-size:11px;">No attached file/session artifacts</span>`;
  }
  return artArr.map((a) => `<span class="branch-pill" title="${escapeHtml(String(a.detail || ""))}">${escapeHtml(String(a.type || "artifact"))}: ${escapeHtml(String(a.label || ""))}</span>`).join("");
}

async function toggleLedgerRowDetail(idx) {
  const row = document.getElementById(`ledger-detail-${idx}`);
  if (!row) return;
  const opened = row.classList.toggle("open");
  if (!opened || ledgerDemoMode) return;
  const runs = getLedgerActiveRuns();
  const r = runs[idx];
  if (!r || !r.op_id || r._hydrated) return;
  try {
    const res = await fetch(`/api/ops/run/${encodeURIComponent(r.op_id)}`);
    if (!res.ok) return;
    const d = await res.json();
    if (d.run) {
      Object.assign(r, d.run, { _hydrated: true, _session_summary: d.session_summary || null });
      const outEl = document.getElementById(`ledger-out-${idx}`);
      const trEl = document.getElementById(`ledger-trace-${idx}`);
      const artEl = document.getElementById(`ledger-artifacts-${idx}`);
      const rgEl = document.getElementById(`ledger-route-${idx}`);
      const dtEl = document.getElementById(`ledger-decision-${idx}`);
      if (outEl) outEl.textContent = r.output_preview || "(No captured output preview for this run)";
      if (trEl) trEl.textContent = r.reasoning_trace || r.rationale || "(No trace logged)";
      if (artEl) artEl.innerHTML = renderLedgerArtifactPills(r, d.session_summary || null);
      if (rgEl) rgEl.innerHTML = renderLedgerRouteGraphHtml(r);
      if (dtEl) dtEl.innerHTML = renderLedgerDecisionHtml(r);
    }
  } catch (_) {}
}

function copyLedgerOutput(idx) {
  const runs = getLedgerActiveRuns();
  const r = runs[idx];
  if (!r) return;
  copyToClipboard(r.output_preview || r.rationale || r.objective || "");
}

function openLedgerSession(idx) {
  const runs = getLedgerActiveRuns();
  const r = runs[idx];
  if (!r || !r.session_id) return;
  switchStageView("ops");
  if (typeof openSession === "function") {
    openSession(r.session_id);
  }
}

async function dispatchLiveOperation(dryRun = false, overrideIdx = null) {
  const runs = getLedgerActiveRuns();
  const inputEl = document.getElementById("ops-live-objective");
  const execModelEl = document.getElementById("ops-exec-model");
  const resEl = document.getElementById("ops-live-result");
  const objective = (overrideIdx !== null && runs[overrideIdx])
    ? String(runs[overrideIdx].objective || "").trim()
    : String(inputEl?.value || "").trim();
  const executeModel = Boolean(execModelEl?.checked) && !Boolean(dryRun);
  if (!objective) {
    showToast("Enter an operational objective to dispatch");
    return;
  }
  if (resEl) {
    resEl.style.display = "block";
    resEl.textContent = dryRun
      ? "Planning dry-run..."
      : (executeModel ? "Executing live routed model via Control Plane..." : "Executing live operation via Frank-v1 + Control Plane...");
  }
  try {
    const res = await fetch("/api/ops/dispatch", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ objective, dry_run: Boolean(dryRun), execute_model: executeModel }),
    });
    const d = await res.json();
    if (!res.ok) {
      if (resEl) resEl.textContent = d.error || "Operation dispatch failed";
      showToast(d.error || "Dispatch failed");
      return;
    }
    if (resEl) {
      const traceText = String(d.reasoning_trace || "");
      resEl.innerHTML = `
        <div style="display:flex; justify-content:space-between; gap:8px; flex-wrap:wrap; margin-bottom:6px;">
          <strong>${escapeHtml(d.op_id || d.plan?.op_id || "op")} · ${escapeHtml(d.executed_target || "studio:frank")}</strong>
          <span class="branch-pill">${escapeHtml(d.status || "COMPLETE")} · ${escapeHtml(formatLedgerLatency(d.latency_ms || 0))}</span>
        </div>
        <pre class="ledger-artifact-pre">${escapeHtml(typeof d.content === "string" ? d.content : JSON.stringify(d.content, null, 2))}</pre>
        ${traceText ? `<div style="margin-top:6px;"><span class="cc-kpi-k">Trace</span><pre class="ledger-artifact-pre" style="margin-top:4px;">${escapeHtml(traceText)}</pre></div>` : ""}
        <div class="ledger-artifact-pills" style="margin-top:6px;">${renderLedgerArtifactPills(d)}</div>
      `;
    }
    if (overrideIdx === null && inputEl) inputEl.value = "";
    showToast(`${dryRun ? "Planned" : "Executed"} ${d.op_id || "operation"}`);
    await loadControlCentre();
  } catch (_) {
    if (resEl) resEl.textContent = "Dispatch request failed";
  }
}

function formatLedgerLatency(ms) {
  const n = Number(ms || 0);
  if (!Number.isFinite(n) || n <= 0) return "0 ms";
  if (n < 1) return `${n.toFixed(2)} ms`;
  if (n < 1000) return `${Math.round(n)} ms`;
  if (n < 60000) return `${(n / 1000).toFixed(1)}s`;
  const mins = Math.floor(n / 60000);
  const secs = Math.round((n % 60000) / 1000);
  return `${mins}m ${secs}s`;
}

function getDecisionTransparency(r) {
  if (r && r.decision_transparency && Array.isArray(r.decision_transparency.route_graph)) {
    return r.decision_transparency;
  }
  const confPct = Math.max(0, Math.min(100, Math.round(Number(r?.intent_confidence || 0.91) * 100)));
  const intent = String(r?.intent || "general");
  const target = String(r?.executed_target || "auto");
  const guard = String(r?.hardware_guard || "nominal");
  const latMs = Number(r?.latency_ms || 0);
  const humanDur = formatLedgerLatency(latMs);
  const rawSt = String(r?.status || "COMPLETE").toUpperCase();
  const primary = (rawSt === "COMPLETE" || rawSt === "COMPLETED" || rawSt === "SUCCESS") ? "COMPLETED" : rawSt;
  const subBadge = latMs >= 10000 ? "Latency Warning" : (guard !== "nominal" ? "VRAM Guarded" : (latMs > 0 && latMs < 500 ? "Fast Path" : ""));
  const alts = (Array.isArray(r?.fallback_chain) ? r.fallback_chain : [])
    .filter((c) => c && String(c).toLowerCase() !== target.toLowerCase())
    .map((c) => ({ candidate: String(c), reason_rejected: String(c).toLowerCase().includes("local") ? "VRAM Ceiling / Standby" : "Lower Intent Fit" }));
  return {
    confidence_pct: confPct,
    why_selected: String(r?.rationale || `Frank-v1 routed '${intent}' to ${target} under guard ${guard}.`),
    alternatives_evaluated: alts,
    human_duration: humanDur,
    status_hierarchy: { primary, sub_badge: subBadge, duration: humanDur },
    route_graph: [
      { stage: "Objective", detail: String(r?.objective || "Task").slice(0, 40), status: "ok" },
      { stage: "Frank-v1 Router", detail: `${intent} (${confPct}%)`, status: "ok" },
      { stage: "Prompt Guard", detail: guard, status: guard === "nominal" ? "ok" : "warn" },
      { stage: "Gateway Cache", detail: "Cache Miss", status: "ok" },
      { stage: "Provider / Model", detail: String(r?.model_used || target), status: primary === "FAILED" ? "fail" : "ok" },
      { stage: "Response", detail: `${primary} · ${humanDur}`, status: primary === "FAILED" ? "fail" : (subBadge === "Latency Warning" ? "warn" : "ok") },
      { stage: "Flight Recorder", detail: String(r?.op_id || "logged"), status: "ok" },
    ],
  };
}

function renderLedgerRouteGraphHtml(r) {
  const dt = getDecisionTransparency(r);
  return (dt.route_graph || []).map((n, i) => {
    const cls = n.status === "fail" ? "route-node warn" : (n.status === "warn" ? "route-node warn" : (i === 4 ? "route-node active" : "route-node"));
    const sep = i < dt.route_graph.length - 1 ? `<span class="route-arrow">-&gt;</span>` : "";
    return `<span class="${cls}" title="${escapeHtml(n.detail || "")}"><strong>${escapeHtml(n.stage)}</strong><span style="opacity:0.75; margin-left:4px;">${escapeHtml(n.detail || "")}</span></span>${sep}`;
  }).join("");
}

function renderLedgerDecisionHtml(r) {
  const dt = getDecisionTransparency(r);
  const alts = Array.isArray(dt.alternatives_evaluated) ? dt.alternatives_evaluated : [];
  const altChips = alts.length
    ? alts.map((a) => `<span class="branch-pill" title="Rejected: ${escapeHtml(a.reason_rejected)}">${escapeHtml(a.candidate)} · <span style="color:var(--muted);">${escapeHtml(a.reason_rejected)}</span></span>`).join(" ")
    : `<span style="color:var(--muted); font-size:11px;">No fallback candidates evaluated</span>`;
  return `
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:8px; margin-top:6px;">
      <div><span class="cc-kpi-k">Why Selected</span><div style="color:var(--text-soft); margin-top:2px;">${escapeHtml(dt.why_selected || "")}</div></div>
      <div><span class="cc-kpi-k">Confidence</span><div style="color:var(--text); font-weight:700; margin-top:2px;">${escapeHtml(String(dt.confidence_pct || 0))}%</div></div>
      <div><span class="cc-kpi-k">Alternatives Considered &amp; Rejected</span><div style="margin-top:4px; display:flex; gap:6px; flex-wrap:wrap;">${altChips}</div></div>
    </div>
  `;
}

function renderOperationsLedger() {
  const lBody = document.getElementById("cc-ledger-body");
  if (!lBody) return;
  const runs = getLedgerActiveRuns();
  if (!runs.length) {
    lBody.innerHTML = `<tr><td colspan="7" style="color:var(--muted);">No dispatched operations logged yet.</td></tr>`;
    return;
  }
  lBody.innerHTML = runs.map((r, idx) => {
    const dt = getDecisionTransparency(r);
    const sh = dt.status_hierarchy || {};
    const st = String(sh.primary || r.status || "COMPLETED");
    const stCls = getLedgerStatusClass(r.status || st);
    const latMs = Number(r.latency_ms || 0);
    const latTxt = dt.human_duration || formatLedgerLatency(latMs);
    const subBadgeHtml = sh.sub_badge
      ? `<span style="display:block; font-size:10px; color:${sh.sub_badge === "Latency Warning" ? "#fbbf24" : "var(--muted)"}; margin-top:2px;">${escapeHtml(sh.sub_badge)}</span>`
      : "";
    const isSlow = latMs >= 10000;
    const latHtml = isSlow
      ? `<span class="latency-outlier" title="Slow execution outlier (>=10s)">${escapeHtml(latTxt)}</span>`
      : escapeHtml(latTxt);
    const targetLabel = String(r.executed_target || "auto");
    const intentLabel = String(r.intent || "n/a");
    const guardLabel = String(r.hardware_guard || "nominal");
    const whyTxt = String(dt.why_selected || r.rationale || `Frank-v1 routed '${intentLabel}' to ${targetLabel} under guard ${guardLabel}.`);
    const outPreview = String(r.output_preview || "(Click row or run live to inspect output preview)");
    const traceTxt = String(r.reasoning_trace || whyTxt);
    const artHtml = renderLedgerArtifactPills(r, r._session_summary || null);
    const sessionBtn = r.session_id
      ? `<button class="btn-mini" onclick="event.stopPropagation(); openLedgerSession(${idx})">Open Thread</button>`
      : "";
    return `
      <tr class="ledger-row" onclick="toggleLedgerRowDetail(${idx})" title="Click to inspect full Glass Box decision record & artifacts">
        <td>${escapeHtml(r.op_id)}</td>
        <td>${escapeHtml(String(r.objective || "").slice(0, 48))}</td>
        <td>${escapeHtml(intentLabel)}</td>
        <td>${escapeHtml(targetLabel)}</td>
        <td>${escapeHtml(guardLabel)}</td>
        <td><span class="status-pill ${stCls}">${escapeHtml(st)}</span>${subBadgeHtml}</td>
        <td>${latHtml}</td>
      </tr>
      <tr class="ledger-detail-row" id="ledger-detail-${idx}">
        <td colspan="7" style="padding:6px 8px 10px;">
          <div class="ledger-detail-box">
            <div class="route-graph" id="ledger-route-${idx}" aria-label="Execution Route Graph">
              ${renderLedgerRouteGraphHtml(r)}
            </div>
            <div id="ledger-decision-${idx}" style="grid-column: 1 / -1;">
              ${renderLedgerDecisionHtml(r)}
            </div>
            <div style="grid-column: 1 / -1; display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:8px; margin-top:8px; padding-top:8px; border-top:1px solid var(--border-soft);">
              <div><span class="cc-kpi-k">What Happened</span><div style="color:var(--text); margin-top:2px;">${escapeHtml(st)} via ${escapeHtml(targetLabel)}</div></div>
              <div><span class="cc-kpi-k">Why It Happened</span><div style="color:var(--text-soft); margin-top:2px;">${escapeHtml(intentLabel)} (${escapeHtml(String(dt.confidence_pct || 0))}% conf)</div></div>
              <div><span class="cc-kpi-k">Resources Used</span><div style="color:var(--text-soft); margin-top:2px;">Guard: ${escapeHtml(guardLabel)} · ${escapeHtml(latTxt)} · $0.00</div></div>
              <div><span class="cc-kpi-k">Override</span><div style="margin-top:2px; display:flex; gap:4px; flex-wrap:wrap;"><button class="btn-mini" onclick="event.stopPropagation(); dispatchLiveOperation(false, ${idx})">Re-run Live</button><button class="btn-mini" onclick="event.stopPropagation(); dispatchLiveOperation(true, ${idx})">Dry-Run</button></div></div>
            </div>
            <div class="ledger-artifact-block">
              <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
                <span class="cc-kpi-k">Output Preview</span>
                <div style="display:flex; gap:6px; flex-wrap:wrap;">
                  ${sessionBtn}
                  ${(!ledgerDemoMode && r.op_id) ? `<button class="btn-mini" onclick="event.stopPropagation(); inspectCapsuleInVault('${escapeHtml(r.op_id)}')">Verify Proof</button><button class="btn-mini" onclick="event.stopPropagation(); downloadCapsuleFile('${escapeHtml(r.op_id)}')">.jproof</button>` : ""}
                  <button class="btn-mini" onclick="event.stopPropagation(); copyLedgerOutput(${idx})">Copy Output</button>
                </div>
              </div>
              <pre class="ledger-artifact-pre" id="ledger-out-${idx}">${escapeHtml(outPreview)}</pre>
            </div>
            <div class="ledger-artifact-block">
              <span class="cc-kpi-k">Execution Trace</span>
              <pre class="ledger-artifact-pre" id="ledger-trace-${idx}">${escapeHtml(traceTxt)}</pre>
            </div>
            <div class="ledger-artifact-block">
              <span class="cc-kpi-k">Artifacts &amp; Attached Context</span>
              <div class="ledger-artifact-pills" id="ledger-artifacts-${idx}">${artHtml}</div>
            </div>
          </div>
        </td>
      </tr>
    `;
  }).join("");
}

let activeConnectorTab = "cursor";
let cachedAcpManifest = null;

async function loadAcpConnectorManifest() {
  try {
    const res = await fetch("/api/acp/manifest");
    if (!res.ok) return;
    cachedAcpManifest = await res.json();
    if (activeConnectorTab === "zed_acp" || activeConnectorTab === "jetbrains_acp") {
      renderConnectorSnippet(activeConnectorTab);
    }
  } catch (_) {}
}

function getConnectorSnippetText(kind) {
  const base = window.location.origin || "http://127.0.0.1:7860";
  if (kind === "zed_acp") {
    const zedObj = cachedAcpManifest?.connectors?.zed_settings_json || {
      agent_servers: {
        "Jupiter Studio (Frank)": {
          type: "custom",
          command: "python",
          args: ["-B", "src/memoryos/acp_stdio.py"],
          env: { JUPITER_STUDIO_URL: base },
        },
      },
    };
    return (
      "# 1. Zed Editor -> Command Palette -> 'zed: open settings file' (settings.json)\n" +
      "# Native Agent Client Protocol (JSON-RPC 2.0 over stdio · $0.00 Glass Box)\n" +
      JSON.stringify(zedObj, null, 2) + "\n\n" +
      "# 2. Or launch via ACP Registry / uvx (registry/jupiter-frank/agent.json)\n" +
      "uvx --from memoryos memoryos acp"
    );
  }
  if (kind === "jetbrains_acp") {
    const jbObj = cachedAcpManifest?.connectors?.jetbrains_acp_json || {
      agent_servers: {
        "Jupiter Studio (Frank)": {
          command: "/absolute/path/to/python",
          args: ["-B", "/absolute/path/to/memoryos/src/memoryos/acp_stdio.py"],
          env: { JUPITER_STUDIO_URL: base },
        },
      },
    };
    return (
      "# JetBrains IDEs -> AI Chat -> Add Custom Agent (~/.jetbrains/acp.json or %USERPROFILE%\\.jetbrains\\acp.json)\n" +
      "# Tip: JetBrains GUI requires absolute executable paths (pre-filled automatically below when Studio is live)\n" +
      JSON.stringify(jbObj, null, 2)
    );
  }
  if (kind === "claude") {
    return (
      "# 1. Claude Code CLI (Anthropic /v1/messages Gateway)\n" +
      "export ANTHROPIC_BASE_URL=\"" + base + "\"\n" +
      "export ANTHROPIC_API_KEY=\"jupiter-local\"\n" +
      "claude --model auto:d3\n\n" +
      "# 2. Claude Desktop MCP (claude_desktop_config.json)\n" +
      "{\n" +
      "  \"mcpServers\": {\n" +
      "    \"memoryos-jupiter\": {\n" +
      "      \"command\": \"python\",\n" +
      "      \"args\": [\"-B\", \"src/memoryos/mcp_stdio.py\"],\n" +
      "      \"env\": { \"JUPITER_STUDIO_URL\": \"" + base + "\" }\n" +
      "    }\n" +
      "  }\n" +
      "}"
    );
  }
  if (kind === "openwebui") {
    return (
      "# Open WebUI -> Admin Panel -> Settings -> Connections\n" +
      "OpenAI API URL:       " + base + "/v1\n" +
      "OpenAI API Key:       jupiter-local\n" +
      "Default Model ID:     auto:d3\n\n" +
      "# Open WebUI -> Admin Panel -> Settings -> Documents (0 MB VRAM RAG)\n" +
      "Embedding Engine:     OpenAI\n" +
      "Embedding Base URL:   " + base + "/v1\n" +
      "Embedding Model:      nomic-embed-text"
    );
  }
  if (kind === "continue") {
    return (
      "# ~/.continue/config.yaml (VS Code / JetBrains)\n" +
      "name: MemoryOS Jupiter Connector\n" +
      "version: 1.0.0\n" +
      "schema: v1\n" +
      "models:\n" +
      "  - name: Jupiter Auto (Frank-v1 + AMD/Groq)\n" +
      "    provider: openai\n" +
      "    model: auto:d3\n" +
      "    apiBase: " + base + "/v1\n" +
      "    apiKey: jupiter-local\n" +
      "  - name: Jupiter Embeddings (0 MB VRAM CPU)\n" +
      "    provider: openai\n" +
      "    model: nomic-embed-text\n" +
      "    apiBase: " + base + "/v1\n" +
      "    apiKey: jupiter-local\n" +
      "    roles: [embed]"
    );
  }
  if (kind === "python") {
    return (
      "from openai import OpenAI\n\n" +
      "client = OpenAI(base_url=\"" + base + "/v1\", api_key=\"jupiter-local\")\n\n" +
      "# 1. Cost-aware chat (Frank-v1 -> AMD Token Lab / Groq / Ollama)\n" +
      "chat = client.chat.completions.create(\n" +
      "    model=\"auto:d3\",\n" +
      "    messages=[{\"role\": \"user\", \"content\": \"Audit this function\"}]\n" +
      ")\n" +
      "print(chat.choices[0].message.content)\n\n" +
      "# 2. Zero-VRAM CPU embeddings (/v1/embeddings)\n" +
      "emb = client.embeddings.create(model=\"nomic-embed-text\", input=\"MemoryOS Sovereign Fabric\")\n" +
      "print(len(emb.data[0].embedding))"
    );
  }
  return (
    "# 1. Cursor Settings -> Models -> OpenAI API Key & Base URL\n" +
    "Override OpenAI Base URL:  " + base + "/v1\n" +
    "OpenAI API Key:            jupiter-local\n" +
    "Custom Model Name:         auto:d3\n\n" +
    "# 2. Cursor MCP (.cursor/mcp.json)\n" +
    "{\n" +
    "  \"mcpServers\": {\n" +
    "    \"memoryos-jupiter\": {\n" +
    "      \"command\": \"python\",\n" +
    "      \"args\": [\"-B\", \"src/memoryos/mcp_stdio.py\"],\n" +
    "      \"env\": { \"JUPITER_STUDIO_URL\": \"" + base + "\" }\n" +
    "    }\n" +
    "  }\n" +
    "}"
  );
}

function renderConnectorSnippet(kind) {
  activeConnectorTab = kind || "cursor";
  const pre = document.getElementById("cc-connector-snippet");
  if (pre) pre.textContent = getConnectorSnippetText(activeConnectorTab);
}

function selectConnectorTab(kind, btnEl) {
  const wrap = document.getElementById("cc-connector-tabs");
  if (wrap) {
    Array.from(wrap.querySelectorAll("button")).forEach((b) => b.classList.remove("active"));
  }
  if (btnEl) btnEl.classList.add("active");
  if ((kind === "zed_acp" || kind === "jetbrains_acp") && !cachedAcpManifest) {
    loadAcpConnectorManifest();
  }
  renderConnectorSnippet(kind);
}

function copyConnectorSnippet() {
  copyToClipboard(getConnectorSnippetText(activeConnectorTab));
}

async function loadFabricTelemetry(probeWsl = false) {
  try {
    const res = await fetch(`/api/fabric/status?probe_wsl=${probeWsl ? "1" : "0"}`);
    if (!res.ok) return;
    const d = await res.json();
    const fp = d.footprint || {};
    const side = d.sidecar || {};
    const acc = d.accelerators || {};
    const stor = d.storage || {};

    const rssEl = document.getElementById("fab-rss-pill");
    const vramEl = document.getElementById("fab-vram-pill");
    const ramEl = document.getElementById("fab-sysram-pill");
    const wslEl = document.getElementById("fab-wsl-pill");
    const muxEl = document.getElementById("fab-mux-note");
    const storBody = document.getElementById("fab-storage-body");
    const recsEl = document.getElementById("fab-storage-recs");
    const pinBtn = document.getElementById("btn-wsl-pin4");

    if (rssEl) rssEl.textContent = `Studio RAM: ${Number(fp.process_rss_mb || 0).toFixed(1)} MB`;
    if (vramEl) vramEl.textContent = `Compute VRAM: ${Number(fp.pid_compute_vram_mb || 0).toFixed(1)} MB`;
    if (ramEl) ramEl.textContent = `Host Free: ${Math.round(Number(fp.system_ram_available_mb || 0))} / ${Math.round(Number(fp.system_ram_total_mb || 0))} MB`;
    if (wslEl) {
      const pinned = side.processors_pinned;
      wslEl.textContent = pinned ? `WSL2: ${pinned}/${side.host_logical_threads || "?"} cores (${side.memory || "default"})` : `WSL2: unfenced/${side.host_logical_threads || "?"} cores`;
    }
    if (pinBtn) {
      pinBtn.textContent = side.sidecar_fenced ? "WSL2 Fenced (4 Cores)" : "Fence WSL2 (4 Cores)";
    }
    if (muxEl) {
      muxEl.textContent = acc.mux_hint || "Accelerator telemetry active.";
    }
    if (storBody) {
      const vols = Array.isArray(stor.volumes) ? stor.volumes : [];
      if (!vols.length) {
        storBody.innerHTML = `<tr><td colspan="5" style="color:var(--muted);">No volumes reported.</td></tr>`;
      } else {
        storBody.innerHTML = vols.map((v) => `
          <tr>
            <td>${escapeHtml(v.mount)}</td>
            <td>${escapeHtml(v.label)} (${escapeHtml(v.filesystem)})</td>
            <td>${escapeHtml(v.tier_label)}</td>
            <td>${Number(v.free_gb || 0).toFixed(1)} / ${Number(v.total_gb || 0).toFixed(1)} GB</td>
            <td>${escapeHtml(v.recommended_role)}</td>
          </tr>
        `).join("");
      }
    }
    if (recsEl) {
      const recs = Array.isArray(stor.recommendations) ? stor.recommendations : [];
      recsEl.textContent = recs.length ? `Placement Tips: ${recs.join(" | ")}` : `Active Caches -> OLLAMA_MODELS: ${stor.env_paths?.OLLAMA_MODELS || "default"} · HF_HOME: ${stor.env_paths?.HF_HOME || "default"}`;
    }
  } catch (_) {}
}

async function pinWslSidecar(procs = 4) {
  try {
    const res = await fetch("/api/fabric/wsl-pin", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ processors: procs }),
    });
    const d = await res.json();
    if (res.ok && d.ok) {
      showToast(d.note || `Pinned .wslconfig processors=${procs}`);
      loadFabricTelemetry(true);
    } else {
      showToast(d.error || "Could not update .wslconfig");
    }
  } catch (_) {
    showToast("WSL2 pin request failed");
  }
}

async function loadGatewayTelemetry() {
  try {
    const res = await fetch("/api/gateway/status");
    if (!res.ok) return;
    const d = await res.json();
    const c = d.cache || {};
    const cPill = document.getElementById("gw-cache-pill");
    const tPill = document.getElementById("gw-tokens-pill");
    const cdEl = document.getElementById("gw-cooldown-text");
    const evBody = document.getElementById("gw-events-body");
    if (cPill) cPill.textContent = `Cache: ${Number(c.hits || 0)} hits (${Number(c.entries || 0)} stored)`;
    if (tPill) tPill.textContent = `${Number(c.tokens_saved || 0)} tok saved`;
    if (cdEl) {
      const cds = Array.isArray(d.cooldowns) ? d.cooldowns : [];
      cdEl.textContent = cds.length ? cds.map((x) => `${x.provider} (${Math.round(Number(x.remaining_s || 0))}s)`).join(", ") : "None active";
    }
    if (evBody) {
      const evs = Array.isArray(d.recent_events) ? d.recent_events : [];
      if (!evs.length) {
        evBody.innerHTML = `<tr><td colspan="5" style="color:var(--muted);">No /v1 gateway calls logged yet.</td></tr>`;
      } else {
        evBody.innerHTML = evs.map((ev) => {
          const flags = [ev.cache_hit ? "CACHE $0" : "", ev.degraded ? "DEGRADED FAILOVER" : "NOMINAL"].filter(Boolean).join(" · ");
          return `
            <tr>
              <td>${escapeHtml(ev.ts)}</td>
              <td>${escapeHtml(ev.requested_model)}</td>
              <td>${escapeHtml(ev.resolved_provider)}: ${escapeHtml(ev.resolved_model)}</td>
              <td>${escapeHtml(flags)}</td>
              <td>${Number(ev.latency_ms || 0).toFixed(1)} ms</td>
            </tr>
          `;
        }).join("");
      }
    }
  } catch (_) {}
}

async function clearGatewayCache() {
  try {
    const res = await fetch("/api/gateway/cache/clear", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({}),
    });
    const d = await res.json();
    showToast(`Cleared ${Number(d.cleared || 0)} cached gateway responses`);
    loadGatewayTelemetry();
  } catch (_) {}
}

async function loadOsResources() {
  try {
    const res = await fetch("/api/fabric/resources");
    if (!res.ok) return;
    const d = await res.json();
    const pill = document.getElementById("win-res-reclaim-pill");
    const tbody = document.getElementById("cc-win-resources-body");
    if (pill) pill.textContent = `Reclaimable: ${Number(d.reclaimable_ram_mb || 0).toFixed(1)} MB`;
    if (tbody) {
      const targets = Array.isArray(d.targets) ? d.targets : [];
      tbody.innerHTML = "";
      targets.forEach((t) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `<td>${escapeHtml(t.label)}</td><td>${escapeHtml(t.detail)}</td><td></td>`;
        const btn = document.createElement("button");
        btn.className = "btn-mini";
        btn.style.padding = "2px 8px";
        btn.textContent = t.running ? "Suspend" : "Quiet";
        btn.disabled = !t.running;
        btn.onclick = () => shedOsResource(t.id);
        tr.lastElementChild.appendChild(btn);
        tbody.appendChild(tr);
      });
    }
  } catch (_) {}
}

async function shedOsResource(targetId) {
  try {
    const res = await fetch("/api/fabric/resources/shed", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ targets: [targetId] }),
    });
    const d = await res.json();
    if (res.ok && d.ok) {
      showToast(`Shed ${targetId}: reclaimed ${Number(d.ram_freed_mb || 0)} MB RAM · ${Number(d.vram_freed_mb || 0)} MB VRAM`);
      loadOsResources();
      loadFabricTelemetry(false);
    } else {
      showToast(d.error || "Resource shed failed");
    }
  } catch (_) {
    showToast("Resource shed request failed");
  }
}

async function verifyControlLedger() {
  try {
    const res = await fetch("/api/ledger/verify");
    const d = await res.json();
    const lb = document.getElementById("cc-ledger-badge");
    if (lb) lb.textContent = `${d.valid ? "LEDGER VALID" : "LEDGER ALERT"} · ${Number(d.event_count || 0)} events`;
    showToast(d.valid ? `Immutable ledger verified (${d.event_count || 0} events)` : `Ledger verification failed: ${d.reason || "tampered"}`);
  } catch (_) {}
}

async function resetCircuitBreakers(provider = "") {
  try {
    await fetch("/api/breakers/reset", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(provider ? { provider } : {}),
    });
    showToast(provider ? `Reset breaker: ${provider}` : "All circuit breakers reset");
    loadControlCentre();
  } catch (_) {}
}

async function runPluginOperation(opName, approved = false) {
  const outEl = document.getElementById("cc-plugin-output");
  const appEl = document.getElementById("cc-plugin-approval");
  const appTxt = document.getElementById("cc-plugin-approval-text");
  try {
    const res = await fetch("/api/plugins/execute", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ operation: opName, approved }),
    });
    const d = await res.json();
    if (res.status === 409 && d.approval_required) {
      pendingPluginOp = opName;
      if (appTxt) appTxt.textContent = `Policy check: '${opName}' requires operator approval before execution.`;
      if (appEl) appEl.style.display = "flex";
      return;
    }
    if (appEl) appEl.style.display = "none";
    pendingPluginOp = null;
    if (outEl) {
      outEl.style.display = "block";
      outEl.textContent = JSON.stringify(d, null, 2);
    }
    showToast(res.ok ? `Executed ${opName}` : (d.error || "Plugin execution failed"));
    loadControlCentre();
  } catch (_) {
    showToast("Plugin execution request failed");
  }
}

function confirmPendingPluginOp() {
  if (!pendingPluginOp) return;
  const op = pendingPluginOp;
  pendingPluginOp = null;
  runPluginOperation(op, true);
}

function cancelPendingPluginOp() {
  pendingPluginOp = null;
  const appEl = document.getElementById("cc-plugin-approval");
  if (appEl) appEl.style.display = "none";
}

/* ── SIDEBAR & TABS ─────────────────────────────────────── */
function setSidebarCollapsed(collapsed, persist = true) {
  const sb = document.getElementById("sidebar");
  const isCollapsed = Boolean(collapsed);
  document.body.classList.toggle("sidebar-collapsed", isCollapsed);
  if (sb) sb.classList.toggle("collapsed", isCollapsed);
  const topBtn = document.getElementById("btn-toggle-sidebar");
  if (topBtn) {
    topBtn.classList.toggle("active", !isCollapsed);
    topBtn.setAttribute("aria-expanded", String(!isCollapsed));
  }
  if (persist) {
    try {
      localStorage.setItem("jupiter_studio_sidebar_collapsed", isCollapsed ? "1" : "0");
    } catch (_) {}
  }
}

function toggleSidebar() {
  const isCollapsed = document.body.classList.contains("sidebar-collapsed") || Boolean(document.getElementById("sidebar")?.classList.contains("collapsed"));
  setSidebarCollapsed(!isCollapsed, true);
}

let lastLockedFrankDecision = null;
let lastSpeculationSnapshot = null;
let frankPulseTimer = null;

const FRANK_INTENT_LABELS = {
  fast_code: "Code & Diffs",
  architecture: "Architecture & Audit",
  large_design: "Large Design & Specs",
  cheap_bg: "Quick Background",
  vram_reclaim: "VRAM & Memory Cleanup",
  memory_pin: "Memory Vault",
  idle: "Ready",
};

function toggleSettingsMenu(forceOpen) {
  const pop = document.getElementById("settings-popover");
  const btn = document.getElementById("btn-settings-menu");
  if (!pop) return;
  const next = typeof forceOpen === "boolean" ? forceOpen : !pop.classList.contains("open");
  pop.classList.toggle("open", next);
  if (btn) btn.setAttribute("aria-expanded", String(next));
}

function toggleMathDrawer() {
  const drawer = document.getElementById("radar-math-drawer");
  const btn = document.getElementById("btn-toggle-math");
  if (!drawer) return;
  const open = drawer.classList.toggle("open");
  if (btn) {
    btn.classList.toggle("active", open);
    btn.setAttribute("aria-expanded", String(open));
    btn.textContent = open ? "Hide Math" : "Math";
  }
}

document.addEventListener("click", (e) => {
  const wrap = document.querySelector(".settings-wrap");
  const pop = document.getElementById("settings-popover");
  if (pop && pop.classList.contains("open") && wrap && !wrap.contains(e.target)) {
    toggleSettingsMenu(false);
  }
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") toggleSettingsMenu(false);
});

function formatDecisionLatency(pred, spec) {
  const us = Number(pred?.latency_us || spec?.mlp_latency_us || 0);
  if (!us || !Number.isFinite(us)) return "< 1 ms";
  return us >= 1000 ? `${(us / 1000).toFixed(2)} ms` : `${us.toFixed(0)} us`;
}

function updateFrankPresentation(pred, spec, pulse = false) {
  const summaryEl = document.getElementById("frank-summary-text");
  const stripEl = document.getElementById("frank-radar-strip");
  const fhModel = document.getElementById("fh-model");
  const fhIntent = document.getElementById("fh-intent");
  const fhVram = document.getElementById("fh-vram");
  const fhLat = document.getElementById("fh-lat");
  const fhReason = document.getElementById("fh-reason");

  const activeSpec = spec || lastSpeculationSnapshot;
  const target = document.getElementById("target-selector")?.value || "auto:d3";
  const modelName = activeSpec?.predicted_model || (target === "auto:d3" ? "Frank: Auto" : target.split(":").slice(1).join(":") || target);
  const isLocal = Boolean(activeSpec?.is_local);
  const vramSaved = Number(activeSpec?.vram_saved_gb ?? 0);
  const vramText = isLocal ? "0 MB VRAM (Local)" : (vramSaved > 0 ? `${vramSaved} GB VRAM saved` : "Local GPU Free");

  const intentKey = pred && pred.intent ? String(pred.intent) : "idle";
  const intentLabel = FRANK_INTENT_LABELS[intentKey] || intentKey;
  const rawPct = pred ? Number(pred.confidence_pct ?? (Number(pred.confidence || 0) * 100)) : 0;
  const pct = Number.isFinite(rawPct) ? Math.round(rawPct) : 0;
  const hasIntent = Boolean(pred && intentKey !== "idle" && pct > 0);
  const latText = formatDecisionLatency(pred, activeSpec);

  if (summaryEl) {
    if (hasIntent) {
      summaryEl.textContent = `${modelName} · ${intentLabel} (${pct}%) · ${vramText}`;
    } else if (activeSpec?.predicted_model) {
      summaryEl.textContent = `${modelName} ready · ${vramText}`;
    } else {
      summaryEl.textContent = "Ready — routes by intent & keeps local VRAM free";
    }
  }

  if (fhModel) fhModel.textContent = modelName;
  if (fhIntent) fhIntent.textContent = hasIntent ? `${intentLabel} (${pct}%)` : "Ready";
  if (fhVram) fhVram.textContent = isLocal ? "0 MB (Local)" : (vramSaved > 0 ? `${vramSaved} GB saved` : "Local GPU Free");
  if (fhLat) fhLat.textContent = latText;
  if (fhReason) {
    if (hasIntent) {
      fhReason.textContent = isLocal
        ? `Frank detected ${intentLabel} (${pct}%) and kept execution local (${modelName}) in ${latText}.`
        : `Frank detected ${intentLabel} (${pct}%) and routed to ${modelName}, saving ~${vramSaved} GB local VRAM.`;
    } else {
      fhReason.textContent = "Type an objective below — Frank classifies intent on CPU in under a millisecond and routes automatically.";
    }
  }

  if (pulse && stripEl) {
    stripEl.classList.remove("frank-pulse");
    void stripEl.offsetWidth;
    stripEl.classList.add("frank-pulse");
    clearTimeout(frankPulseTimer);
    frankPulseTimer = setTimeout(() => stripEl.classList.remove("frank-pulse"), 650);
  }
}

function renderFrankChip(pred, pulse = false) {
  const valEl = document.getElementById("rad-frank");
  const chipEl = document.getElementById("frank-telemetry-chip");
  const intent = pred && pred.intent ? String(pred.intent) : "idle";
  const rawPct = pred ? Number(pred.confidence_pct ?? (Number(pred.confidence || 0) * 100)) : 0;
  const pct = Number.isFinite(rawPct) ? Math.round(rawPct) : 0;
  if (valEl) {
    if (!pred || intent === "idle" || pct <= 0) {
      valEl.textContent = "-- (--%)";
      if (chipEl) chipEl.title = "Frank-v1 onboard neural intent classifier (0 MB VRAM)";
    } else {
      valEl.textContent = `${intent} (${pct}%)`;
      if (chipEl) {
        const probs = pred.probs && typeof pred.probs === "object"
          ? Object.entries(pred.probs)
              .sort((a, b) => Number(b[1]) - Number(a[1]))
              .slice(0, 3)
              .map(([k, v]) => `${k}: ${Math.round(Number(v) * 100)}%`)
              .join(" | ")
          : "";
        const lat = pred.latency_us != null ? ` · ${pred.latency_us} us` : "";
        chipEl.title = `${pred.model || "Frank-v1"}${lat}${probs ? " · " + probs : ""}`;
      }
    }
  }
  updateFrankPresentation(pred, lastSpeculationSnapshot, pulse);
}

async function updateFrankTelemetry(promptText) {
  const clean = String(promptText || "").trim();
  if (!clean) return;
  try {
    const res = await fetch(`/api/frank/predict?q=${encodeURIComponent(clean)}`);
    if (!res.ok) return;
    const d = await res.json();
    lastLockedFrankDecision = d;
    renderFrankChip(d, true);
  } catch (e) {
    console.error("Frank telemetry failed", e);
  }
}

function switchRailTab(tab) {
  const normalized = (tab === "frankhub") ? "memory" : tab;
  const mode = normalized === "workspace" ? "workspace" : (normalized === "memory" ? "memory" : "sessions");
  document.getElementById("tab-sessions")?.classList.toggle("active", mode === "sessions");
  document.getElementById("tab-workspace")?.classList.toggle("active", mode === "workspace");
  document.getElementById("tab-memory")?.classList.toggle("active", mode === "memory");
  document.getElementById("pane-sessions")?.classList.toggle("active", mode === "sessions");
  document.getElementById("pane-workspace")?.classList.toggle("active", mode === "workspace");
  document.getElementById("pane-memory")?.classList.toggle("active", mode === "memory");
  if (mode === "memory") {
    loadMemoryVault();
    loadFrankStatus();
  }
}

function openFrankHub() {
  setSidebarCollapsed(false, false);
  switchRailTab("frankhub");
}

async function loadFrankStatus() {
  const badgeEl = document.getElementById("frank-hub-badge");
  try {
    const res = await fetch("/api/frank/status");
    if (!res.ok) return;
    const d = await res.json();
    const intentsCount = Array.isArray(d.intents) ? d.intents.length : 6;
    const ewcText = d.ewc_protected ? "EWC" : "raw";
    if (badgeEl) badgeEl.textContent = `${d.model || "Frank-v1"} · ${intentsCount} intents · ${ewcText}`;
    if (d.last_prediction && !lastLockedFrankDecision) {
      lastLockedFrankDecision = d.last_prediction;
      renderFrankChip(d.last_prediction, false);
    }
  } catch (_) {}
}

async function loadMemoryVault() {
  const listEl = document.getElementById("memory-fact-list");
  if (!listEl) return;
  try {
    const res = await fetch("/api/memory/vault");
    if (!res.ok) return;
    const data = await res.json();
    const s = data.summary || {};
    const whEl = document.getElementById("mem-wh-saved");
    const ewcEl = document.getElementById("mem-ewc-status");
    if (whEl) whEl.textContent = `${Number(s.estimated_wh_saved || 0).toFixed(2)} Wh`;
    if (ewcEl) ewcEl.textContent = `${Number(s.episodes_count || 0)} ep`;
    const facts = Array.isArray(data.facts) ? data.facts : [];
    if (!facts.length) {
      listEl.innerHTML = `<div style="padding:14px 8px; color:var(--muted); font-size:12px;">No persistent memories pinned yet. Pin rules or hardware preferences so models never forget them across threads.</div>`;
      return;
    }
    listEl.innerHTML = facts.map((f) => `
      <div class="mem-fact-card">
        <div style="min-width:0; flex:1;">
          <span class="mem-topic-pill">${escapeHtml(f.topic || "general")}</span>
          <div style="color:var(--text-soft); word-break:break-word;">${escapeHtml(f.content || "")}</div>
          <div style="font-family:var(--font-mono); font-size:10px; color:var(--muted); margin-top:4px;">Recalled ${Number(f.recall_count || 0)}x</div>
        </div>
        <button class="session-del" style="opacity:0.75;" title="Remove memory" onclick="forgetMemoryFact(${Number(f.id)})">&times;</button>
      </div>
    `).join("");
  } catch (_) {}
}

async function reclaimVramNow() {
  try {
    const res = await fetch("/api/memory/reclaim", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({}),
    });
    const d = await res.json();
    const unloaded = Array.isArray(d.unloaded_models) && d.unloaded_models.length ? ` (Unloaded ${d.unloaded_models.join(", ")})` : "";
    showToast(`Reclaimed ${d.vram_freed_mb || 0} MB VRAM · ${d.ram_freed_mb || 0} MB RAM${unloaded}`);
    loadStatus();
    loadMemoryVault();
  } catch (_) {
    showToast("Memory reclaim failed");
  }
}

async function trainContinualModel() {
  try {
    const res = await fetch("/api/memory/train", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ epochs: 80, seed_defaults: true }),
    });
    const d = await res.json();
    if (d.trained) {
      showToast(`EWC continual model updated (${d.episodes_total} ep · ${(Number(d.accuracy || 0) * 100).toFixed(0)}% acc)`);
    } else {
      showToast("No routing episodes logged yet to train EWC");
    }
    loadMemoryVault();
    updateSpeculativeRadar();
  } catch (_) {
    showToast("EWC training failed");
  }
}

async function runAntiForgettingAudit() {
  const box = document.getElementById("mem-audit-box");
  if (box) {
    box.style.display = "block";
    box.textContent = "Running Naive SGD vs EWC+Replay retention test...";
  }
  try {
    const res = await fetch("/api/memory/audit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({}),
    });
    const d = await res.json();
    const na = Math.round(Number(d.naive_task_a_after || 0) * 100);
    const ea = Math.round(Number(d.ewc_task_a_after || 0) * 100);
    const eb = Math.round(Number(d.ewc_task_b_after || 0) * 100);
    if (box) {
      box.textContent = `${d.passed ? "PASS" : "CHECK"} · Naive A→B kept ${na}% · EWC+Replay kept ${ea}% / B=${eb}% (${d.mlp_mean_us} μs)`;
    }
    showToast(d.passed ? "Anti-forgetting audit PASSED (100% retained)" : "Anti-forgetting audit completed");
  } catch (_) {
    if (box) box.textContent = "Audit request failed";
  }
}

async function installMemoryFact() {
  const topicEl = document.getElementById("mem-topic-input");
  const bodyEl = document.getElementById("mem-content-input");
  const topic = (topicEl?.value || "general").trim();
  const content = (bodyEl?.value || "").trim();
  if (!content) { showToast("Enter memory text first"); return; }
  try {
    const res = await fetch("/api/memory/remember", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ topic, content }),
    });
    if (res.ok) {
      if (bodyEl) bodyEl.value = "";
      showToast("Persistent memory installed");
      loadMemoryVault();
    }
  } catch (_) {
    showToast("Failed to install memory");
  }
}

async function forgetMemoryFact(factId) {
  try {
    await fetch(`/api/memory/fact/${Number(factId)}`, { method: "DELETE" });
    loadMemoryVault();
    showToast("Memory removed");
  } catch (_) {}
}

async function teachFrank() {
  const pEl = document.getElementById("frank-teach-input");
  const iEl = document.getElementById("frank-teach-intent");
  const prompt = (pEl?.value || "").trim();
  const intent = iEl?.value || "fast_code";
  if (!prompt) { showToast("Enter an example prompt for Frank"); return; }
  try {
    const res = await fetch("/api/frank/teach", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt, intent }),
    });
    const d = await res.json();
    if (res.ok && d.taught) {
      if (pEl) pEl.value = "";
      showToast(`Frank learned '${intent}' (retention ${(Number(d.curriculum_retention || 1) * 100).toFixed(0)}%)`);
    } else {
      showToast(d.error || "Teach failed");
    }
  } catch (_) {
    showToast("Could not reach /api/frank/teach");
  }
}

/* ── PERSISTENT SQLITE SESSIONS ─────────────────────────── */
function formatRelativeIso(iso) {
  if (!iso) return "";
  try {
    const dt = new Date(iso);
    const diffMin = Math.round((Date.now() - dt.getTime()) / 60000);
    if (diffMin < 1) return "just now";
    if (diffMin < 60) return `${diffMin}m ago`;
    const diffHr = Math.round(diffMin / 60);
    if (diffHr < 24) return `${diffHr}h ago`;
    return dt.toLocaleDateString();
  } catch (_) {
    return "";
  }
}

let initialSessionRestored = false;
async function loadSessions() {
  const listEl = document.getElementById("session-list");
  if (!listEl) return;
  try {
    const res = await fetch("/api/sessions");
    const data = await res.json();
    if (Array.isArray(data.sent_files)) {
      renderSentFilesArchive(data.sent_files);
    }
    const sessions = Array.isArray(data.sessions) ? data.sessions : [];
    if (!sessions.length) {
      listEl.innerHTML = `<div style="padding:18px 10px; color:var(--muted); font-size:12px;">No saved sessions yet. Send a prompt to begin a persistent thread.</div>`;
      return;
    }
    if (!initialSessionRestored) {
      initialSessionRestored = true;
      const savedSid = localStorage.getItem("jupiter_studio_active_session");
      if (savedSid && !activeSessionId && sessions.some((s) => s.id === savedSid)) {
        openSession(savedSid);
        return;
      }
    }
    listEl.innerHTML = sessions.map((s) => {
      const isAct = s.id === activeSessionId;
      const count = Number(s.message_count || 0);
      return `
        <div class="session-item ${isAct ? "active" : ""}" onclick="openSession('${escapeHtml(s.id)}')">
          <div class="session-main">
            <div class="session-title">${escapeHtml(s.title || "Studio Session")}</div>
            <div class="session-meta">
              <span>${count} msg</span>
              <span>·</span>
              <span>${escapeHtml(formatRelativeIso(s.updated_at || s.created_at))}</span>
            </div>
          </div>
          <button class="session-del" title="Delete session" onclick="event.stopPropagation(); deleteSession('${escapeHtml(s.id)}')">&times;</button>
        </div>
      `;
    }).join("");
  } catch (_) {
    listEl.innerHTML = `<div style="padding:14px 10px; color:var(--muted); font-size:12px;">Session history offline</div>`;
  }
}

function clearThreadDom() {
  const inner = document.getElementById("thread-inner");
  if (!inner) return;
  inner.innerHTML = `
    <div class="empty-state" id="empty-state">
      <div class="empty-badge">MEMORYOS PRECISION WORKSTATION</div>
      <h1 class="empty-title">Jupiter Studio</h1>
      <p class="empty-sub">
        Zero-VRAM cloud-first cascade across AMD Token Lab, NVIDIA Brev, Lemonade Server, and Ollama — backed by persistent SQLite sessions and pre-send speculative routing.
      </p>
      <div class="starter-grid">
        <button class="starter-card" onclick="useStarter('Audit the MemoryOS repository architecture and highlight the highest-leverage improvements.')">
          <div class="starter-k">ARCHITECTURE</div>
          <div class="starter-t">Audit workspace design &amp; modules</div>
        </button>
        <button class="starter-card" onclick="useStarter('Inspect local hardware VRAM headroom and recommend an optimal Hydra routing policy.')">
          <div class="starter-k">TELEMETRY</div>
          <div class="starter-t">Hardware &amp; VRAM routing profile</div>
        </button>
        <button class="starter-card" onclick="useStarter('Compare two frontier models on designing a deterministic agent memory compaction pass.')">
          <div class="starter-k">SPLIT-BRAIN</div>
          <div class="starter-t">Compare reasoning strategies</div>
        </button>
        <button class="starter-card" onclick="selectCoreFiles(); switchRailTab('workspace'); showToast('Core workspace files attached.');">
          <div class="starter-k">CONTEXT</div>
          <div class="starter-t">Attach core repository files</div>
        </button>
      </div>
    </div>
  `;
}

function dismissEmptyState() {
  const empty = document.getElementById("empty-state");
  if (empty) empty.remove();
}

function appendUserMessageEl(text, extraHtml = "", createdAt = "") {
  dismissEmptyState();
  const inner = document.getElementById("thread-inner");
  const uMsg = document.createElement("div");
  uMsg.className = "msg user";
  const timeStr = formatClockTime(createdAt);
  uMsg.innerHTML = `
    <div class="msg-head">
      <span class="meta-tag" style="color:var(--text);">YOU</span>
      <div style="display:flex; gap:8px; align-items:center;">
        ${timeStr ? `<span class="msg-time">${escapeHtml(timeStr)}</span>` : ""}
        <button class="msg-copy-btn" data-role="copy-user">Copy</button>
      </div>
    </div>
    <div class="md-body">${renderMarkdown(text || "")}</div>
    ${extraHtml}
  `;
  const copyBtn = uMsg.querySelector('[data-role="copy-user"]');
  if (copyBtn) copyBtn.onclick = () => copyToClipboard(text || "");
  inner.appendChild(uMsg);
  scrollThreadBottom();
  return uMsg;
}

function appendAssistantMessageEl(metaLabel, metaClass = "meta-cloud", createdAt = "") {
  dismissEmptyState();
  const inner = document.getElementById("thread-inner");
  const aMsg = document.createElement("div");
  aMsg.className = "msg assistant";
  const timeStr = formatClockTime(createdAt);
  aMsg.innerHTML = `
    <div class="msg-head">
      <span class="meta-tag ${metaClass}" data-role="meta">${escapeHtml(formatMetaLabelDisplay(metaLabel))}</span>
      <div style="display:flex; gap:6px; align-items:center;">
        ${timeStr ? `<span class="msg-time" data-role="time">${escapeHtml(timeStr)}</span>` : `<span class="msg-time" data-role="time"></span>`}
        <button class="msg-copy-btn" data-role="proof" style="display:none;" title="Inspect &amp; verify cryptographic Proof Capsule in Carbon Vault">Proof</button>
        <button class="msg-copy-btn" data-role="speak" onclick="speakAssistantEl(this)">Speak</button>
        <button class="msg-copy-btn" data-role="copy" style="display:none;">Copy</button>
      </div>
    </div>
    <details class="reasoning-box" data-role="reasoning-box" style="display:none;">
      <summary>Reasoning Trace</summary>
      <div class="reasoning-content" data-role="reasoning-content"></div>
    </details>
    <div class="md-body" data-role="content" style="color:var(--muted);">Thinking...</div>
  `;
  inner.appendChild(aMsg);
  scrollThreadBottom();
  return aMsg;
}

async function speakAssistantEl(btn) {
  const msgEl = btn?.closest(".msg");
  const text = (msgEl?.querySelector('[data-role="content"]')?.innerText || "").trim();
  if (!text) return;
  const orig = btn.textContent;
  btn.textContent = "CUDA...";
  btn.disabled = true;
  try {
    const res = await fetch("/api/voice/speak", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: "custom_voice", speaker: "Ryan", text: text.slice(0, 1200) }),
    });
    const d = await res.json();
    if (d && d.audio_url) {
      const a = new Audio(d.audio_url);
      a.play();
      showToast(`Speaking via CUDA (${d.latency_ms || 0} ms)`);
    } else if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(new SpeechSynthesisUtterance(text.slice(0, 800)));
      showToast("Voice Studio (:7870) offline — using browser speech");
    }
  } catch {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(new SpeechSynthesisUtterance(text.slice(0, 800)));
    }
  } finally {
    btn.textContent = orig;
    btn.disabled = false;
  }
}

function scrollThreadBottom() {
  const wrap = document.getElementById("chat-log");
  if (wrap) wrap.scrollTop = wrap.scrollHeight;
}

async function openSession(sid) {
  if (!sid) return;
  try {
    const res = await fetch(`/api/sessions/${encodeURIComponent(sid)}`);
    if (!res.ok) throw new Error("Failed to load session");
    const data = await res.json();
    activeSessionId = sid;
    try { localStorage.setItem("jupiter_studio_active_session", sid); } catch (_) {}
    chatHistory = [];
    const inner = document.getElementById("thread-inner");
    inner.innerHTML = "";
    const msgs = Array.isArray(data.messages) ? data.messages : [];
    if (!msgs.length) {
      clearThreadDom();
    } else {
      for (const m of msgs) {
        if (m.role === "user") {
          const filesHtml = renderSentFilePillsFromMeta(m.meta_label || "");
          appendUserMessageEl(m.content || "", filesHtml, m.created_at || "");
          chatHistory.push({ role: "user", content: m.content || "" });
        } else {
          const isErr = String(m.meta_label || "").startsWith("ERROR");
          const aMsg = appendAssistantMessageEl(m.meta_label || "Restored Reply", isErr ? "meta-error" : "meta-cloud", m.created_at || "");
          const rBox = aMsg.querySelector('[data-role="reasoning-box"]');
          const rBody = aMsg.querySelector('[data-role="reasoning-content"]');
          const cEl = aMsg.querySelector('[data-role="content"]');
          const copyBtn = aMsg.querySelector('[data-role="copy"]');
          if (m.reasoning && rBox && rBody) {
            rBox.style.display = "block";
            rBody.textContent = m.reasoning;
          }
          cEl.style.color = "";
          cEl.innerHTML = renderMarkdown(m.content || "");
          if (copyBtn) {
            copyBtn.style.display = "inline-block";
            copyBtn.onclick = () => copyToClipboard(m.content || "");
          }
          chatHistory.push({ role: "assistant", content: m.content || "" });
        }
      }
    }
    if (data.session && data.session.target) {
      const sel = document.getElementById("target-selector");
      if (sel && Array.from(sel.options).some((o) => o.value === data.session.target)) {
        sel.value = data.session.target;
        onTargetChange();
      }
    }
    loadSessions();
  } catch (err) {
    showToast(err.message || "Could not load session");
  }
}

async function newSession() {
  stopGeneration();
  activeSessionId = null;
  try { localStorage.removeItem("jupiter_studio_active_session"); } catch (_) {}
  chatHistory = [];
  clearThreadDom();
  loadSessions();
  document.getElementById("prompt-input")?.focus();
}

function clearChat() {
  newSession();
}

async function deleteSession(sid) {
  try {
    await fetch(`/api/sessions/${encodeURIComponent(sid)}`, { method: "DELETE" });
    if (activeSessionId === sid) {
      activeSessionId = null;
      chatHistory = [];
      clearThreadDom();
    }
    loadSessions();
    showToast("Session removed");
  } catch (_) {
    showToast("Delete failed");
  }
}

/* ── MODELS, TELEMETRY & WORKSPACE ──────────────────────── */
function getFileRelPath(entry) {
  if (typeof entry === "string") return entry;
  return entry && typeof entry === "object" ? String(entry.rel_path || "") : "";
}

let lastModelsData = null;
let manualRunHelperOpen = false;
let currentModelRunCmd = "";

function toggleModelRunHelper() {
  manualRunHelperOpen = !manualRunHelperOpen;
  updateModelRunHelper();
}

function copyModelRunCmd() {
  if (!currentModelRunCmd) return;
  navigator.clipboard?.writeText(currentModelRunCmd).then(() => showToast("Command copied")).catch(() => showToast(currentModelRunCmd));
}

function updateModelRunHelper() {
  const bar = document.getElementById("model-run-helper");
  const badge = document.getElementById("mrh-badge");
  const text = document.getElementById("mrh-text");
  const cmdEl = document.getElementById("mrh-cmd");
  const copyBtn = document.getElementById("mrh-copy");
  const target = document.getElementById("target-selector")?.value || "auto:d3";
  if (!bar || !badge || !text || !cmdEl || !copyBtn) return;

  const p = lastModelsData?.providers || {};
  const oInstalled = Array.isArray(lastModelsData?.ollama_installed) ? lastModelsData.ollama_installed : [];
  const lInstalled = Array.isArray(lastModelsData?.lemonade_installed) ? lastModelsData.lemonade_installed : [];

  let status = "READY";
  let msg = "Ready to run — type a prompt below.";
  let cmd = "";
  let needsAction = false;

  if (target.startsWith("studio:")) {
    status = "BUILT-IN READY";
    msg = "Frank-v1 runs offline on CPU (0 MB VRAM). Zero download needed.";
  } else if (target.startsWith("auto:")) {
    status = "AUTO-ROUTER";
    msg = "Routes automatically across your ready cloud + local servers (Token Lab, HF, Ollama, Lemonade, Frank-v1).";
  } else if (target.startsWith("ollama:")) {
    const modelName = target.slice("ollama:".length);
    const hasExact = oInstalled.some((m) => m === modelName || m === `${modelName}:latest`);
    const isFrank = modelName === "frank" || modelName === "frank:latest";
    const setupCmd = isFrank ? "ollama create frank -f memory/models/Modelfile.frank" : `ollama pull ${modelName}`;
    if (!p.ollama?.ready) {
      status = "START OLLAMA";
      msg = p.ollama?.reason || "Ollama server is offline. Start Ollama app, then select a local model:";
      cmd = hasExact ? "ollama serve" : `ollama serve  # then: ${setupCmd}`;
      needsAction = true;
    } else if (!hasExact) {
      status = "DOWNLOAD NEEDED";
      msg = isFrank
        ? "Build local Frank alias from Modelfile.frank once in PowerShell/Terminal:"
        : "Not downloaded yet in Ollama. Run this once in PowerShell/Terminal, then send a prompt:";
      cmd = setupCmd;
      needsAction = true;
    } else {
      status = "OLLAMA READY";
      msg = `Installed locally in Ollama (${modelName}). Ready to chat.`;
    }
  } else if (target.startsWith("lemonade:")) {
    const modelName = target.slice("lemonade:".length);
    const hasExact = lInstalled.includes(modelName);
    if (!p.lemonade?.ready && lInstalled.length === 0 && (p.lemonade?.reason || "").includes("0 models")) {
      status = "DOWNLOAD NEEDED";
      msg = "Lemonade Server is running on :13305, but 0 models are downloaded yet. Pull a GGUF model:";
      cmd = `lemonade-server pull ${modelName}`;
      needsAction = true;
    } else if (!p.lemonade?.ready) {
      status = "START LEMONADE";
      msg = "Start AMD Lemonade Server (or run Jupiter Studio natively on Windows to reach 127.0.0.1:13305):";
      cmd = `lemonade-server serve --port 13305 --host 0.0.0.0`;
      needsAction = true;
    } else if (!hasExact) {
      status = "DOWNLOAD NEEDED";
      const avail = lInstalled.length ? ` Installed now: ${lInstalled.join(", ")}.` : "";
      msg = `Not downloaded in Lemonade yet.${avail} Pull it with:`;
      cmd = `lemonade-server pull ${modelName}`;
      needsAction = true;
    } else {
      status = "LEMONADE READY";
      msg = `Downloaded & ready on AMD Lemonade Server (:13305).`;
    }
  } else if (target.startsWith("vllm:")) {
    const modelName = target.slice("vllm:".length);
    if (!p.vllm?.ready) {
      status = "START vLLM";
      msg = "Start a local vLLM server on port 8000:";
      cmd = `vllm serve ${modelName} --port 8000`;
      needsAction = true;
    }
  } else if (target.startsWith("flare:")) {
    if (!p.flare?.ready) {
      status = "START FLARE";
      msg = "Start your local NVIDIA Flare endpoint on port 8080 (set FLARE_BASE_URL in .env if different).";
      needsAction = true;
    }
  } else {
    const keyMap = {
      "cloud:": ["cloud", "TOKENLAB_API_KEY"],
      "openai:": ["openai", "OPENAI_API_KEY"],
      "gemini:": ["gemini", "GEMINI_API_KEY"],
      "groq:": ["groq", "GROQ_API_KEY"],
      "mistral:": ["mistral", "MISTRAL_API_KEY"],
      "openrouter:": ["openrouter", "OPENROUTER_API_KEY"],
      "cerebras:": ["cerebras", "CEREBRAS_API_KEY"],
      "nv:": ["nv", "NVIDIA_API_KEY"],
      "do:": ["do", "DO_MODEL_ACCESS_KEY"],
      "hf:": ["hf", "HF_TOKEN"],
    };
    for (const [prefix, [provKey, envVar]] of Object.entries(keyMap)) {
      if (target.startsWith(prefix)) {
        if (p[provKey]?.billing_error) {
          status = "NO CREDITS";
          msg = p[provKey].reason || `${envVar} has no remaining credits or was rejected.`;
          cmd = "";
          needsAction = true;
        } else if (!p[provKey]?.ready) {
          status = "ADD API KEY";
          msg = `Add ${envVar} to .env and restart Jupiter Studio (0 MB local VRAM):`;
          cmd = `${envVar}=your_key_here`;
          needsAction = true;
        } else {
          status = "CLOUD READY";
          msg = "Cloud provider configured (0 MB local VRAM). Ready to chat.";
        }
        break;
      }
    }
  }

  currentModelRunCmd = cmd;
  badge.textContent = status;
  text.textContent = msg;
  if (cmd) {
    cmdEl.style.display = "inline-block";
    cmdEl.textContent = cmd;
    copyBtn.style.display = "inline-flex";
  } else {
    cmdEl.style.display = "none";
    copyBtn.style.display = "none";
  }
  bar.style.display = (needsAction || manualRunHelperOpen) ? "flex" : "none";
}

function syncCloudOptGroup(groupId, provObj, title, envVar) {
  const grp = document.getElementById(groupId);
  if (!grp || !provObj) return;
  if (provObj.ready) {
    grp.label = `${title} [READY · Zero VRAM]`;
  } else if (provObj.billing_error) {
    grp.label = `${title} [NO CREDITS / DISABLED]`;
  } else {
    grp.label = `${title} [OFFLINE · Set ${envVar}]`;
  }
  Array.from(grp.querySelectorAll("option")).forEach((opt) => {
    opt.disabled = !provObj.ready;
  });
}

async function loadModels(verifyKeys = false) {
  try {
    const res = await fetch(verifyKeys ? "/api/models?verify=1" : "/api/models");
    if (!res.ok) return;
    const data = await res.json();
    lastModelsData = data;
    const p = data.providers || {};

    const optStudio = document.getElementById("opt-studio");
    if (optStudio) {
      optStudio.label = "Jupiter Studio Built-In Helper [READY · 0 MB VRAM]";
    }
    syncCloudOptGroup("opt-tokenlab", p.cloud, "AMD Token Lab Cloud", "TOKENLAB_API_KEY");
    syncCloudOptGroup("opt-openai", p.openai, "OpenAI Cloud", "OPENAI_API_KEY");
    syncCloudOptGroup("opt-gemini", p.gemini, "Google Gemini Free API", "GEMINI_API_KEY");
    syncCloudOptGroup("opt-nvidia", p.nv, "NVIDIA NIM Free Cloud", "NVIDIA_API_KEY");
    syncCloudOptGroup("opt-digitalocean", p.do, "DigitalOcean MI300X", "DO_MODEL_ACCESS_KEY");
    syncCloudOptGroup("opt-groq", p.groq, "Groq Free LPU Cloud", "GROQ_API_KEY");
    syncCloudOptGroup("opt-mistral", p.mistral, "Mistral Cloud", "MISTRAL_API_KEY");
    syncCloudOptGroup("opt-openrouter", p.openrouter, "OpenRouter Free Models", "OPENROUTER_API_KEY");
    syncCloudOptGroup("opt-cerebras", p.cerebras, "Cerebras Free Cloud", "CEREBRAS_API_KEY");

    const optLemonade = document.getElementById("opt-lemonade");
    if (optLemonade && p.lemonade) {
      const lModels = Array.isArray(data.lemonade_installed) ? data.lemonade_installed : [];
      if (p.lemonade.ready) {
        optLemonade.label = `AMD Lemonade Server (${lModels.length} Ready)`;
      } else if ((p.lemonade.reason || "").includes("0 models")) {
        optLemonade.label = "AMD Lemonade Server [ONLINE · 0 Models Downloaded]";
      } else {
        optLemonade.label = "AMD Lemonade Server [OFFLINE]";
      }
      if (lModels.length > 0) {
        const existing = new Set(Array.from(optLemonade.querySelectorAll("option")).map((o) => o.value));
        lModels.forEach((mId) => {
          const val = `lemonade:${mId}`;
          if (!existing.has(val)) {
            const opt = document.createElement("option");
            opt.value = val;
            opt.textContent = `${mId} (Lemonade Live)`;
            optLemonade.insertBefore(opt, optLemonade.firstChild);
          }
        });
      }
      const lSet = new Set(lModels);
      Array.from(optLemonade.querySelectorAll("option")).forEach((opt) => {
        const mid = opt.value.slice("lemonade:".length);
        opt.disabled = !(p.lemonade.ready && lSet.has(mid));
      });
    }
    const optOllama = document.getElementById("opt-ollama");
    const oModels = Array.isArray(data.ollama_installed) ? data.ollama_installed : [];
    const oSet = new Set(oModels);
    const hasOllamaModel = (mid) => oSet.has(mid) || oSet.has(`${mid}:latest`);
    if (optOllama && p.ollama) {
      optOllama.label = p.ollama.ready
        ? `Local Models (Ollama · ${oModels.length} Installed)`
        : `Local Models (${p.ollama.reason || "Ollama Offline"})`;
      if (oModels.length > 0) {
        const existing = new Set(Array.from(optOllama.querySelectorAll("option")).map((o) => o.value));
        oModels.forEach((mId) => {
          const val = `ollama:${mId}`;
          if (!existing.has(val)) {
            const opt = document.createElement("option");
            opt.value = val;
            opt.textContent = `${mId} (Ollama Installed)`;
            optOllama.insertBefore(opt, optOllama.firstChild);
          }
        });
      }
      Array.from(optOllama.querySelectorAll("option")).forEach((opt) => {
        const mid = opt.value.slice("ollama:".length);
        opt.disabled = !(p.ollama.ready && hasOllamaModel(mid));
      });
    }
    const optSpark = document.getElementById("opt-spark");
    if (optSpark) {
      const vModels = Array.isArray(data.vllm_installed) ? data.vllm_installed : [];
      const sparkReady = Boolean((p.vllm && p.vllm.ready) || (p.flare && p.flare.ready));
      optSpark.label = vModels.length
        ? `DGX Spark / MI300X Tunnel (:8000 · ${vModels.length} Live)`
        : `DGX Spark / GB10 Local ${sparkReady ? "[READY]" : "[OFFLINE]"}`;
      if (vModels.length > 0) {
        const existing = new Set(Array.from(optSpark.querySelectorAll("option")).map((o) => o.value));
        vModels.forEach((mId) => {
          const val = `vllm:${mId}`;
          if (!existing.has(val)) {
            const opt = document.createElement("option");
            opt.value = val;
            opt.textContent = `${mId} (vLLM :8000 Live)`;
            optSpark.insertBefore(opt, optSpark.firstChild);
          }
        });
      }
      const vSet = new Set(vModels);
      Array.from(optSpark.querySelectorAll("option")).forEach((opt) => {
        if (opt.value.startsWith("ollama:")) {
          opt.disabled = !(p.ollama?.ready && hasOllamaModel(opt.value.slice("ollama:".length)));
        } else if (opt.value.startsWith("vllm:")) {
          const mid = opt.value.slice("vllm:".length);
          opt.disabled = !(p.vllm && p.vllm.ready && (!vSet.size || vSet.has(mid)));
        } else if (opt.value.startsWith("flare:")) {
          opt.disabled = !Boolean(p.flare && p.flare.ready);
        }
      });
    }
    updateModelRunHelper();
  } catch (_) {}
}

async function loadStatus() {
  try {
    const res = await fetch("/api/status");
    if (!res.ok) return;
    const data = await res.json();
    const gpuEl = document.getElementById("hw-gpu");
    const hwVramEl = document.getElementById("hw-vram");
    const healthEl = document.getElementById("hw-health");
    const barEl = document.getElementById("hw-vram-bar");
    const gateEl = document.getElementById("pol-gate");
    const vramEl = document.getElementById("pol-vram");
    const cardsEl = document.getElementById("pol-cards");

    const gpu = data.gpu || {};
    const usedMb = Number(gpu.used_vram_mb ?? 0);
    const totalMb = Number(gpu.total_vram_mb ?? 0);
    const utilPct = Number(gpu.utilization_pct ?? 0);
    const suffix = gpu.is_unified_memory ? " Unified" : "";
    if (gpuEl) {
      gpuEl.textContent = gpu.device_name || "CPU Mode";
    }
    if (hwVramEl) {
      hwVramEl.textContent = `${usedMb} / ${totalMb} MB${suffix} (${utilPct}% Load)`;
    }
    if (barEl) {
      const pct = totalMb > 0 ? Math.min(100, Math.round((usedMb / totalMb) * 100)) : 4;
      barEl.style.width = `${pct}%`;
    }
    if (healthEl && data.health) {
      const score = Number(data.health.score ?? 100);
      const grade = data.health.grade || "A";
      const tempVal = gpu.temperature_c !== null && gpu.temperature_c !== undefined ? Number(gpu.temperature_c) : null;
      healthEl.textContent = tempVal !== null ? `${Math.round(tempVal)}C · ${score}/${grade}` : `${score}/${grade}`;
      healthEl.style.color = "";
      const heatAlert = score < 80 || (tempVal !== null && tempVal >= 60);
      healthEl.classList.toggle("heat-warn", heatAlert);
    }
    if (data.policy) {
      if (gateEl) gateEl.textContent = data.policy.cpu_gate_ms != null ? `${data.policy.cpu_gate_ms} ms` : "--";
      if (vramEl) vramEl.textContent = `${data.policy.local_vram_saved_pct ?? 100}%`;
      if (cardsEl) cardsEl.textContent = `${data.policy.active_cards ?? 0} Active`;
    }

    const optTL = document.getElementById("opt-tokenlab");
    if (optTL && data.cloud?.amd_tokenlab) {
      optTL.label = `AMD Token Lab Cloud ${data.cloud.amd_tokenlab.configured ? "[READY]" : "[OFFLINE · Set Key]"}`;
    }
    const optNV = document.getElementById("opt-nvidia");
    if (optNV && data.cloud?.nvidia_brev) {
      optNV.label = `NVIDIA NIM / Brev Cloud ${data.cloud.nvidia_brev.configured ? "[READY]" : "[OFFLINE · Set Key]"}`;
    }
    const optDO = document.getElementById("opt-digitalocean");
    if (optDO && data.cloud?.digitalocean_mi300x) {
      optDO.label = `DigitalOcean Serverless ${data.cloud.digitalocean_mi300x.configured ? "[READY]" : "[OFFLINE · Set Key]"}`;
    }
  } catch (_) {}
}

async function loadWorkspaceFiles() {
  try {
    const res = await fetch("/api/workspace/files");
    if (!res.ok) return;
    const data = await res.json();
    const rawFiles = Array.isArray(data.files) ? data.files : [];
    allWorkspaceFiles = rawFiles.map(getFileRelPath).filter(Boolean);
    const availableSet = new Set(allWorkspaceFiles);
    selectedFiles = selectedFiles.filter((p) => availableSet.has(p));
    const brEl = document.getElementById("ws-branch");
    const cntEl = document.getElementById("ws-file-count");
    if (brEl) brEl.textContent = data.git_branch || "workspace";
    if (cntEl) cntEl.textContent = `${allWorkspaceFiles.length} files`;
    renderWorkspaceFileList();
  } catch (_) {}
}

function renderWorkspaceFileList() {
  const listEl = document.getElementById("workspace-file-list");
  if (!listEl) return;
  const q = (document.getElementById("ws-filter-input")?.value || "").trim().toLowerCase();
  const filtered = allWorkspaceFiles.filter((f) => !q || f.toLowerCase().includes(q)).slice(0, 120);
  if (!filtered.length) {
    listEl.innerHTML = `<div style="padding:10px 6px; color:var(--muted); font-size:11.5px;">No matching files</div>`;
    return;
  }
  listEl.innerHTML = filtered.map((relPath) => {
    const checked = selectedFiles.includes(relPath) ? "checked" : "";
    return `
      <label class="ws-file-row">
        <input type="checkbox" class="ws-file-cb" ${checked} onchange="toggleWorkspaceFile('${escapeHtml(relPath)}', this.checked)" />
        <span style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${escapeHtml(relPath)}</span>
      </label>
    `;
  }).join("");
}

function toggleWorkspaceFile(path, on) {
  if (on && !selectedFiles.includes(path)) selectedFiles.push(path);
  if (!on) selectedFiles = selectedFiles.filter((p) => p !== path);
  renderAttachmentPreview();
}

function selectCoreFiles() {
  const preferred = ["apps/jupiter_studio.py", "apps/jupiter_studio_ui.py", "README.md", "memoryos.py"];
  const picked = allWorkspaceFiles.filter((f) => preferred.some((p) => f.endsWith(p))).slice(0, 5);
  selectedFiles = Array.from(new Set([...selectedFiles, ...picked]));
  renderWorkspaceFileList();
  renderAttachmentPreview();
}

async function exportCopilotBundle() {
  try {
    const res = await fetch("/api/workspace/copilot-bundle", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        goal: document.getElementById("prompt-input")?.value || "",
        files: selectedFiles,
        advice: "",
      }),
    });
    const data = await res.json();
    if (data.bundle) {
      await copyToClipboard(data.bundle);
      showToast("Copilot context bundle copied");
    }
  } catch (_) {
    showToast("Export failed");
  }
}

/* ── FILE & IMAGE ATTACHMENTS ───────────────────────────── */
function addFilesFromList(fileList) {
  if (!fileList || !fileList.length) return;
  for (const file of fileList) {
    if (isSensitiveFilename(file.name)) {
      showToast(`Blocked secret file: ${file.name}`);
      continue;
    }
    const reader = new FileReader();
    if ((file.type || "").startsWith("image/")) {
      reader.onload = () => {
        if (isSafeImageDataUri(reader.result)) {
          currentAttachedImage = reader.result;
          renderAttachmentPreview();
        }
      };
      reader.readAsDataURL(file);
    } else {
      reader.onload = () => {
        uploadedFiles.push({ name: file.name, content: String(reader.result || "").slice(0, 120000) });
        renderAttachmentPreview();
      };
      reader.readAsText(file);
    }
  }
}

function clearAllAttachments() {
  uploadedFiles = [];
  selectedFiles = [];
  currentAttachedImage = null;
  renderWorkspaceFileList();
  renderAttachmentPreview();
}

function renderAttachmentPreview() {
  const box = document.getElementById("attachment-preview");
  if (!box) return;
  const chips = [];
  if (currentAttachedImage) {
    chips.push(`<span class="attach-chip">Image attached <button onclick="currentAttachedImage=null; renderAttachmentPreview();">&times;</button></span>`);
  }
  uploadedFiles.forEach((f, idx) => {
    chips.push(`<span class="attach-chip">${escapeHtml(f.name)} <button onclick="uploadedFiles.splice(${idx},1); renderAttachmentPreview();">&times;</button></span>`);
  });
  selectedFiles.forEach((p, idx) => {
    chips.push(`<span class="attach-chip">${escapeHtml(p)} <button onclick="selectedFiles.splice(${idx},1); renderWorkspaceFileList(); renderAttachmentPreview();">&times;</button></span>`);
  });
  box.innerHTML = chips.join("");
  box.classList.toggle("visible", chips.length > 0);
}

/* ── SPECULATIVE RADAR & COMMAND PALETTE ────────────────── */
function onTargetChange() {
  const sel = document.getElementById("target-selector");
  const rt = document.getElementById("rad-route");
  if (sel && rt) rt.textContent = sel.value;
  updateModelRunHelper();
  updateSpeculativeRadar();
}

function scheduleSpeculativeRadar() {
  clearTimeout(radarTimer);
  radarTimer = setTimeout(updateSpeculativeRadar, 180);
}

async function updateSpeculativeRadar() {
  const text = document.getElementById("prompt-input")?.value || "";
  const target = document.getElementById("target-selector")?.value || "auto:d3";
  quantumPulse = Math.min(1.0, quantumPulse + 0.18);
  const extraChars = uploadedFiles.reduce((acc, f) => acc + (f.content ? f.content.length : 0), 0);
  const fileCount = uploadedFiles.length + selectedFiles.length;
  try {
    const res = await fetch("/api/speculate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        prompt: text,
        target: target,
        has_image: Boolean(currentAttachedImage),
        file_count: fileCount,
        extra_chars: extraChars,
      }),
    });
    if (!res.ok) return;
    const d = await res.json();
    const rawProb = d.p_offload ?? 0.88;
    const pct = (Number(rawProb) * 100).toFixed(1);
    const latNum = Number(d.mlp_latency_us || 0);
    const latStr = latNum >= 1000 ? `${(latNum / 1000).toFixed(2)} ms` : `${latNum.toFixed(1)} μs`;
    const bar = document.getElementById("rad-mlp-bar");
    const mlpEl = document.getElementById("rad-mlp");
    const rtEl = document.getElementById("rad-route");
    const tokEl = document.getElementById("rad-tok");
    const vrEl = document.getElementById("rad-vram");
    if (bar) bar.style.width = `${Math.max(6, Math.min(100, Number(pct)))}%`;
    if (mlpEl) mlpEl.textContent = `${pct}% · ${latStr}`;
    if (rtEl) rtEl.textContent = target === "auto:d3" ? `d3 → ${d.predicted_model}` : target;
    if (tokEl) tokEl.textContent = `~${Number(d.est_tokens || 1).toLocaleString()} tok`;
    if (vrEl) vrEl.textContent = d.is_local ? "Local Exec" : `${d.vram_saved_gb ?? 0} GB saved`;
    lastSpeculationSnapshot = d;
    if (text.trim() && d.frank) {
      renderFrankChip(d.frank, false);
    } else if (!text.trim() && lastLockedFrankDecision) {
      renderFrankChip(lastLockedFrankDecision, false);
    } else {
      updateFrankPresentation(null, d, false);
    }
  } catch (_) {}
}

function openCommandPalette() {
  const back = document.getElementById("cmd-backdrop");
  const inp = document.getElementById("cmd-search");
  if (!back || !inp) return;
  back.classList.add("open");
  inp.value = "";
  renderCommandPalette();
  setTimeout(() => inp.focus(), 20);
}

function closeCommandPalette() {
  document.getElementById("cmd-backdrop")?.classList.remove("open");
}

function getPaletteEntries() {
  const sel = document.getElementById("target-selector");
  const entries = [];
  if (sel) {
    Array.from(sel.options).forEach((opt) => {
      const grp = opt.parentElement && opt.parentElement.tagName === "OPTGROUP" ? opt.parentElement.label : "Auto";
      entries.push({ label: opt.textContent, group: grp, action: () => { sel.value = opt.value; onTargetChange(); } });
    });
  }
  entries.push({ label: "View: Operations Console", group: "Stage", action: () => switchStageView("ops") });
  entries.push({ label: "View: Carbon Vault (Sovereign Proof Capsules, Ledger Gates & Zero-Trust Verifier)", group: "Stage", action: () => switchStageView("vault") });
  entries.push({ label: "View: Wayback Time Machine (Old Site Media & Info Recovery)", group: "Stage", action: () => switchStageView("wayback") });
  entries.push({ label: "Frank GitHub Issue Fixer & Public Glass Box Trust Receipts (.jtrust.json)", group: "Trust", action: () => { switchStageView("vault"); setTimeout(() => document.getElementById("if-issue-ref")?.focus(), 80); } });
  entries.push({ label: "Connect Zed / JetBrains IDEs via ACP (Agent Client Protocol)", group: "ACP", action: () => { switchStageView("control"); setTimeout(() => { const b = document.querySelector('#cc-connector-tabs button[data-conn=\"zed_acp\"]'); selectConnectorTab("zed_acp", b); }, 80); } });
  entries.push({ label: "View: Cloud Video Studio (Analyze & Generate · 0 MB VRAM)", group: "Stage", action: () => switchStageView("video") });
  entries.push({ label: "View: Hugging Face Open-Weight Hub (8GB Fit & $0.00 GGUF)", group: "Stage", action: () => switchStageView("hf") });
  entries.push({ label: "View: Control Centre (Ledger, Breakers, Plugins)", group: "Stage", action: () => switchStageView("control") });
  entries.push({ label: "New Persistent Session", group: "Action", action: () => newSession() });
  entries.push({ label: "Toggle Dual Arena Mode", group: "Action", action: () => toggleDualArena() });
  entries.push({ label: "Toggle Composer Ledger HITL Gate", group: "Action", action: () => toggleLedgerGateMode() });
  entries.push({ label: "Theme: LIGHT", group: "Theme", action: () => setStudioTheme("light") });
  entries.push({ label: "Theme: DARK", group: "Theme", action: () => setStudioTheme("dark") });
  entries.push({ label: "Theme: PURPLE GLASS (2030 CSS Showcase)", group: "Theme", action: () => setStudioTheme("purple") });
  return entries;
}

function renderCommandPalette() {
  const list = document.getElementById("cmd-list");
  const q = (document.getElementById("cmd-search")?.value || "").trim().toLowerCase();
  if (!list) return;
  const items = getPaletteEntries().filter((e) => !q || e.label.toLowerCase().includes(q) || e.group.toLowerCase().includes(q));
  list.innerHTML = "";
  items.slice(0, 30).forEach((item, idx) => {
    const row = document.createElement("div");
    row.className = "cmd-item" + (idx === 0 ? " selected" : "");
    row.innerHTML = `<span>${escapeHtml(item.label)}</span><span class="cmd-group">${escapeHtml(item.group)}</span>`;
    row.onclick = () => { item.action(); closeCommandPalette(); };
    list.appendChild(row);
  });
}

function handlePaletteKey(ev) {
  if (ev.key === "Escape") { closeCommandPalette(); return; }
  if (ev.key === "Enter") {
    ev.preventDefault();
    const first = document.querySelector("#cmd-list .cmd-item");
    if (first) first.click();
  }
}

document.addEventListener("keydown", (ev) => {
  if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === "k") {
    ev.preventDefault();
    const back = document.getElementById("cmd-backdrop");
    if (back && back.classList.contains("open")) closeCommandPalette();
    else openCommandPalette();
  }
});

/* ── COMPOSER & SSE STREAMING ───────────────────────────── */
function autoGrowPrompt(el) {
  if (!el) return;
  el.style.height = "auto";
  el.style.height = Math.min(el.scrollHeight, 190) + "px";
}

function handleComposerKey(ev) {
  if (ev.key === "Enter" && !ev.shiftKey) {
    ev.preventDefault();
    sendPrompt();
  }
}

function useStarter(text) {
  switchStageView("ops");
  const inp = document.getElementById("prompt-input");
  if (!inp) return;
  inp.value = text;
  autoGrowPrompt(inp);
  scheduleSpeculativeRadar();
  inp.focus();
}

let ledgerGateMode = false;
let currentVaultStatus = null;
let lastCleanCapsuleObj = null;

function toggleLedgerGateMode() {
  ledgerGateMode = !ledgerGateMode;
  const btn = document.getElementById("btn-ledger-gate");
  if (btn) btn.classList.toggle("gate-armed", ledgerGateMode);
  showToast(ledgerGateMode ? "Ledger HITL Gate armed for Chat" : "Chat Ledger Gate disarmed");
}

function downloadCapsuleFile(opId) {
  if (!opId) return;
  window.open(`/api/capsules/${encodeURIComponent(opId)}/export?download=1`, "_blank", "noopener");
}

async function inspectCapsuleInVault(opId) {
  if (!opId) return;
  switchStageView("vault");
  await loadCarbonVault();
  await selectVaultCapsule(opId, true);
}

async function loadCarbonVault() {
  try {
    const res = await fetch("/api/capsules/status");
    if (!res.ok) return;
    const d = await res.json();
    currentVaultStatus = d;

    const totalEl = document.getElementById("cv-kpi-total");
    const gatesEl = document.getElementById("cv-kpi-gates");
    const drainedEl = document.getElementById("cv-kpi-drained");
    const modeEl = document.getElementById("cv-kpi-drain-mode");
    const weightsEl = document.getElementById("cv-kpi-weights");
    const drainBadge = document.getElementById("cv-drain-badge");
    const ledgerBadge = document.getElementById("cv-ledger-badge");
    const drainBtn = document.getElementById("btn-cv-drain");

    const isDraining = Boolean(d.drain?.draining);
    if (totalEl) totalEl.textContent = String(Number(d.total_capsules || 0));
    if (gatesEl) gatesEl.textContent = String(Number(d.awaiting_gate_count || 0));
    if (drainedEl) drainedEl.textContent = String(Number(d.paused_drain_count || 0));
    if (modeEl) modeEl.textContent = isDraining ? "DRAINING" : "ACTIVE";
    if (weightsEl) {
      const wSha = String(d.frank_weights?.weights_sha256 || "");
      weightsEl.textContent = wSha ? `${wSha.slice(0, 10)}...` : "Frank-v1";
      weightsEl.title = wSha ? `SHA-256: ${wSha} (${d.frank_weights?.param_count || 3246} float64 params)` : "";
    }
    if (drainBadge) {
      drainBadge.textContent = isDraining ? "NODE DRAINING (CHECKPOINTING)" : "TRAFFIC: ACTIVE";
      drainBadge.style.borderColor = isDraining ? "var(--red)" : "var(--border-strong)";
    }
    if (drainBtn) {
      drainBtn.textContent = isDraining ? "Lift Drain (Accept Traffic)" : "Drain Node";
      drainBtn.classList.toggle("active", isDraining);
    }
    if (ledgerBadge) {
      const lValid = Boolean(d.ledger?.valid);
      ledgerBadge.textContent = `${lValid ? "LEDGER VALID" : "LEDGER TAMPERED"} · ${Number(d.ledger?.event_count || 0)} events`;
      ledgerBadge.style.borderColor = lValid ? "var(--border-strong)" : "var(--red)";
    }

    renderVaultQueue(
      Array.isArray(d.pending_gates) ? d.pending_gates : [],
      Array.isArray(d.paused_drains) ? d.paused_drains : [],
      Array.isArray(d.approved_pending_resume) ? d.approved_pending_resume : []
    );
    renderVaultCapsulesTable(Array.isArray(d.recent_capsules) ? d.recent_capsules : []);
    loadTrustReceipts();
  } catch (_) {}
}

function renderVaultQueue(gates, drains, approvedWaiting) {
  const listEl = document.getElementById("cv-queue-list");
  const pillEl = document.getElementById("cv-queue-pill");
  if (!listEl) return;
  const combined = [...gates, ...drains, ...approvedWaiting];
  if (pillEl) pillEl.textContent = `${combined.length} awaiting action`;
  if (!combined.length) {
    listEl.innerHTML = `<div style="color:var(--muted); font-size:12px;">No runs currently paused at a Ledger Gate or Node Drain checkpoint.</div>`;
    return;
  }
  listEl.innerHTML = combined.map((r) => {
    const opId = String(r.op_id || "");
    const st = String(r.status || "");
    const isGate = st === "AWAITING_GATE";
    const mShort = String(r.merkle_root || "").slice(0, 14);
    const confPct = Math.round(Number(r.frank_confidence || 0) * 100);
    return `
      <div style="padding:10px 12px; border-radius:8px; border:1px solid var(--border-accent); background:var(--bg-surface); display:flex; flex-direction:column; gap:7px;">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
          <div style="font-family:var(--font-mono); font-size:11.5px; font-weight:700; color:var(--text);">
            ${escapeHtml(opId)} · <span style="color:var(--text-soft);">${escapeHtml(st)}</span> ${r.gate_id ? `· ${escapeHtml(r.gate_id)}` : ""}
          </div>
          <span class="branch-pill">Merkle: ${escapeHtml(mShort)}... · ${Number(r.checkpoint_count || 0)} steps</span>
        </div>
        <div style="font-size:12.5px; color:var(--text);">${escapeHtml(r.objective || "")}</div>
        <div style="font-family:var(--font-mono); font-size:11px; color:var(--muted);">
          Frank-v1: ${escapeHtml(r.frank_intent || "auto")} (${confPct}%) -&gt; Planned Route: <b style="color:var(--text-soft);">${escapeHtml(r.primary_target || "auto:d3")}</b>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center;">
          ${isGate ? `
            <input class="ws-input" id="gate-note-${escapeHtml(opId)}" type="text" placeholder="Optional ledger approval/rejection reason..." style="flex:1; min-width:180px; height:28px;" />
            <button class="btn-send" style="height:28px; padding:0 10px;" data-opid="${escapeHtml(opId)}" onclick="decideVaultGate(this.dataset.opid, 'APPROVED', true)">Approve in Ledger &amp; Execute</button>
            <button class="btn-mini" data-opid="${escapeHtml(opId)}" onclick="decideVaultGate(this.dataset.opid, 'REJECTED', false)">Reject in Ledger</button>
          ` : `
            <button class="btn-send" style="height:28px; padding:0 10px;" data-opid="${escapeHtml(opId)}" onclick="resumeSingleCapsule(this.dataset.opid)">Resume Sealed Checkpoint</button>
          `}
          <button class="btn-mini" data-opid="${escapeHtml(opId)}" onclick="selectVaultCapsule(this.dataset.opid, true)">Inspect Proof</button>
        </div>
      </div>
    `;
  }).join("");
}

function renderVaultCapsulesTable(runs) {
  const tbody = document.getElementById("cv-capsules-body");
  if (!tbody) return;
  if (!runs.length) {
    tbody.innerHTML = `<tr><td colspan="6" style="color:var(--muted);">No capsules sealed yet. Dispatch above or send a chat message.</td></tr>`;
    return;
  }
  tbody.innerHTML = runs.map((r) => {
    const opId = String(r.op_id || "");
    const st = String(r.status || "COMPLETE");
    const stCls = getLedgerStatusClass(st);
    const routeLbl = String(r.executed_target || r.primary_target || "auto:d3");
    return `
      <tr class="ledger-row" onclick="selectVaultCapsule('${escapeHtml(opId)}', true)">
        <td style="font-family:var(--font-mono); font-size:11px;">${escapeHtml(opId)}</td>
        <td>${escapeHtml(String(r.objective || "").slice(0, 38))}</td>
        <td style="font-family:var(--font-mono); font-size:11px;">${escapeHtml(routeLbl)}</td>
        <td><span class="status-pill ${stCls}">${escapeHtml(st)}</span></td>
        <td style="font-family:var(--font-mono); font-size:11px;">${Number(r.checkpoint_count || 0)}</td>
        <td>
          <button class="btn-mini" style="padding:2px 7px;" onclick="event.stopPropagation(); downloadCapsuleFile('${escapeHtml(opId)}')">.jproof</button>
        </td>
      </tr>
    `;
  }).join("");
}

async function selectVaultCapsule(opId, autoVerify = true) {
  const detailEl = document.getElementById("cv-capsule-detail");
  if (!opId || !detailEl) return;
  detailEl.innerHTML = `<div style="font-family:var(--font-mono); font-size:11px; color:var(--muted);">Loading capsule ${escapeHtml(opId)}...</div>`;
  try {
    const [runRes, expRes] = await Promise.all([
      fetch(`/api/capsules/${encodeURIComponent(opId)}`),
      fetch(`/api/capsules/${encodeURIComponent(opId)}/export`),
    ]);
    if (!runRes.ok || !expRes.ok) {
      detailEl.innerHTML = `<div style="color:var(--muted); font-size:12px;">No sealed capsule found for ${escapeHtml(opId)}.</div>`;
      return;
    }
    const runDoc = (await runRes.json()).capsule_run || {};
    const capBundle = await expRes.json();
    const chks = Array.isArray(runDoc.checkpoints) ? runDoc.checkpoints : [];
    const stepsHtml = chks.map((c) => {
      const isGate = String(c.stage || "").includes("GATE") || String(c.stage || "").includes("DRAIN");
      return `
        <div class="cv-chk-step${isGate ? " gate-step" : ""}">
          <div style="display:flex; justify-content:space-between; gap:8px; flex-wrap:wrap;">
            <strong style="color:var(--text);">#${Number(c.step_index)} · ${escapeHtml(c.stage)}</strong>
            <span style="color:var(--muted);">Ledger seq #${Number(c.ledger_seq)} (${escapeHtml(c.ledger_event_id)})</span>
          </div>
          <div class="cv-hash-line">chk_sha256 : ${escapeHtml(c.checkpoint_hash)}</div>
          <div class="cv-hash-line">ledger_hash: ${escapeHtml(c.ledger_event_hash)}</div>
        </div>
      `;
    }).join("");

    detailEl.innerHTML = `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:6px;">
        <div style="font-family:var(--font-mono); font-size:11.5px; font-weight:700; color:var(--text);">
          ${escapeHtml(runDoc.op_id)} · Merkle Root: <span style="color:var(--text-soft);">${escapeHtml(String(runDoc.merkle_root || "").slice(0, 20))}...</span>
        </div>
        <div style="display:flex; gap:6px;">
          <button class="btn-mini" onclick="mintTrustReceiptFromCapsule('${escapeHtml(runDoc.op_id)}')">Trust Receipt</button>
          <button class="btn-mini" onclick="downloadCapsuleFile('${escapeHtml(runDoc.op_id)}')">Download .jproof.json</button>
        </div>
      </div>
      <div class="cv-chk-chain">${stepsHtml}</div>
    `;

    lastCleanCapsuleObj = JSON.parse(JSON.stringify(capBundle));
    const ed = document.getElementById("cv-verifier-json");
    if (ed) ed.value = JSON.stringify(capBundle, null, 2);
    const cliEl = document.getElementById("cv-cli-cmd");
    if (cliEl) cliEl.textContent = `python -B -m src.memoryos.carbon_capsule verify ${runDoc.op_id}.jproof.json`;
    if (autoVerify) {
      await runZeroTrustVerifier();
    }
  } catch (err) {
    detailEl.innerHTML = `<div style="color:var(--red); font-size:12px;">Error inspecting capsule: ${escapeHtml(String(err))}</div>`;
  }
}

async function dispatchVaultCapsule() {
  const inp = document.getElementById("cv-dispatch-input");
  const stEl = document.getElementById("cv-dispatch-status");
  const objective = String(inp?.value || "").trim();
  if (!objective) {
    showToast("Enter an objective to seal & dispatch");
    return;
  }
  const target = document.getElementById("target-selector")?.value || "auto:d3";
  const require_gate = Boolean(document.getElementById("cv-req-gate")?.checked);
  const prefer_local = Boolean(document.getElementById("cv-prefer-local")?.checked);
  const execute_model = Boolean(document.getElementById("cv-exec-model")?.checked);

  if (stEl) {
    stEl.style.display = "block";
    stEl.textContent = "Sealing input, Frank-v1 weights SHA-256 & deterministic plan into ImmutableLedger...";
  }
  try {
    const res = await fetch("/api/capsules/dispatch", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ objective, target, require_gate, prefer_local, execute_model }),
    });
    const d = await res.json();
    if (!res.ok || !d.ok) {
      if (stEl) stEl.textContent = d.error || "Dispatch failed";
      showToast(d.error || "Dispatch failed", "err");
      return;
    }
    if (inp) inp.value = "";
    if (d.paused) {
      if (stEl) {
        stEl.textContent = `PAUSED [${d.status}] · op_id=${d.op_id} ${d.gate_id ? "· gate=" + d.gate_id : ""} · Merkle=${String(d.merkle_root || "").slice(0, 16)}...`;
      }
      showToast(`Capsule ${d.op_id} paused (${d.status})`);
    } else {
      if (stEl) {
        stEl.textContent = `SEALED [COMPLETE] · op_id=${d.op_id} -> ${d.executed_target} (${formatLedgerLatency(d.latency_ms)}) · Merkle=${String(d.merkle_root || "").slice(0, 16)}...`;
      }
      showToast(`Capsule ${d.op_id} sealed & verified`, "recv");
    }
    await loadCarbonVault();
    await selectVaultCapsule(d.op_id, true);
  } catch (err) {
    if (stEl) stEl.textContent = `Error: ${err.message || err}`;
  }
}

async function decideVaultGate(opId, decision, autoResume = true) {
  const noteEl = document.getElementById(`gate-note-${opId}`);
  const reason = String(noteEl?.value || "").trim();
  const execute_model = Boolean(document.getElementById("cv-exec-model")?.checked);
  try {
    const res = await fetch("/api/capsules/gate/decide", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ op_id: opId, decision, reason, auto_resume: autoResume, execute_model }),
    });
    const d = await res.json();
    if (!res.ok || !d.ok) {
      showToast(d.error || "Ledger gate decision failed", "err");
      return;
    }
    showToast(`Gate ${decision} recorded in SHA-256 ledger (${opId})`, decision === "APPROVED" ? "recv" : "");
    await loadCarbonVault();
    await selectVaultCapsule(opId, true);
  } catch (err) {
    showToast(err.message || "Gate request failed", "err");
  }
}

async function toggleVaultDrain() {
  const curDraining = Boolean(currentVaultStatus?.drain?.draining);
  try {
    const res = await fetch("/api/capsules/drain", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        draining: !curDraining,
        reason: !curDraining ? "Operator graceful node drain via Carbon Vault" : "Drain lifted by operator",
      }),
    });
    const d = await res.json();
    if (!res.ok || !d.ok) {
      showToast(d.error || "Could not toggle drain mode", "err");
      return;
    }
    showToast(d.draining ? "Node Drain ACTIVE — new capsules checkpoint safely" : "Drain lifted — node accepting live execution");
    await loadCarbonVault();
  } catch (_) {
    showToast("Drain toggle failed", "err");
  }
}

async function resumeSingleCapsule(opId) {
  const execute_model = Boolean(document.getElementById("cv-exec-model")?.checked);
  try {
    const res = await fetch("/api/capsules/resume", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ op_id: opId, execute_model }),
    });
    const d = await res.json();
    if (!res.ok || !d.ok) {
      showToast(d.error || "Resume blocked by ledger/drain guard", "err");
      return;
    }
    showToast(`Resumed & sealed ${opId}`, "recv");
    await loadCarbonVault();
    await selectVaultCapsule(opId, true);
  } catch (_) {
    showToast("Resume request failed", "err");
  }
}

async function resumeVaultDrained() {
  const execute_model = Boolean(document.getElementById("cv-exec-model")?.checked);
  try {
    const res = await fetch("/api/capsules/resume", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ resume_all_drained: true, execute_model }),
    });
    const d = await res.json();
    if (!res.ok || !d.ok) {
      showToast(d.error || "Cannot resume while node is draining", "err");
      return;
    }
    showToast(`Resumed ${Number(d.resumed_count || 0)} checkpointed run(s)`, "recv");
    await loadCarbonVault();
  } catch (_) {
    showToast("Batch resume failed", "err");
  }
}

function handleVaultFileUpload(files) {
  if (!files || !files.length) return;
  const reader = new FileReader();
  reader.onload = () => {
    const txt = String(reader.result || "");
    const ed = document.getElementById("cv-verifier-json");
    if (ed) ed.value = txt;
    try {
      lastCleanCapsuleObj = JSON.parse(txt);
    } catch (_) {}
    runZeroTrustVerifier();
  };
  reader.readAsText(files[0]);
}

async function runZeroTrustVerifier() {
  const ed = document.getElementById("cv-verifier-json");
  const repEl = document.getElementById("cv-verifier-report");
  const pillEl = document.getElementById("cv-verdict-pill");
  if (!ed || !repEl) return;
  const raw = ed.value.trim();
  if (!raw) {
    showToast("Paste or load a .jproof.json capsule first");
    return;
  }
  let parsed = null;
  try {
    parsed = JSON.parse(raw);
  } catch (err) {
    if (pillEl) {
      pillEl.textContent = "INVALID JSON";
      pillEl.style.borderColor = "var(--red)";
    }
    repEl.innerHTML = `<div class="cv-check-row cv-check-fail"><span>JSON Parse Error</span><span>${escapeHtml(String(err.message || err))}</span></div>`;
    return;
  }

  try {
    const res = await fetch("/api/capsules/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ capsule: parsed, check_local_ledger: false }),
    });
    const d = await res.json();
    const ok = Boolean(d.valid);
    if (pillEl) {
      pillEl.textContent = ok
        ? `VERIFIED · ${Number(d.verification_ms || 0).toFixed(2)} ms`
        : "TAMPERED / INVALID";
      pillEl.style.borderColor = ok ? "var(--border-accent)" : "var(--red)";
      pillEl.style.color = ok ? "var(--text)" : "var(--red)";
    }

    const checks = d.checks || {};
    const rowsHtml = Object.entries(checks).map(([k, info]) => {
      const passed = Boolean(info?.passed);
      return `
        <div class="cv-check-row ${passed ? "cv-check-pass" : "cv-check-fail"}">
          <div>
            <strong>[${passed ? "PASS" : "FAIL"}] ${escapeHtml(k)}</strong>
            <div style="color:${passed ? "var(--muted)" : "var(--red)"}; font-size:10.5px; margin-top:2px;">${escapeHtml(info?.detail || "")}</div>
          </div>
        </div>
      `;
    });

    const rep = d.replay || {};
    if (rep.param_count) {
      rowsHtml.push(`
        <div style="padding:8px 10px; border-radius:7px; border:1px solid var(--border); background:var(--code-bg); font-family:var(--font-mono); font-size:10.5px; color:var(--text-soft);">
          <div><b style="color:var(--text);">Neural Replay (${Number(rep.param_count)} FP64 params):</b> Recorded <code>${escapeHtml(String(rep.recorded_frank_intent || ""))}</code> (${escapeHtml(String(rep.recorded_confidence ?? ""))}) == Re-derived <code>${escapeHtml(String(rep.replayed_frank_intent || ""))}</code> (${escapeHtml(String(rep.replayed_confidence ?? ""))}) · Δprob=${Number(rep.max_prob_delta || 0).toFixed(6)}</div>
          <div style="margin-top:3px;">Route: <code>${escapeHtml(String(rep.recorded_primary_target || ""))}</code> == Replayed <code>${escapeHtml(String(rep.replayed_primary_target || ""))}</code> · Guard: <code>${escapeHtml(String(rep.replayed_hardware_guard || ""))}</code></div>
        </div>
      `);
    }
    repEl.innerHTML = rowsHtml.join("");
  } catch (err) {
    repEl.innerHTML = `<div class="cv-check-row cv-check-fail"><span>Verifier Error</span><span>${escapeHtml(String(err))}</span></div>`;
  }
}

function simulateCapsuleTamper(kind) {
  const ed = document.getElementById("cv-verifier-json");
  if (!ed || !ed.value.trim()) {
    showToast("Select a sealed capsule on the left first");
    return;
  }
  try {
    const cap = JSON.parse(ed.value);
    if (!lastCleanCapsuleObj) {
      lastCleanCapsuleObj = JSON.parse(ed.value);
    }
    const chks = Array.isArray(cap.checkpoints) ? cap.checkpoints : [];
    if (kind === "route" && chks[1]?.payload) {
      chks[1].payload.primary_target = "ollama:rogue-backdoor:7b";
      showToast("Injected rogue route into SEALED_PLAN — running Zero-Trust Verifier...", "err");
    } else if (kind === "output") {
      const outChk = chks.find((c) => c.stage === "SEALED_OUTPUT");
      if (outChk?.payload) {
        outChk.payload.output_preview = "[DOCTORED OUTPUT] " + String(outChk.payload.output_preview || "");
        showToast("Mutated SEALED_OUTPUT text — running Zero-Trust Verifier...", "err");
      } else if (chks[0]?.payload) {
        chks[0].payload.objective = String(chks[0].payload.objective || "") + " [tampered]";
        showToast("Mutated SEALED_INPUT objective — running Zero-Trust Verifier...", "err");
      }
    } else if (kind === "gate") {
      cap.require_gate = true;
      if (chks[0]?.payload) chks[0].payload.require_gate = true;
      cap.checkpoints = chks.filter((c) => c.stage !== "LEDGER_GATE_APPROVED");
      if (!cap.checkpoints.some((c) => c.stage === "SEALED_OUTPUT")) {
        cap.checkpoints.push({
          step_index: cap.checkpoints.length,
          checkpoint_id: "chk-forged00",
          stage: "SEALED_OUTPUT",
          created_at: new Date().toISOString(),
          prev_checkpoint_hash: cap.checkpoints[cap.checkpoints.length - 1]?.checkpoint_hash || "",
          checkpoint_hash: "0".repeat(64),
          merkle_proof: [],
          ledger_anchor: { seq: 999999, event_id: "evt-forged", previous_hash: "0".repeat(64), payload: {}, event_hash: "0".repeat(64) },
          payload: { executed: true, output_preview: "Unauthorized execution", output_sha256: "0".repeat(64), status: "COMPLETE" },
        });
      }
      cap.checkpoints.forEach((c, idx) => { c.step_index = idx; });
      cap.checkpoint_count = cap.checkpoints.length;
      showToast("Simulated unauthorized gate bypass — running Zero-Trust Verifier...", "err");
    }
    ed.value = JSON.stringify(cap, null, 2);
    runZeroTrustVerifier();
  } catch (_) {
    showToast("Invalid JSON in editor", "err");
  }
}

function restoreCleanCapsule() {
  if (!lastCleanCapsuleObj) {
    showToast("No clean capsule snapshot stored yet");
    return;
  }
  const ed = document.getElementById("cv-verifier-json");
  if (ed) {
    ed.value = JSON.stringify(lastCleanCapsuleObj, null, 2);
    showToast("Restored untampered Proof Capsule", "recv");
    runZeroTrustVerifier();
  }
}

let currentTrustReceiptObj = null;
let currentTrustMarkdownStr = "";

async function loadTrustReceipts() {
  try {
    const res = await fetch("/api/trust-receipts");
    if (!res.ok) return;
    const d = await res.json();
    const kpiEl = document.getElementById("tr-kpi-pill");
    if (kpiEl) {
      kpiEl.textContent = `${Number(d.total_receipts || 0)} receipts · ${Number(d.verified_pass_count || 0)} verified · $0.00`;
    }
    const tbody = document.getElementById("tr-receipts-body");
    if (!tbody) return;
    const rows = Array.isArray(d.recent_receipts) ? d.recent_receipts : [];
    if (!rows.length) {
      tbody.innerHTML = `<tr><td colspan="5" style="color:var(--muted);">No Trust Receipts minted yet.</td></tr>`;
      return;
    }
    tbody.innerHTML = rows.map((r) => {
      const rid = String(r.receipt_id || "");
      const grade = String(r.trust_grade || "DIAGNOSTIC_ONLY");
      const stCls = grade === "FAILED_GATE" ? "status-failed" : (grade === "VERIFIED_PASS" ? "status-complete" : "status-approval");
      return `
        <tr class="ledger-row" onclick="selectTrustReceipt('${escapeHtml(rid)}')">
          <td style="font-family:var(--font-mono); font-size:11px;">${escapeHtml(rid)}</td>
          <td>${escapeHtml(String(r.subject_title || "").slice(0, 34))}</td>
          <td><span class="status-pill ${stCls}">${escapeHtml(grade)}</span></td>
          <td style="font-family:var(--font-mono); font-size:11px;">${escapeHtml(String(r.review_verdict || ""))}</td>
          <td>
            <button class="btn-mini" style="padding:2px 7px;" onclick="event.stopPropagation(); window.open('/api/trust-receipts/${encodeURIComponent(rid)}?download=1', '_blank', 'noopener')">.jtrust</button>
          </td>
        </tr>
      `;
    }).join("");
  } catch (_) {}
}

async function selectTrustReceipt(receiptId) {
  if (!receiptId) return;
  try {
    const res = await fetch(`/api/trust-receipts/${encodeURIComponent(receiptId)}?format=markdown`);
    if (!res.ok) return;
    const d = await res.json();
    currentTrustReceiptObj = d.receipt || null;
    currentTrustMarkdownStr = String(d.markdown || "");
    const prevEl = document.getElementById("tr-markdown-preview");
    if (prevEl) prevEl.value = currentTrustMarkdownStr;
    await verifyCurrentTrustReceipt(true);
  } catch (_) {}
}

async function mintTrustReceiptFromCapsule(opId) {
  if (!opId) return;
  try {
    const res = await fetch("/api/trust-receipts/from-capsule", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ op_id: opId }),
    });
    const d = await res.json();
    if (!res.ok || !d.ok) {
      showToast(d.error || "Could not mint Trust Receipt", "err");
      return;
    }
    currentTrustReceiptObj = d.receipt;
    currentTrustMarkdownStr = String(d.markdown || "");
    const prevEl = document.getElementById("tr-markdown-preview");
    if (prevEl) prevEl.value = currentTrustMarkdownStr;
    showToast(`Minted Glass Box Trust Receipt ${d.receipt?.receipt_id || ""}`, "recv");
    await loadTrustReceipts();
    await verifyCurrentTrustReceipt(true);
  } catch (err) {
    showToast(err.message || "Receipt mint error", "err");
  }
}

async function dispatchFrankIssueFix() {
  const refInput = document.getElementById("if-issue-ref");
  const bodyInput = document.getElementById("if-issue-body");
  const cmdInput = document.getElementById("if-test-cmd");
  const execCb = document.getElementById("if-exec-model");
  const stEl = document.getElementById("if-dispatch-status");
  const btn = document.getElementById("btn-if-dispatch");

  const rawRef = String(refInput?.value || "").trim();
  const rawBody = String(bodyInput?.value || "").trim();
  const testCmd = String(cmdInput?.value || "").trim();
  if (!rawRef && !rawBody) {
    showToast("Enter a GitHub issue (owner/repo#num) or local issue title");
    return;
  }

  const isGhRef = rawRef.startsWith("https://github.com/") || /^[^/\s]+\/[^#\s]+#\d+$/.test(rawRef);
  const payload = {
    issue_ref: isGhRef ? rawRef : "",
    issue_title: isGhRef ? "" : rawRef,
    issue_body: rawBody,
    test_command: testCmd || null,
    primary_target: document.getElementById("target-selector")?.value || "auto:d3",
    execute_model: Boolean(execCb?.checked),
  };

  if (btn) btn.disabled = true;
  if (stEl) {
    stEl.style.display = "block";
    stEl.textContent = "Creating isolated git worktree, running allowlisted test gate & adversarial review...";
  }
  try {
    const res = await fetch("/api/issues/fix", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const d = await res.json();
    if (!res.ok) {
      if (stEl) stEl.textContent = d.error || "Issue fixer failed";
      showToast(d.error || "Issue fixer failed", "err");
      return;
    }
    currentTrustReceiptObj = d.trust_receipt || null;
    currentTrustMarkdownStr = String(d.trust_receipt_markdown || "");
    const prevEl = document.getElementById("tr-markdown-preview");
    if (prevEl) prevEl.value = currentTrustMarkdownStr;
    const rec = d.trust_receipt || {};
    if (stEl) {
      stEl.textContent = `[${rec.trust_posture?.trust_grade || "DONE"}] Receipt ${rec.receipt_id || ""} · Worktree cleanly removed=${Boolean(d.worktree_clean_restored)} · Review=${d.consensus_review?.verdict || "?"} (${d.consensus_review?.confidence ?? 0}%) · ${formatLedgerLatency(d.latency_ms)}`;
    }
    showToast(`Sealed Trust Receipt ${rec.receipt_id || ""}`, d.ok ? "recv" : "err");
    await loadCarbonVault();
    await verifyCurrentTrustReceipt(true);
  } catch (err) {
    if (stEl) stEl.textContent = `Error: ${err.message || err}`;
  } finally {
    if (btn) btn.disabled = false;
  }
}

function copyCurrentTrustMarkdown() {
  const prevEl = document.getElementById("tr-markdown-preview");
  const txt = String(prevEl?.value || currentTrustMarkdownStr || "").trim();
  if (!txt) {
    showToast("Select or mint a Trust Receipt first");
    return;
  }
  copyToClipboard(txt);
}

function downloadCurrentTrustReceipt() {
  const rid = currentTrustReceiptObj?.receipt_id;
  if (!rid) {
    showToast("Select or mint a Trust Receipt first");
    return;
  }
  window.open(`/api/trust-receipts/${encodeURIComponent(rid)}?download=1`, "_blank", "noopener");
}

async function verifyCurrentTrustReceipt(silent = false) {
  const pill = document.getElementById("tr-verify-pill");
  if (!currentTrustReceiptObj) {
    if (!silent) showToast("Select or mint a Trust Receipt first");
    return;
  }
  try {
    const res = await fetch("/api/trust-receipts/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ receipt: currentTrustReceiptObj, check_local_ledger: true }),
    });
    const d = await res.json();
    const ok = Boolean(d.valid);
    if (pill) {
      pill.textContent = ok
        ? `SHA-256 VERIFIED · ${Number(d.verification_ms || 0).toFixed(2)} ms`
        : "TAMPERED / INVALID";
      pill.style.borderColor = ok ? "var(--border-accent)" : "var(--red)";
      pill.style.color = ok ? "var(--text)" : "var(--red)";
    }
    if (!silent) {
      showToast(ok ? `Receipt ${d.receipt_id} cryptographically verified!` : "Receipt verification FAILED", ok ? "recv" : "err");
    }
  } catch (_) {}
}

async function resolveThreadLedgerGate(opId, decision, btnEl) {
  const card = btnEl?.closest(".thread-gate-card");
  const msgEl = btnEl?.closest(".msg");
  const noteInput = card?.querySelector('[data-role="gate-note"]');
  const reason = String(noteInput?.value || "").trim();
  if (btnEl) btnEl.disabled = true;
  try {
    const res = await fetch("/api/capsules/gate/decide", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        op_id: opId,
        decision,
        reason,
        auto_resume: decision === "APPROVED",
        execute_model: true,
        persist_session_turn: true,
      }),
    });
    const d = await res.json();
    if (!res.ok || !d.ok) {
      showToast(d.error || "Ledger gate action failed", "err");
      if (btnEl) btnEl.disabled = false;
      return;
    }
    const metaEl = msgEl?.querySelector('[data-role="meta"]');
    const contentEl = msgEl?.querySelector('[data-role="content"]');
    const proofBtn = msgEl?.querySelector('[data-role="proof"]');
    const copyBtn = msgEl?.querySelector('[data-role="copy"]');
    if (decision === "REJECTED") {
      if (metaEl) metaEl.textContent = `LEDGER GATE REJECTED · ${opId}`;
      if (contentEl) {
        contentEl.innerHTML = `<div style="font-family:var(--font-mono); font-size:12px; color:var(--muted);">Execution aborted through ImmutableLedger (${escapeHtml(d.gate_id || "")}). Merkle: ${escapeHtml(String(d.merkle_root || "").slice(0, 16))}...</div>`;
      }
      if (proofBtn) {
        proofBtn.style.display = "inline-block";
        proofBtn.onclick = () => inspectCapsuleInVault(opId);
      }
      return;
    }
    if (d.resumed) {
      if (metaEl) metaEl.textContent = `${d.model_used || d.executed_target} · ${formatLatencyMs(d.latency_ms)} · GATE SEALED`;
      if (contentEl) contentEl.innerHTML = renderMarkdown(d.content || "(Completed)");
      if (copyBtn) {
        copyBtn.style.display = "inline-block";
        copyBtn.onclick = () => copyToClipboard(d.content || "");
      }
      if (proofBtn) {
        proofBtn.style.display = "inline-block";
        proofBtn.onclick = () => inspectCapsuleInVault(opId);
      }
      if (d.session_id) {
        activeSessionId = d.session_id;
        try { localStorage.setItem("jupiter_studio_active_session", activeSessionId); } catch (_) {}
        loadSessions();
      }
      notifyMessageEvent("recv", d.model_used || "Ledger Gate", formatLatencyMs(d.latency_ms));
    } else {
      showToast(d.note || "Approved in ledger");
    }
  } catch (err) {
    showToast(err.message || "Gate error", "err");
    if (btnEl) btnEl.disabled = false;
  }
}

function toggleDualArena() {
  dualArenaMode = !dualArenaMode;
  const btn = document.getElementById("btn-arena");
  if (btn) btn.classList.toggle("arena-active", dualArenaMode);
  showToast(dualArenaMode ? "Dual Arena armed" : "Single-stream mode");
}

function setRunningState(running) {
  const sendBtn = document.getElementById("btn-send");
  const stopBtn = document.getElementById("btn-stop");
  const st = document.getElementById("stream-status");
  if (sendBtn) sendBtn.disabled = running;
  if (stopBtn) stopBtn.style.display = running ? "inline-flex" : "none";
  if (st) st.textContent = running ? "Streaming..." : "Idle";
}

function stopGeneration() {
  if (currentAbortController) {
    currentAbortController.abort();
    currentAbortController = null;
  }
  setRunningState(false);
}

function parseSseBlock(block) {
  const lines = String(block || "").split("\n");
  let evType = "message";
  const dataLines = [];
  for (const line of lines) {
    if (line.startsWith("event:")) evType = line.slice(6).trim();
    else if (line.startsWith("data:")) dataLines.push(line.slice(5).trim());
  }
  if (!dataLines.length) return null;
  try {
    return { evType, parsed: JSON.parse(dataLines.join("\n")) };
  } catch (_) {
    return null;
  }
}

function pickArenaChallenger(primary) {
  const sel = document.getElementById("target-selector");
  if (!sel) return primary;
  const enabled = Array.from(sel.options)
    .filter((o) => o.value && !o.disabled && o.value !== primary && o.value !== "auto:d3")
    .map((o) => o.value);
  const preferred = enabled.find((v) => v !== "studio:frank");
  return preferred || enabled[0] || primary;
}

async function sendPromptSingle() {
  const input = document.getElementById("prompt-input");
  const text = (input?.value || "").trim();
  if (!text && !currentAttachedImage && !uploadedFiles.length && !selectedFiles.length) return;

  const target = document.getElementById("target-selector")?.value || "auto:d3";
  const filesToUpload = uploadedFiles.slice();
  const wsToSend = selectedFiles.slice();
  const imgData = currentAttachedImage;

  let extraHtml = "";
  if (isSafeImageDataUri(imgData)) {
    extraHtml += `<img src="${imgData}" alt="Attached" style="max-width:220px; max-height:140px; border-radius:8px; margin-top:6px; border:1px solid var(--border);" />`;
  }
  const pillParts = [];
  for (const f of filesToUpload) pillParts.push(`file:${f.name}`);
  for (const p of wsToSend) pillParts.push(`ws:${p}`);
  if (isSafeImageDataUri(imgData)) pillParts.push("img:attached_image");
  if (pillParts.length) {
    extraHtml += renderSentFilePillsFromMeta(pillParts.join("|"));
  }

  appendUserMessageEl(text || "(Attached context)", extraHtml);
  notifyMessageEvent("send", target);
  if (text) updateFrankTelemetry(text);
  if (input) { input.value = ""; input.style.height = "auto"; }
  clearAllAttachments();

  const aMsg = appendAssistantMessageEl(`${target} · connecting...`, "meta-cloud");
  const metaEl = aMsg.querySelector('[data-role="meta"]');
  const rBox = aMsg.querySelector('[data-role="reasoning-box"]');
  const rBody = aMsg.querySelector('[data-role="reasoning-content"]');
  const contentEl = aMsg.querySelector('[data-role="content"]');
  const copyBtn = aMsg.querySelector('[data-role="copy"]');
  const proofBtn = aMsg.querySelector('[data-role="proof"]');

  setRunningState(true);
  currentAbortController = new AbortController();
  let acc = "";
  let accReasoning = "";
  let modelLabel = target;
  let gatedPaused = false;
  const t0 = performance.now();

  try {
    const res = await fetch("/api/chat/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      signal: currentAbortController.signal,
      body: JSON.stringify({
        prompt: text,
        target,
        session_id: activeSessionId,
        history: chatHistory.slice(-8),
        image_base64: imgData,
        workspace_files: wsToSend,
        uploaded_files: filesToUpload,
        require_gate: Boolean(ledgerGateMode),
      }),
    });
    if (!res.ok || !res.body) throw new Error(`HTTP ${res.status}`);

    const reader = res.body.getReader();
    const dec = new TextDecoder("utf-8");
    let buf = "";
    let doneFlag = false;

    const handlePart = (part) => {
      if (!part.trim()) return;
      const evt = parseSseBlock(part);
      if (!evt) return;
      const { evType: ev, parsed: p } = evt;
      if (ev === "ops_plan") {
        const planLine = `[Control Plane ${p.op_id || ""}] intent=${p.intent || "?"} -> resource=${p.primary_target || "?"} (${p.hardware_guard || "nominal"})\n`;
        accReasoning += planLine;
        if (rBox && rBody) {
          rBox.style.display = "block";
          rBody.textContent = accReasoning;
        }
      } else if (ev === "ledger_gate") {
        gatedPaused = true;
        const gOp = String(p.op_id || "");
        const gId = String(p.gate_id || "GATE");
        const gPlan = p.plan || {};
        metaEl.className = "meta-tag meta-auto";
        metaEl.textContent = `AWAITING LEDGER GATE · ${gId}`;
        contentEl.style.color = "";
        contentEl.innerHTML = `
          <div class="thread-gate-card">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; font-family:var(--font-mono); font-size:11px;">
              <strong>SEALED CHECKPOINT HALT · ${escapeHtml(gOp)}</strong>
              <span class="branch-pill">Merkle: ${escapeHtml(String(p.merkle_root || "").slice(0, 14))}...</span>
            </div>
            <div style="font-size:12px; color:var(--text-soft);">
              Frank-v1 routed <code>${escapeHtml(String(gPlan.intent || "auto"))}</code> -&gt; <code>${escapeHtml(String(gPlan.primary_target || target))}</code> (${escapeHtml(String(gPlan.hardware_guard || "nominal"))}). Execution is cryptographically blocked until signed into <code>ImmutableLedger</code>.
            </div>
            <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center;">
              <input class="ws-input" data-role="gate-note" type="text" placeholder="Optional ledger approval note..." style="flex:1; min-width:170px; height:28px;" />
              <button class="btn-send" style="height:28px; padding:0 10px;" onclick="resolveThreadLedgerGate('${escapeHtml(gOp)}', 'APPROVED', this)">Approve in Ledger &amp; Execute</button>
              <button class="btn-mini" onclick="resolveThreadLedgerGate('${escapeHtml(gOp)}', 'REJECTED', this)">Reject</button>
              <button class="btn-mini" onclick="inspectCapsuleInVault('${escapeHtml(gOp)}')">Inspect Proof</button>
            </div>
          </div>
        `;
      } else if (ev === "start") {
        modelLabel = p.model_used || target;
        metaEl.textContent = `${modelLabel} [${p.provider || "LIVE"}]`;
        metaEl.className = `meta-tag ${p.is_local ? "meta-local" : "meta-cloud"}`;
      } else if (ev === "reasoning") {
        accReasoning += p.delta || "";
        if (rBox && rBody) {
          rBox.style.display = "block";
          rBody.textContent = accReasoning;
        }
      } else if (ev === "delta") {
        quantumPulse = 0.85;
        acc += p.delta || "";
        contentEl.style.color = "";
        contentEl.innerHTML = renderMarkdown(acc);
      } else if (ev === "done") {
        if (p.paused || gatedPaused) {
          if (proofBtn && p.op_id) {
            proofBtn.style.display = "inline-block";
            proofBtn.onclick = () => inspectCapsuleInVault(p.op_id);
          }
          showToast(`Paused at Ledger Gate (${p.gate_id || p.op_id})`);
          doneFlag = true;
          return;
        }
        const ms = Math.round(p.latency_ms || (performance.now() - t0));
        const finalModel = p.model_used || modelLabel;
        metaEl.textContent = `${finalModel} · ${formatLatencyMs(ms)}`;
        contentEl.style.color = "";
        contentEl.innerHTML = renderMarkdown(acc || "(No response text)");
        if (copyBtn) {
          copyBtn.style.display = "inline-block";
          copyBtn.onclick = () => copyToClipboard(acc);
        }
        if (proofBtn && p.op_id && p.capsule_sealed) {
          proofBtn.style.display = "inline-block";
          proofBtn.onclick = () => inspectCapsuleInVault(p.op_id);
        }
        chatHistory.push({ role: "user", content: text });
        chatHistory.push({ role: "assistant", content: acc });
        if (p.session_id) {
          activeSessionId = p.session_id;
          try { localStorage.setItem("jupiter_studio_active_session", activeSessionId); } catch (_) {}
          loadSessions();
        }
        notifyMessageEvent("recv", finalModel, formatLatencyMs(ms));
        doneFlag = true;
      } else if (ev === "error") {
        metaEl.className = "meta-tag meta-error";
        metaEl.textContent = "ERROR";
        contentEl.innerHTML = `<span style="color:var(--red); font-family:var(--font-mono);">${escapeHtml(p.error || "Unknown error")}</span>`;
        if (p.session_id) {
          activeSessionId = p.session_id;
          try { localStorage.setItem("jupiter_studio_active_session", activeSessionId); } catch (_) {}
          loadSessions();
        }
        notifyMessageEvent("err", "Message error", p.error || "Request failed");
        loadModels(false);
        doneFlag = true;
      }
    };

    while (!doneFlag) {
      const { done, value } = await reader.read();
      if (done) { buf += dec.decode(); break; }
      buf += dec.decode(value, { stream: true }).replace(/\r\n/g, "\n");
      const parts = buf.split("\n\n");
      buf = parts.pop();
      for (const part of parts) {
        handlePart(part);
        if (doneFlag) break;
      }
      scrollThreadBottom();
    }
    if (!doneFlag && buf.trim()) handlePart(buf);
    try { await reader.cancel(); } catch (_) {}
  } catch (e) {
    if (e && e.name === "AbortError") {
      metaEl.textContent += " (Stopped)";
    } else {
      metaEl.className = "meta-tag meta-error";
      metaEl.textContent = "CALL FAILED";
      contentEl.innerHTML = `<span style="color:var(--red); font-family:var(--font-mono);">${escapeHtml(e ? e.message : "Unknown error")}</span>`;
    }
  } finally {
    setRunningState(false);
    currentAbortController = null;
  }
}

async function sendPromptArena() {
  const input = document.getElementById("prompt-input");
  const text = (input?.value || "").trim();
  if (!text && !currentAttachedImage && !uploadedFiles.length && !selectedFiles.length) return;

  const primaryTarget = document.getElementById("target-selector")?.value || "auto:d3";
  const challengerTarget = pickArenaChallenger(primaryTarget);
  const filesToUpload = uploadedFiles.slice();
  const wsToSend = selectedFiles.slice();
  const imgData = currentAttachedImage;

  const arenaPills = [];
  for (const f of filesToUpload) arenaPills.push(`file:${f.name}`);
  for (const p of wsToSend) arenaPills.push(`ws:${p}`);
  if (isSafeImageDataUri(imgData)) arenaPills.push("img:attached_image");
  appendUserMessageEl(`[DUAL ARENA] ${text}`, renderSentFilePillsFromMeta(arenaPills.join("|")));
  notifyMessageEvent("send", primaryTarget + " vs " + challengerTarget);
  if (text) updateFrankTelemetry(text);
  if (input) { input.value = ""; input.style.height = "auto"; }
  clearAllAttachments();

  dismissEmptyState();
  const inner = document.getElementById("thread-inner");
  const aMsg = document.createElement("div");
  aMsg.className = "msg assistant";
  aMsg.innerHTML = `
    <div class="meta-tag meta-auto" style="margin-bottom:6px;">DUAL ARENA SPLIT STREAM</div>
    <div class="arena-grid">
      <div class="arena-col" data-side="left">
        <span class="meta-tag meta-auto" data-role="meta">${escapeHtml(primaryTarget)} [Streaming...]</span>
        <details class="reasoning-box" data-role="reasoning-box" style="display:none;"><summary>Reasoning Trace</summary><div class="reasoning-content" data-role="reasoning-content"></div></details>
        <div class="md-body" data-role="content" style="color:var(--muted);">Waiting for stream...</div>
        <button class="arena-keep-btn" data-role="keep" style="display:none;">✓ Keep Left Reply</button>
      </div>
      <div class="arena-col" data-side="right">
        <span class="meta-tag meta-cloud" data-role="meta">${escapeHtml(challengerTarget)} [Streaming...]</span>
        <details class="reasoning-box" data-role="reasoning-box" style="display:none;"><summary>Reasoning Trace</summary><div class="reasoning-content" data-role="reasoning-content"></div></details>
        <div class="md-body" data-role="content" style="color:var(--muted);">Waiting for challenger...</div>
        <button class="arena-keep-btn" data-role="keep" style="display:none;">✓ Keep Right Reply</button>
      </div>
    </div>
  `;
  inner.appendChild(aMsg);
  scrollThreadBottom();

  setRunningState(true);
  currentAbortController = new AbortController();

  async function runColumn(colEl, targetModel) {
    const metaEl = colEl.querySelector('[data-role="meta"]');
    const rBox = colEl.querySelector('[data-role="reasoning-box"]');
    const rBody = colEl.querySelector('[data-role="reasoning-content"]');
    const contentEl = colEl.querySelector('[data-role="content"]');
    const keepBtn = colEl.querySelector('[data-role="keep"]');
    let acc = "";
    let accReasoning = "";
    const t0 = performance.now();
    try {
      const res = await fetch("/api/chat/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        signal: currentAbortController.signal,
        body: JSON.stringify({
          prompt: text,
          target: targetModel,
          session_id: activeSessionId,
          history: chatHistory.slice(-6),
          image_base64: imgData,
          workspace_files: wsToSend,
          uploaded_files: filesToUpload,
        }),
      });
      if (!res.ok || !res.body) throw new Error(`HTTP ${res.status}`);
      const reader = res.body.getReader();
      const dec = new TextDecoder("utf-8");
      let buf = "";
      let doneFlag = false;

      const handlePart = (part) => {
        if (!part.trim()) return;
        const evt = parseSseBlock(part);
        if (!evt) return;
        const { evType: ev, parsed: p } = evt;
        if (ev === "ops_plan") {
        const planLine = `[Control Plane ${p.op_id || ""}] intent=${p.intent || "?"} -> resource=${p.primary_target || "?"} (${p.hardware_guard || "nominal"})\n`;
        accReasoning += planLine;
        if (rBox && rBody) {
          rBox.style.display = "block";
          rBody.textContent = accReasoning;
        }
      } else if (ev === "start") {
          metaEl.textContent = `${p.model_used || targetModel} [${p.provider || "LIVE"}]`;
        } else if (ev === "reasoning") {
          accReasoning += p.delta || "";
          if (rBox && rBody) { rBox.style.display = "block"; rBody.textContent = accReasoning; }
        } else if (ev === "delta") {
          quantumPulse = 0.85;
          acc += p.delta || "";
          contentEl.style.color = "";
          contentEl.innerHTML = renderMarkdown(acc);
        } else if (ev === "done") {
          const ms = Math.round(p.latency_ms || (performance.now() - t0));
          const winnerLabel = p.model_used || targetModel;
          metaEl.textContent = `${winnerLabel} (${formatLatencyMs(ms)})`;
          contentEl.style.color = "";
          contentEl.innerHTML = renderMarkdown(acc || "(No response text)");
          if (p.session_id) {
            activeSessionId = p.session_id;
            try { localStorage.setItem("jupiter_studio_active_session", activeSessionId); } catch (_) {}
          }
          notifyMessageEvent("recv", winnerLabel, formatLatencyMs(ms));
          keepBtn.style.display = "inline-block";
          keepBtn.onclick = () => {
            chatHistory.push({ role: "user", content: text });
            chatHistory.push({ role: "assistant", content: acc });
            aMsg.innerHTML = `<span class="meta-tag meta-local">✓ ARENA WINNER: ${escapeHtml(winnerLabel)} (${ms} ms)</span><div class="md-body">${renderMarkdown(acc)}</div>`;
          };
          doneFlag = true;
        } else if (ev === "error") {
          metaEl.className = "meta-tag meta-error";
          metaEl.textContent = "ERROR";
          contentEl.innerHTML = `<span style="color:var(--red); font-family:var(--font-mono);">${escapeHtml(p.error || "Unknown error")}</span>`;
          doneFlag = true;
        }
      };

      while (!doneFlag) {
        const { done, value } = await reader.read();
        if (done) { buf += dec.decode(); break; }
        buf += dec.decode(value, { stream: true }).replace(/\r\n/g, "\n");
        const parts = buf.split("\n\n");
        buf = parts.pop();
        for (const part of parts) {
          handlePart(part);
          if (doneFlag) break;
        }
        scrollThreadBottom();
      }
      if (!doneFlag && buf.trim()) handlePart(buf);
      try { await reader.cancel(); } catch (_) {}
    } catch (e) {
      if (e && e.name === "AbortError") metaEl.textContent += " (Stopped)";
      else {
        metaEl.className = "meta-tag meta-error";
        metaEl.textContent = "CALL FAILED";
        contentEl.innerHTML = `<span style="color:var(--red); font-family:var(--font-mono);">${escapeHtml(e ? e.message : "Unknown error")}</span>`;
      }
    }
  }

  try {
    await Promise.all([
      runColumn(aMsg.querySelector('[data-side="left"]'), primaryTarget),
      runColumn(aMsg.querySelector('[data-side="right"]'), challengerTarget),
    ]);
  } finally {
    setRunningState(false);
    currentAbortController = null;
    loadSessions();
  }
}

async function sendPrompt() {
  if (dualArenaMode) return sendPromptArena();
  return sendPromptSingle();
}

/* Drag and Drop on Composer */
(function initDragDrop() {
  const card = document.getElementById("composer-card");
  if (!card) return;
  card.addEventListener("dragover", (e) => { e.preventDefault(); card.classList.add("drag-over"); });
  card.addEventListener("dragleave", () => card.classList.remove("drag-over"));
  card.addEventListener("drop", (e) => {
    e.preventDefault();
    card.classList.remove("drag-over");
    if (e.dataTransfer && e.dataTransfer.files) addFilesFromList(e.dataTransfer.files);
  });
})();

window.addEventListener("DOMContentLoaded", () => {
  const savedTheme = localStorage.getItem("jupiter_studio_theme") || "dark";
  setStudioTheme(savedTheme);
  const savedSidebar = localStorage.getItem("jupiter_studio_sidebar_collapsed");
  const initialCollapsed = savedSidebar !== null ? savedSidebar === "1" : window.innerWidth <= 900;
  setSidebarCollapsed(initialCollapsed, false);
  initQuantumCanvas();
  loadModels();
  loadStatus();
  loadWorkspaceFiles();
  loadSessions();
  loadMemoryVault();
  loadFrankStatus();
  loadRecoveryBanner();
  renderConnectorSnippet("cursor");
  updateSpeculativeRadar();
  if (window.location.hash === "#ops" || window.location.hash === "#chat") switchStageView("ops");
  else if (window.location.hash === "#vault") switchStageView("vault");
  else if (window.location.hash === "#wayback") switchStageView("wayback");
  else if (window.location.hash === "#video") switchStageView("video");
  else switchStageView("control");
  setInterval(loadStatus, 15000);
});
</script>
</body>
</html>
"""
