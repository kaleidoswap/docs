#!/usr/bin/env python3
"""Render KaleidoSwap documentation diagrams to 2x Retina WebP using official SVG logos.

Usage:
    python3 scripts/render-overview-diagrams.py            # render all diagrams
    python3 scripts/render-overview-diagrams.py wallet ai  # render matching names
"""
import base64
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS = ROOT / "scripts" / "diagram-icons"
LOGOS_DIR = ROOT / "mintlify-docs" / "assets" / "logos"
OUT_DIR = ROOT / "mintlify-docs" / "assets" / "images" / "overview"

CHROME = next(
    (p for p in [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
    ] if p and pathlib.Path(p).exists()),
    None,
)
CWEBP = shutil.which("cwebp") or "/opt/homebrew/bin/cwebp"

LOGO_PATHS = {
    "ks_mark": LOGOS_DIR / "kaleidoswap-pictogram.svg",
    "ks_full": LOGOS_DIR / "kaleidoswap-full-logo-horizontal.svg",
    "btc": ICONS / "bitcoin.svg",
    "ln": ICONS / "lightning.svg",
    "rgb": ICONS / "rgb.svg",
    "spark": ICONS / "spark.svg",
    "arkade": ICONS / "arkade.svg",
    "liquid": ICONS / "liquid.svg",
}


def data_uri(path: pathlib.Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


U = {k: data_uri(v) for k, v in LOGO_PATHS.items()}

BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  width: 1200px; height: 580px;
  background: #080C15; color: #F8FAFC;
  font-family: -apple-system, BlinkMacSystemFont, "Inter", "SF Pro Display", "Segoe UI", sans-serif;
  overflow: hidden; position: relative;
}
.bg-grid {
  position: absolute; inset: 0;
  background-image: radial-gradient(circle at 1px 1px, rgba(148, 163, 184, 0.14) 1px, transparent 0);
  background-size: 28px 28px;
}
.glow-l {
  position: absolute; width: 520px; height: 520px; left: -80px; top: -120px;
  background: radial-gradient(circle, rgba(111, 50, 255, 0.22) 0%, transparent 68%);
}
.glow-r {
  position: absolute; width: 560px; height: 560px; right: -80px; bottom: -140px;
  background: radial-gradient(circle, rgba(7, 201, 131, 0.20) 0%, transparent 68%);
}
.glow-c {
  position: absolute; width: 460px; height: 460px; left: 50%; top: 50%;
  transform: translate(-50%, -50%);
  background: radial-gradient(circle, rgba(111, 50, 255, 0.18) 0%, rgba(7, 201, 131, 0.10) 45%, transparent 72%);
}
.canvas { position: relative; width: 1200px; height: 580px; z-index: 2; }
svg.wires { position: absolute; inset: 0; width: 1200px; height: 580px; z-index: 1; }
.node-card {
  display: flex; align-items: center; gap: 14px;
  background: rgba(15, 23, 42, 0.84);
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 16px; padding: 14px 18px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255,255,255,0.06);
}
.panel {
  position: absolute; top: 50%; transform: translateY(-50%);
  background: linear-gradient(180deg, rgba(20, 28, 48, 0.94) 0%, rgba(11, 16, 29, 0.96) 100%);
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 20px; padding: 24px;
  box-shadow: 0 20px 56px rgba(0, 0, 0, 0.52), inset 0 1px 0 rgba(255,255,255,0.07);
  z-index: 3;
}
.sub-card {
  margin-top: 11px; padding: 11px 14px; border-radius: 12px;
  background: rgba(255,255,255,0.04); border: 1px solid rgba(148,163,184,0.14);
}
.code-name { font-family: "SF Mono", "JetBrains Mono", Menlo, monospace; font-size: 13px; color: #34D399; font-weight: 600; }
.code-desc { font-size: 12px; color: #94A3B8; margin-top: 3px; }
.icon-box {
  width: 44px; height: 44px; border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.09);
  flex-shrink: 0; overflow: hidden;
}
.icon-box img { width: 28px; height: 28px; object-fit: contain; display: block; }
.icon-box.full-bleed img { width: 44px; height: 44px; border-radius: 11px; }
.icon-box.sm { width: 34px; height: 34px; border-radius: 9px; }
.icon-box.sm img { width: 22px; height: 22px; }
.icon-box.sm.full-bleed img { width: 34px; height: 34px; border-radius: 8px; }
.node-title { font-size: 16px; font-weight: 600; color: #F8FAFC; letter-spacing: -0.01em; }
.node-sub { font-size: 12.5px; color: #94A3B8; margin-top: 2px; }
.pill {
  display: inline-flex; align-items: center; white-space: nowrap;
  font-size: 11.5px; font-weight: 500;
  font-family: "SF Mono", "JetBrains Mono", Menlo, monospace;
  color: #CBD5E1; background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 999px; padding: 4px 10px;
}
.pill.green { color: #34D399; border-color: rgba(7, 201, 131, 0.35); background: rgba(7, 201, 131, 0.10); }
.pill.purple { color: #C4B5FD; border-color: rgba(111, 50, 255, 0.40); background: rgba(111, 50, 255, 0.12); }
.layers-5 {
  position: absolute; right: 56px; top: 50%; transform: translateY(-50%);
  width: 340px; display: flex; flex-direction: column; gap: 18px; z-index: 3;
}
.layers-5 .node-card { height: 68px; padding: 11px 16px; border-radius: 14px; }
.layers-5 .icon-box { width: 38px; height: 38px; border-radius: 10px; }
.layers-5 .icon-box img { width: 24px; height: 24px; }
.layers-5 .icon-box.full-bleed img { width: 38px; height: 38px; border-radius: 9px; }
"""

# 1. WALLET ENGINE ARCHITECTURE
WALLET_ENGINE_HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
.left-p {{ left: 56px; width: 230px; }}
.mid-p {{ left: 356px; width: 356px; border-color: rgba(7, 201, 131, 0.40); }}
.mid-head {{ display: flex; align-items: center; gap: 12px; margin-bottom: 6px; }}
.mid-head img {{ width: 32px; height: 32px; }}
</style></head><body>
<div class="bg-grid"></div><div class="glow-l"></div><div class="glow-r"></div>
<svg class="wires" viewBox="0 0 1200 580" fill="none">
  <defs>
    <linearGradient id="g1" x1="286" y1="0" x2="356" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#6F32FF" stop-opacity="0.75"/><stop offset="100%" stop-color="#07C983" stop-opacity="0.9"/>
    </linearGradient>
    <linearGradient id="g2" x1="712" y1="0" x2="804" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#07C983" stop-opacity="0.9"/><stop offset="100%" stop-color="#6F32FF" stop-opacity="0.6"/>
    </linearGradient>
  </defs>
  <path d="M 286 290 L 356 290" stroke="url(#g1)" stroke-width="2.2"/>
  <path d="M 712 250 C 760 250, 756 118, 804 118" stroke="url(#g2)" stroke-width="2"/>
  <path d="M 712 270 C 760 270, 756 204, 804 204" stroke="url(#g2)" stroke-width="2"/>
  <path d="M 712 290 L 804 290" stroke="url(#g2)" stroke-width="2"/>
  <path d="M 712 310 C 760 310, 756 376, 804 376" stroke="url(#g2)" stroke-width="2"/>
  <path d="M 712 330 C 760 330, 756 462, 804 462" stroke="url(#g2)" stroke-width="2"/>
  <circle cx="356" cy="290" r="4" fill="#07C983"/>
  <circle cx="804" cy="118" r="4" fill="#07C983"/>
  <circle cx="804" cy="204" r="4" fill="#07C983"/>
  <circle cx="804" cy="290" r="4" fill="#07C983"/>
  <circle cx="804" cy="376" r="4" fill="#6F32FF"/>
  <circle cx="804" cy="462" r="4" fill="#6F32FF"/>
</svg>
<div class="canvas">
  <div class="panel left-p">
    <div class="node-title" style="font-size:18px;margin-bottom:5px;">Host App</div>
    <div class="node-sub" style="margin-bottom:16px;">One UI across platforms</div>
    <div style="display:flex;flex-wrap:wrap;gap:7px;">
      <span class="pill green">Extension</span>
      <span class="pill purple">React Native</span>
      <span class="pill">Node.js</span>
    </div>
  </div>
  <div class="panel mid-p">
    <div class="mid-head">
      <img src="{U['ks_mark']}" alt="KaleidoSwap"/>
      <div>
        <div class="node-title" style="font-size:17px;">@kaleidoswap/wallet-engine</div>
        <div class="node-sub">Headless multi-protocol wallet core</div>
      </div>
    </div>
    <div class="sub-card">
      <div class="code-name">CrossProtocolRouter</div>
      <div class="code-desc">Ranks rails for any address, invoice, or BIP321 URI</div>
    </div>
    <div class="sub-card">
      <div class="code-name" style="color:#C4B5FD;">UnifiedReceive &amp; Manifest</div>
      <div class="code-desc">One QR for all layers · Lite / advanced disclosure</div>
    </div>
    <div class="sub-card">
      <div class="code-name">IProtocolAdapter Contract</div>
      <div class="code-desc">Pluggable native or WDK adapters + Swap SDK</div>
    </div>
  </div>
  <div class="layers-5">
    <div class="node-card"><div class="icon-box"><img src="{U['btc']}" alt="BTC"/></div><div><div class="node-title">Bitcoin L1</div><div class="node-sub">On-chain UTXOs &amp; PSBT</div></div></div>
    <div class="node-card"><div class="icon-box"><img src="{U['spark']}" alt="Spark"/></div><div><div class="node-title">Spark Adapter</div><div class="node-sub">Spark, Lightning &amp; Flashnet</div></div></div>
    <div class="node-card"><div class="icon-box full-bleed"><img src="{U['arkade']}" alt="Arkade"/></div><div><div class="node-title">Arkade Adapter</div><div class="node-sub">VTXOs, boarding &amp; Intents LN</div></div></div>
    <div class="node-card"><div class="icon-box"><img src="{U['liquid']}" alt="Liquid"/></div><div><div class="node-title">Liquid Adapter</div><div class="node-sub">L-BTC, USDt &amp; fundLiquidPset</div></div></div>
    <div class="node-card"><div class="icon-box"><img src="{U['rgb']}" alt="RGB"/></div><div><div class="node-title">RGB-L1 &amp; RLN</div><div class="node-sub">Tokens, collectibles &amp; HTLC locks</div></div></div>
  </div>
</div></body></html>"""

# 2. AI TOOLS ARCHITECTURE
AI_TOOLS_HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
.left-col {{ position: absolute; left: 56px; top: 50%; transform: translateY(-50%); width: 252px; display: flex; flex-direction: column; gap: 28px; z-index: 3; }}
.left-col .node-card {{ height: 84px; }}
.mid-p {{ left: 378px; width: 350px; border-color: rgba(111, 50, 255, 0.45); }}
.right-col {{ position: absolute; right: 56px; top: 50%; transform: translateY(-50%); width: 320px; display: flex; flex-direction: column; gap: 36px; z-index: 3; }}
.right-col .node-card {{ height: 96px; }}
.gate {{
  margin-top: 14px; padding: 10px 14px; border-radius: 10px;
  background: rgba(7, 201, 131, 0.12); border: 1px solid rgba(7, 201, 131, 0.38);
  font-size: 12.5px; color: #34D399; font-weight: 600; text-align: center;
}}
.dual {{ display: flex; gap: 8px; }}
</style></head><body>
<div class="bg-grid"></div><div class="glow-l"></div><div class="glow-r"></div>
<svg class="wires" viewBox="0 0 1200 580" fill="none">
  <defs>
    <linearGradient id="gA1" x1="308" y1="0" x2="378" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#6F32FF" stop-opacity="0.75"/><stop offset="100%" stop-color="#07C983" stop-opacity="0.9"/>
    </linearGradient>
    <linearGradient id="gA2" x1="728" y1="0" x2="824" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#07C983" stop-opacity="0.9"/><stop offset="100%" stop-color="#6F32FF" stop-opacity="0.7"/>
    </linearGradient>
  </defs>
  <path d="M 308 178 C 344 178, 342 252, 378 252" stroke="url(#gA1)" stroke-width="2"/>
  <path d="M 308 290 L 378 290" stroke="url(#gA1)" stroke-width="2"/>
  <path d="M 308 402 C 344 402, 342 328, 378 328" stroke="url(#gA1)" stroke-width="2"/>
  <path d="M 728 250 C 776 250, 774 224, 824 224" stroke="url(#gA2)" stroke-width="2.2"/>
  <path d="M 728 330 C 776 330, 774 356, 824 356" stroke="url(#gA2)" stroke-width="2.2"/>
  <circle cx="378" cy="252" r="4" fill="#07C983"/>
  <circle cx="378" cy="290" r="4" fill="#07C983"/>
  <circle cx="378" cy="328" r="4" fill="#07C983"/>
  <circle cx="824" cy="224" r="4" fill="#07C983"/>
  <circle cx="824" cy="356" r="4" fill="#6F32FF"/>
</svg>
<div class="canvas">
  <div class="left-col">
    <div class="node-card"><div><div class="node-title">Coding Agents</div><div class="node-sub">Claude Code · Cursor · Codex</div></div></div>
    <div class="node-card"><div><div class="node-title">On-Device AI</div><div class="node-sub">QVAC local models · Voice &amp; chat</div></div></div>
    <div class="node-card"><div><div class="node-title">Autonomous Bots</div><div class="node-sub">Scheduled DCA &amp; rebalancing</div></div></div>
  </div>
  <div class="panel mid-p">
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:6px;">
      <img src="{U['ks_mark']}" style="width:32px;height:32px;" alt="KaleidoSwap"/>
      <div><div class="node-title" style="font-size:18px;">KaleidoSwap AI Stack</div><div class="node-sub">Apache 2.0 · Non-custodial tools</div></div>
    </div>
    <div class="sub-card"><div class="code-name">kaleido-mcp</div><div class="code-desc">Unified MCP: wallet, DEX, Boltz /v2, L402/MPP</div></div>
    <div class="sub-card"><div class="code-name" style="color:#C4B5FD;">KaleidoMind &amp; Agent Kit</div><div class="code-desc">Tiered T0/T2/T1 funnel &amp; portable SKILL.md</div></div>
    <div class="gate">Confirm-Before-Spend Gate (onConfirm)</div>
  </div>
  <div class="right-col">
    <div class="node-card">
      <div class="dual">
        <div class="icon-box sm"><img src="{U['spark']}" alt="Spark"/></div>
        <div class="icon-box sm"><img src="{U['rgb']}" alt="RGB"/></div>
        <div class="icon-box sm full-bleed"><img src="{U['arkade']}" alt="Arkade"/></div>
      </div>
      <div><div class="node-title">User Wallets</div><div class="node-sub">Spark, RGB/RLN, Liquid, Arkade</div></div>
    </div>
    <div class="node-card">
      <div class="dual">
        <div class="icon-box sm"><img src="{U['ks_mark']}" alt="KaleidoSwap"/></div>
        <div class="icon-box sm"><img src="{U['ln']}" alt="Lightning"/></div>
      </div>
      <div><div class="node-title">Maker /v2 &amp; L402</div><div class="node-sub">Atomic swaps &amp; paid APIs</div></div>
    </div>
  </div>
</div></body></html>"""

# 3. MAKER API /v2 ROUTES
MAKER_API_HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
.top-bar {{
  position: absolute; top: 44px; left: 50%; transform: translateX(-50%);
  display: flex; align-items: center; gap: 16px;
  background: rgba(15, 23, 42, 0.9); border: 1px solid rgba(7, 201, 131, 0.35);
  border-radius: 16px; padding: 14px 26px; z-index: 3;
}}
.top-bar img {{ width: 30px; height: 30px; }}
.grid-4 {{
  position: absolute; top: 156px; left: 68px; right: 68px;
  display: grid; grid-template-columns: 1fr 1fr; gap: 26px; z-index: 3;
}}
.route-card {{
  background: linear-gradient(180deg, rgba(20, 28, 48, 0.92) 0%, rgba(11, 16, 29, 0.95) 100%);
  border: 1px solid rgba(148, 163, 184, 0.2); border-radius: 18px; padding: 22px 24px;
  box-shadow: 0 16px 40px rgba(0,0,0,0.45);
}}
.route-top {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }}
.route-icons {{ display: flex; align-items: center; gap: 8px; }}
.arrow {{ color: #07C983; font-size: 16px; font-weight: 700; margin: 0 2px; }}
.ep {{ font-family: "SF Mono", "JetBrains Mono", Menlo, monospace; font-size: 12px; color: #34D399; margin-top: 10px; }}
</style></head><body>
<div class="bg-grid"></div><div class="glow-l"></div><div class="glow-r"></div><div class="glow-c"></div>
<div class="canvas">
  <div class="top-bar">
    <img src="{U['ks_mark']}" alt="KaleidoSwap"/>
    <div>
      <div class="node-title" style="font-size:18px;">KaleidoSwap Maker API <span style="color:#34D399;font-family:monospace;">/v2</span></div>
      <div class="node-sub">Boltz-compatible atomic swap counterparty · HTTP + WebSocket</div>
    </div>
    <span class="pill green" style="margin-left:10px;">Signet Live</span>
  </div>
  <div class="grid-4">
    <div class="route-card">
      <div class="route-top">
        <div class="node-title">Submarine Swaps</div>
        <div class="route-icons">
          <div class="icon-box sm"><img src="{U['btc']}" alt="BTC"/></div>
          <div class="icon-box sm"><img src="{U['liquid']}" alt="Liquid"/></div>
          <div class="icon-box sm"><img src="{U['rgb']}" alt="RGB"/></div>
          <span class="arrow">→</span>
          <div class="icon-box sm"><img src="{U['ln']}" alt="LN"/></div>
        </div>
      </div>
      <div class="node-sub">Lock on-chain funds; maker pays your Lightning invoice and claims with preimage.</div>
      <div class="ep">POST /v2/swap/submarine</div>
    </div>
    <div class="route-card">
      <div class="route-top">
        <div class="node-title">Reverse Swaps</div>
        <div class="route-icons">
          <div class="icon-box sm"><img src="{U['ln']}" alt="LN"/></div>
          <span class="arrow">→</span>
          <div class="icon-box sm"><img src="{U['btc']}" alt="BTC"/></div>
          <div class="icon-box sm"><img src="{U['liquid']}" alt="Liquid"/></div>
          <div class="icon-box sm"><img src="{U['rgb']}" alt="RGB"/></div>
        </div>
      </div>
      <div class="node-sub">Pay a Lightning hold invoice; maker locks on-chain and you claim with your secret.</div>
      <div class="ep">POST /v2/swap/reverse</div>
    </div>
    <div class="route-card">
      <div class="route-top">
        <div class="node-title">Chain Swaps</div>
        <div class="route-icons">
          <div class="icon-box sm"><img src="{U['btc']}" alt="BTC"/></div>
          <span class="arrow">↔</span>
          <div class="icon-box sm"><img src="{U['liquid']}" alt="Liquid"/></div>
        </div>
      </div>
      <div class="node-sub">Atomic on-chain to on-chain swaps (BTC ↔ L-USDT) via paired Taproot HTLCs.</div>
      <div class="ep">POST /v2/swap/chain</div>
    </div>
    <div class="route-card">
      <div class="route-top">
        <div class="node-title">Atomic RGB, Pay-Through &amp; LSPS1</div>
        <div class="route-icons">
          <div class="icon-box sm"><img src="{U['rgb']}" alt="RGB"/></div>
          <div class="icon-box sm full-bleed"><img src="{U['arkade']}" alt="Arkade"/></div>
          <div class="icon-box sm"><img src="{U['ln']}" alt="LN"/></div>
        </div>
      </div>
      <div class="node-sub">Single-tx RGB swaps, LN-to-address pay-through, Arkade Intents, and LSPS1 channels.</div>
      <div class="ep">POST /v2/swap/atomic/* · /v2/swap/pay · /v2/lsps1/*</div>
    </div>
  </div>
</div></body></html>"""

# 4. DESKTOP APP ARCHITECTURE
DESKTOP_HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
.left-p {{ left: 64px; width: 390px; border-color: rgba(7, 201, 131, 0.38); }}
.right-col {{ position: absolute; right: 64px; top: 50%; transform: translateY(-50%); width: 360px; display: flex; flex-direction: column; gap: 26px; z-index: 3; }}
.right-col .node-card {{ height: 92px; }}
.win-dots {{ display: flex; gap: 7px; margin-bottom: 18px; }}
.win-dots span {{ width: 10px; height: 10px; border-radius: 50%; background: rgba(148,163,184,0.28); }}
.dual {{ display: flex; gap: 8px; }}
</style></head><body>
<div class="bg-grid"></div><div class="glow-l"></div><div class="glow-r"></div>
<svg class="wires" viewBox="0 0 1200 580" fill="none">
  <defs>
    <linearGradient id="gD" x1="454" y1="0" x2="776" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#07C983" stop-opacity="0.9"/><stop offset="100%" stop-color="#6F32FF" stop-opacity="0.6"/>
    </linearGradient>
  </defs>
  <path d="M 454 250 C 615 250, 615 172, 776 172" stroke="url(#gD)" stroke-width="2.2"/>
  <path d="M 454 290 L 776 290" stroke="url(#gD)" stroke-width="2.2"/>
  <path d="M 454 330 C 615 330, 615 408, 776 408" stroke="url(#gD)" stroke-width="2.2"/>
  <circle cx="776" cy="172" r="4" fill="#07C983"/>
  <circle cx="776" cy="290" r="4" fill="#07C983"/>
  <circle cx="776" cy="408" r="4" fill="#6F32FF"/>
</svg>
<div class="canvas">
  <div class="panel left-p">
    <div class="win-dots"><span></span><span></span><span></span></div>
    <div style="display:flex;align-items:center;gap:14px;margin-bottom:14px;">
      <div class="icon-box"><img src="{U['ks_mark']}" alt="KaleidoSwap"/></div>
      <div><div class="node-title" style="font-size:20px;">KaleidoSwap Desktop</div><div class="node-sub">macOS · Windows · Linux (MIT)</div></div>
    </div>
    <div class="sub-card"><div class="code-name">Trading &amp; Channels</div><div class="code-desc">Atomic swaps · Limit orders · DCA · LSPS1</div></div>
    <div class="sub-card"><div class="code-name" style="color:#C4B5FD;">KaleidoMind (QVAC)</div><div class="code-desc">On-device AI assistant with confirm-before-spend</div></div>
  </div>
  <div class="right-col">
    <div class="node-card">
      <div class="dual">
        <div class="icon-box sm"><img src="{U['rgb']}" alt="RGB"/></div>
        <div class="icon-box sm"><img src="{U['ln']}" alt="LN"/></div>
      </div>
      <div><div class="node-title">RGB Lightning Node</div><div class="node-sub">Bundled, Docker, or remote RLN</div></div>
    </div>
    <div class="node-card">
      <div class="icon-box"><img src="{U['ks_mark']}" alt="KaleidoSwap"/></div>
      <div><div class="node-title">Maker &amp; LSP Liquidity</div><div class="node-sub">Live RFQ quotes &amp; inbound channels</div></div>
    </div>
    <div class="node-card">
      <div class="icon-box"><img src="{U['btc']}" alt="Bitcoin"/></div>
      <div><div class="node-title">Bitcoin Settlement</div><div class="node-sub">Indexer sync · Optional Bitcoin Core</div></div>
    </div>
  </div>
</div></body></html>"""

# 5. ATOMIC SWAP PREIMAGE EXPLAINER
PREIMAGE_HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
.top-pill {{
  position: absolute; top: 44px; left: 50%; transform: translateX(-50%);
  background: rgba(15,23,42,0.92); border: 1px solid rgba(111,50,255,0.45);
  border-radius: 999px; padding: 10px 22px; font-size: 14px; font-weight: 600; z-index: 3;
}}
.side {{
  position: absolute; top: 130px; width: 320px; height: 240px;
  background: linear-gradient(180deg, rgba(20,28,48,0.94) 0%, rgba(11,16,29,0.96) 100%);
  border: 1px solid rgba(148,163,184,0.22); border-radius: 20px; padding: 24px; z-index: 3;
}}
.side.left {{ left: 68px; border-color: rgba(7,201,131,0.35); }}
.side.right {{ right: 68px; border-color: rgba(111,50,255,0.40); }}
.center-secret {{
  position: absolute; left: 50%; top: 250px; transform: translate(-50%, -50%);
  width: 240px; padding: 20px; text-align: center;
  background: rgba(15,23,42,0.96); border: 1px solid rgba(7,201,131,0.45);
  border-radius: 18px; box-shadow: 0 0 40px rgba(7,201,131,0.16); z-index: 4;
}}
.outcomes {{
  position: absolute; bottom: 44px; left: 68px; right: 68px;
  display: grid; grid-template-columns: 1fr 1fr; gap: 24px; z-index: 3;
}}
.out-card {{
  border-radius: 14px; padding: 16px 20px;
  background: rgba(15,23,42,0.86); border: 1px solid rgba(148,163,184,0.18);
}}
.out-card.ok {{ border-color: rgba(7,201,131,0.40); }}
.out-card.ref {{ border-color: rgba(111,50,255,0.40); }}
</style></head><body>
<div class="bg-grid"></div><div class="glow-l"></div><div class="glow-r"></div><div class="glow-c"></div>
<svg class="wires" viewBox="0 0 1200 580" fill="none">
  <path d="M 388 250 L 480 250" stroke="#07C983" stroke-width="2.5"/>
  <path d="M 720 250 L 812 250" stroke="#6F32FF" stroke-width="2.5"/>
  <circle cx="480" cy="250" r="4" fill="#07C983"/>
  <circle cx="720" cy="250" r="4" fill="#6F32FF"/>
</svg>
<div class="canvas">
  <div class="top-pill">Atomic Swap Guarantee: <span style="color:#34D399;">One Secret (Preimage)</span> · <span style="color:#C4B5FD;">Two Hashlocks</span></div>
  <div class="side left">
    <div style="display:flex;gap:8px;margin-bottom:14px;">
      <div class="icon-box sm"><img src="{U['btc']}" alt="BTC"/></div>
      <div class="icon-box sm"><img src="{U['liquid']}" alt="Liquid"/></div>
      <div class="icon-box sm"><img src="{U['rgb']}" alt="RGB"/></div>
    </div>
    <div class="node-title" style="font-size:18px;">Leg A — Your Lockup</div>
    <div class="node-sub" style="margin-top:8px;line-height:1.5;">Funds locked on source layer to <code style="color:#34D399;">H = sha256(secret)</code>. Spendable by counterparty with secret, or refunded to you after timeout.</div>
  </div>
  <div class="center-secret">
    <div style="font-family:monospace;font-size:12px;color:#34D399;margin-bottom:6px;">SHARED HASHLOCK</div>
    <div style="font-size:17px;font-weight:700;">H = sha256(preimage)</div>
    <div class="node-sub" style="margin-top:6px;">Claiming Leg B reveals preimage to settle Leg A</div>
  </div>
  <div class="side right">
    <div style="display:flex;gap:8px;margin-bottom:14px;">
      <div class="icon-box sm"><img src="{U['ln']}" alt="LN"/></div>
      <div class="icon-box sm full-bleed"><img src="{U['arkade']}" alt="Arkade"/></div>
      <div class="icon-box sm"><img src="{U['ks_mark']}" alt="KaleidoSwap"/></div>
    </div>
    <div class="node-title" style="font-size:18px;">Leg B — Maker Lockup</div>
    <div class="node-sub" style="margin-top:8px;line-height:1.5;">Counterparty locks payout on destination layer to the exact same hash <code style="color:#C4B5FD;">H</code>. Neither party ever holds custody.</div>
  </div>
  <div class="outcomes">
    <div class="out-card ok"><div class="node-title" style="color:#34D399;font-size:15px;">✓ Happy Path: Both Legs Settle</div><div class="node-sub" style="margin-top:4px;">Revealing the preimage claims one leg and atomically unlocks the other.</div></div>
    <div class="out-card ref"><div class="node-title" style="color:#C4B5FD;font-size:15px;">↺ Timeout / Failure: Both Refund</div><div class="node-sub" style="margin-top:4px;">If either side stalls, timelocks expire and each side reclaims its own funds.</div></div>
  </div>
</div></body></html>"""

# 6. FULL STACK ARCHITECTURE
STACK_ARCH_HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
.row {{
  position: absolute; left: 56px; right: 56px;
  background: rgba(15, 23, 42, 0.86); border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 16px; padding: 14px 20px; z-index: 3;
  display: flex; align-items: center; justify-content: space-between;
}}
.row-lbl {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em; color: #64748B; font-weight: 700; width: 146px; flex-shrink: 0; }}
.row-items {{ display: flex; gap: 12px; flex: 1; }}
.chip {{
  flex: 1; display: flex; align-items: center; gap: 10px;
  background: rgba(255,255,255,0.04); border: 1px solid rgba(148,163,184,0.16);
  border-radius: 12px; padding: 10px 14px;
}}
.chip.accent-g {{ border-color: rgba(7,201,131,0.35); background: rgba(7,201,131,0.06); }}
.chip.accent-p {{ border-color: rgba(111,50,255,0.40); background: rgba(111,50,255,0.08); }}
.chip-t {{ font-size: 13.5px; font-weight: 600; color: #F8FAFC; }}
.chip-s {{ font-size: 11px; color: #94A3B8; margin-top: 2px; }}
.r1 {{ top: 38px; }}
.r2 {{ top: 164px; border-color: rgba(7,201,131,0.38); }}
.r3 {{ top: 296px; border-color: rgba(111,50,255,0.38); }}
.r4 {{ top: 432px; }}
</style></head><body>
<div class="bg-grid"></div><div class="glow-l"></div><div class="glow-r"></div><div class="glow-c"></div>
<svg class="wires" viewBox="0 0 1200 580" fill="none">
  <path d="M 600 122 L 600 164" stroke="#07C983" stroke-width="2" stroke-dasharray="4 4"/>
  <path d="M 600 256 L 600 296" stroke="#6F32FF" stroke-width="2" stroke-dasharray="4 4"/>
  <path d="M 600 390 L 600 432" stroke="#07C983" stroke-width="2" stroke-dasharray="4 4"/>
</svg>
<div class="canvas">
  <div class="row r1">
    <div class="row-lbl">Clients &amp; Agents</div>
    <div class="row-items">
      <div class="chip"><div class="icon-box sm"><img src="{U['ks_mark']}" alt="KS"/></div><div><div class="chip-t">Browser Extension</div><div class="chip-s">MIT · 5 layers</div></div></div>
      <div class="chip"><div><div class="chip-t">Desktop App</div><div class="chip-s">RLN + KaleidoMind</div></div></div>
      <div class="chip"><div><div class="chip-t">KaleidoCLI &amp; AI</div><div class="chip-s">MCP · Agent Kit</div></div></div>
      <div class="chip"><div><div class="chip-t">Third-Party Apps</div><div class="chip-s">Wallets &amp; exchanges</div></div></div>
    </div>
  </div>
  <div class="row r2">
    <div class="row-lbl" style="color:#34D399;">Integration Layer</div>
    <div class="row-items">
      <div class="chip accent-g"><div><div class="chip-t">Swap SDK (kaleidoswap)</div><div class="chip-s">TS · Python · React Native · Rust</div></div></div>
      <div class="chip accent-p"><div><div class="chip-t">Wallet Engine</div><div class="chip-s">@kaleidoswap/wallet-engine</div></div></div>
      <div class="chip"><div><div class="chip-t">Node SDK (kaleido-sdk)</div><div class="chip-s">Direct RLN control</div></div></div>
    </div>
  </div>
  <div class="row r3">
    <div class="row-lbl" style="color:#C4B5FD;">Liquidity Layer</div>
    <div class="row-items">
      <div class="chip accent-g"><div class="icon-box sm"><img src="{U['ks_mark']}" alt="KS"/></div><div><div class="chip-t">KaleidoSwap Maker (/v2 API + Intents)</div><div class="chip-s">Boltz-compatible submarine, reverse, chain &amp; atomic RGB swaps</div></div></div>
      <div class="chip accent-p"><div class="icon-box sm"><img src="{U['ln']}" alt="LN"/></div><div><div class="chip-t">RGB-LSPS1 Channel Provider</div><div class="chip-s">Inbound BTC &amp; RGB Lightning liquidity</div></div></div>
    </div>
  </div>
  <div class="row r4">
    <div class="row-lbl">Bitcoin Layers</div>
    <div class="row-items">
      <div class="chip"><div class="icon-box sm"><img src="{U['btc']}" alt="BTC"/></div><div class="chip-t">Bitcoin L1</div></div>
      <div class="chip"><div class="icon-box sm"><img src="{U['ln']}" alt="LN"/></div><div class="chip-t">Lightning</div></div>
      <div class="chip"><div class="icon-box sm"><img src="{U['rgb']}" alt="RGB"/></div><div class="chip-t">RGB</div></div>
      <div class="chip"><div class="icon-box sm"><img src="{U['spark']}" alt="Spark"/></div><div class="chip-t">Spark</div></div>
      <div class="chip"><div class="icon-box sm full-bleed"><img src="{U['arkade']}" alt="Arkade"/></div><div class="chip-t">Arkade</div></div>
      <div class="chip"><div class="icon-box sm"><img src="{U['liquid']}" alt="Liquid"/></div><div class="chip-t">Liquid</div></div>
    </div>
  </div>
</div></body></html>"""

# 7. SWAP LIFECYCLE STATE MACHINE
SWAP_LIFECYCLE_HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
.hdr {{ position: absolute; top: 44px; left: 68px; display: flex; align-items: center; gap: 12px; z-index: 3; }}
.hdr img {{ width: 28px; height: 28px; }}
.st {{
  position: absolute; width: 170px; height: 74px; border-radius: 14px; padding: 12px 14px;
  background: rgba(15, 23, 42, 0.9); border: 1px solid rgba(148, 163, 184, 0.24);
  display: flex; flex-direction: column; justify-content: center; z-index: 3;
}}
.st.ok {{ border-color: rgba(7, 201, 131, 0.55); background: rgba(7, 201, 131, 0.12); }}
.st.ref {{ border-color: rgba(111, 50, 255, 0.55); background: rgba(111, 50, 255, 0.12); }}
.st.err {{ border-color: rgba(244, 63, 94, 0.45); background: rgba(244, 63, 94, 0.10); }}
.st-n {{ font-family: "SF Mono", "JetBrains Mono", Menlo, monospace; font-size: 13px; font-weight: 700; color: #F8FAFC; }}
.st-s {{ font-size: 11.5px; color: #94A3B8; margin-top: 3px; }}
.lbl {{ position: absolute; font-size: 11.5px; color: #94A3B8; background: #080C15; padding: 2px 6px; z-index: 4; }}
</style></head><body>
<div class="bg-grid"></div><div class="glow-l"></div><div class="glow-r"></div>
<svg class="wires" viewBox="0 0 1200 580" fill="none">
  <!-- Happy path -->
  <path d="M 238 177 L 284 177" stroke="#07C983" stroke-width="2.2"/>
  <path d="M 454 177 L 500 177" stroke="#07C983" stroke-width="2.2"/>
  <path d="M 670 177 L 716 177" stroke="#07C983" stroke-width="2.2"/>
  <path d="M 886 177 L 932 177" stroke="#07C983" stroke-width="2.2"/>
  <!-- Failure / expired before funding -->
  <path d="M 153 214 L 153 386" stroke="#F43F5E" stroke-width="2" stroke-dasharray="5 5"/>
  <!-- Refund path from funded / locked -->
  <path d="M 369 214 C 369 300, 420 300, 420 386" stroke="#6F32FF" stroke-width="2" stroke-dasharray="5 5"/>
  <path d="M 585 214 C 585 300, 500 300, 500 386" stroke="#6F32FF" stroke-width="2" stroke-dasharray="5 5"/>
  <path d="M 555 423 L 640 423" stroke="#6F32FF" stroke-width="2.2"/>
  <path d="M 810 423 L 895 423" stroke="#6F32FF" stroke-width="2.2"/>
</svg>
<div class="canvas">
  <div class="hdr">
    <img src="{U['ks_mark']}" alt="KS"/>
    <div><div class="node-title" style="font-size:18px;">Swap SDK Lifecycle Phases</div><div class="node-sub">Managed automatically by KaleidoSwap API (quote · start · resume)</div></div>
  </div>
  <!-- Top row: Happy path -->
  <div class="st" style="left:68px;top:140px;"><div class="st-n">awaiting_funding</div><div class="st-s">Created &amp; saved</div></div>
  <div class="st" style="left:284px;top:140px;"><div class="st-n">funded</div><div class="st-s">Payment or lockup seen</div></div>
  <div class="st" style="left:500px;top:140px;"><div class="st-n">locked</div><div class="st-s">On-chain lockup confirmed</div></div>
  <div class="st" style="left:716px;top:140px;"><div class="st-n">claiming</div><div class="st-s">Claim tx broadcast</div></div>
  <div class="st ok" style="left:932px;top:140px;"><div class="st-n" style="color:#34D399;">settled ✓</div><div class="st-s">Swap completed</div></div>
  <!-- Bottom row: Failure & Refund -->
  <div class="st err" style="left:68px;top:386px;"><div class="st-n" style="color:#FB7185;">failed</div><div class="st-s">Expired before funding</div></div>
  <div class="st ref" style="left:385px;top:386px;"><div class="st-n" style="color:#C4B5FD;">refundable</div><div class="st-s">Failed or timed out</div></div>
  <div class="st ref" style="left:640px;top:386px;"><div class="st-n" style="color:#C4B5FD;">refunding</div><div class="st-s">Co-op or script-path tx</div></div>
  <div class="st ref" style="left:895px;top:386px;"><div class="st-n" style="color:#C4B5FD;">refunded ↺</div><div class="st-s">Funds recovered</div></div>
  <div class="lbl" style="left:96px;top:290px;color:#FB7185;">unfunded timeout</div>
  <div class="lbl" style="left:415px;top:290px;color:#C4B5FD;">failed / timeout after funding</div>
</div></body></html>"""

# 8. ARKADE INTENTS FLOW
ARKADE_FLOW_HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
.box {{
  position: absolute; left: 68px; right: 68px; height: 220px;
  background: linear-gradient(180deg, rgba(20,28,48,0.92) 0%, rgba(11,16,29,0.95) 100%);
  border: 1px solid rgba(148,163,184,0.2); border-radius: 20px; padding: 22px 28px; z-index: 3;
}}
.box.b1 {{ top: 48px; border-color: rgba(7,201,131,0.35); }}
.box.b2 {{ bottom: 48px; border-color: rgba(111,50,255,0.40); }}
.b-head {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }}
.steps {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }}
.step {{
  background: rgba(255,255,255,0.04); border: 1px solid rgba(148,163,184,0.15);
  border-radius: 12px; padding: 14px;
}}
.s-num {{ font-family: monospace; font-size: 11px; color: #34D399; font-weight: 700; margin-bottom: 5px; }}
.s-num.p {{ color: #C4B5FD; }}
.s-t {{ font-size: 13.5px; font-weight: 600; color: #F8FAFC; }}
.s-d {{ font-size: 11.5px; color: #94A3B8; margin-top: 4px; line-height: 1.4; }}
.icons-pair {{ display: flex; align-items: center; gap: 8px; }}
</style></head><body>
<div class="bg-grid"></div><div class="glow-l"></div><div class="glow-r"></div>
<div class="canvas">
  <div class="box b1">
    <div class="b-head">
      <div class="icons-pair">
        <div class="icon-box sm full-bleed"><img src="{U['arkade']}" alt="Arkade"/></div>
        <span style="color:#07C983;font-weight:700;">→</span>
        <div class="icon-box sm"><img src="{U['ln']}" alt="LN"/></div>
        <div style="margin-left:8px;"><div class="node-title">Pay Lightning from Arkade</div><div class="node-sub">IntentsCorridor.quoteLightningSend()</div></div>
      </div>
      <span class="pill green">VHTLC Atomic</span>
    </div>
    <div class="steps">
      <div class="step"><div class="s-num">01 QUOTE</div><div class="s-t">Request RFQ</div><div class="s-d">Send BOLT11 invoice &amp; refund pubkey to maker.</div></div>
      <div class="step"><div class="s-num">02 FUND</div><div class="s-t">Lock Arkade VHTLC</div><div class="s-d">Funding the VHTLC accepts the quote directly.</div></div>
      <div class="step"><div class="s-num">03 PAY</div><div class="s-t">Maker Pays LN</div><div class="s-d">Maker pays invoice and learns the preimage.</div></div>
      <div class="step"><div class="s-num">04 SETTLE</div><div class="s-t">Maker Claims VHTLC</div><div class="s-d">Revealed preimage settles lockup; refund on timeout.</div></div>
    </div>
  </div>
  <div class="box b2">
    <div class="b-head">
      <div class="icons-pair">
        <div class="icon-box sm"><img src="{U['ln']}" alt="LN"/></div>
        <span style="color:#C4B5FD;font-weight:700;">→</span>
        <div class="icon-box sm full-bleed"><img src="{U['arkade']}" alt="Arkade"/></div>
        <div style="margin-left:8px;"><div class="node-title">Receive Lightning into Arkade</div><div class="node-sub">IntentsCorridor.quoteLightningReceive()</div></div>
      </div>
      <span class="pill purple">Hold Invoice</span>
    </div>
    <div class="steps">
      <div class="step"><div class="s-num p">01 QUOTE</div><div class="s-t">Get Hold Invoice</div><div class="s-d">Submit payment_hash &amp; payout Arkade pubkey.</div></div>
      <div class="step"><div class="s-num p">02 HOLD</div><div class="s-t">Payer Pays LN</div><div class="s-d">Lightning payment is held until preimage reveal.</div></div>
      <div class="step"><div class="s-num p">03 LOCK</div><div class="s-t">Maker Locks VHTLC</div><div class="s-d">Maker funds an Arkade VHTLC locked to your hash.</div></div>
      <div class="step"><div class="s-num p">04 CLAIM</div><div class="s-t">Claim &amp; Settle</div><div class="s-d">You claim VHTLC with preimage; maker settles LN.</div></div>
    </div>
  </div>
</div></body></html>"""

# 9. KALEIDOMIND TIERED FUNNEL
MIND_FUNNEL_HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
.hdr {{ position: absolute; top: 44px; left: 68px; display: flex; align-items: center; gap: 12px; z-index: 3; }}
.hdr img {{ width: 28px; height: 28px; }}
.tiers {{ position: absolute; top: 132px; left: 68px; right: 68px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px; z-index: 3; }}
.t-card {{
  background: linear-gradient(180deg, rgba(20,28,48,0.94) 0%, rgba(11,16,29,0.96) 100%);
  border: 1px solid rgba(148,163,184,0.22); border-radius: 18px; padding: 22px;
  height: 264px; display: flex; flex-direction: column; justify-content: space-between;
}}
.t-card.t0 {{ border-color: rgba(7,201,131,0.45); }}
.t-card.t2 {{ border-color: rgba(111,50,255,0.45); }}
.ex {{ font-family: monospace; font-size: 12px; color: #CBD5E1; background: rgba(255,255,255,0.05); padding: 8px 10px; border-radius: 8px; margin-top: 10px; }}
.gate-bar {{
  position: absolute; bottom: 44px; left: 68px; right: 68px;
  background: rgba(7,201,131,0.10); border: 1px solid rgba(7,201,131,0.42);
  border-radius: 16px; padding: 16px 24px;
  display: flex; align-items: center; justify-content: space-between; z-index: 3;
}}
</style></head><body>
<div class="bg-grid"></div><div class="glow-l"></div><div class="glow-r"></div>
<div class="canvas">
  <div class="hdr">
    <img src="{U['ks_mark']}" alt="KS"/>
    <div><div class="node-title" style="font-size:18px;">KaleidoMind Tiered Request Funnel</div><div class="node-sub">Most wallet requests bypass the LLM entirely — deterministic first, on-device QVAC when needed</div></div>
  </div>
  <div class="tiers">
    <div class="t-card t0">
      <div>
        <span class="pill green">T0 · Fast Path</span>
        <div class="node-title" style="font-size:18px;margin-top:14px;">Deterministic Match</div>
        <div class="node-sub" style="margin-top:6px;line-height:1.45;">Zero LLM inferences. Instant read-only wallet &amp; price queries.</div>
        <div class="ex">"balance" · "address" · "btc price"</div>
      </div>
      <div class="node-sub" style="color:#34D399;font-weight:600;">0 inferences · Instant</div>
    </div>
    <div class="t-card t2">
      <div>
        <span class="pill purple">T2 · Recipe Engine</span>
        <div class="node-title" style="font-size:18px;margin-top:14px;">Ordered Skill Plan</div>
        <div class="node-sub" style="margin-top:6px;line-height:1.45;">Model only fills slots; deterministic chain resolves, prices, and executes.</div>
        <div class="ex">"pay bob 3 EUR" · "buy 0.001 BTC"</div>
      </div>
      <div class="node-sub" style="color:#C4B5FD;font-weight:600;">~1 inference · Confirm-gated</div>
    </div>
    <div class="t-card">
      <div>
        <span class="pill">T1 · Agentic Loop</span>
        <div class="node-title" style="font-size:18px;margin-top:14px;">Skill-Scoped Local LLM</div>
        <div class="node-sub" style="margin-top:6px;line-height:1.45;">Open-ended reasoning on QVAC, scoped strictly to the active skill's tools.</div>
        <div class="ex">"find a cafe nearby accepting BTC"</div>
      </div>
      <div class="node-sub" style="color:#CBD5E1;font-weight:600;">On-device QVAC · Confirm-gated</div>
    </div>
  </div>
  <div class="gate-bar">
    <div><div class="node-title" style="color:#34D399;font-size:15px;">Structural Confirm-Before-Spend Gate (onConfirm)</div><div class="node-sub">Every fund-moving tool pauses for deterministic host readback — the model cannot bypass it.</div></div>
    <div style="display:flex;gap:8px;">
      <div class="icon-box sm"><img src="{U['spark']}" alt="Spark"/></div>
      <div class="icon-box sm"><img src="{U['rgb']}" alt="RGB"/></div>
      <div class="icon-box sm full-bleed"><img src="{U['arkade']}" alt="Arkade"/></div>
    </div>
  </div>
</div></body></html>"""

# 10. KALEIDOAGENT ARCHITECTURE
AGENT_ARCH_HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
.left-p {{ left: 64px; width: 280px; }}
.mid-p {{ left: 416px; width: 344px; border-color: rgba(111,50,255,0.45); }}
.right-col {{ position: absolute; right: 64px; top: 50%; transform: translateY(-50%); width: 300px; display: flex; flex-direction: column; gap: 32px; z-index: 3; }}
.right-col .node-card {{ height: 96px; }}
.dual {{ display: flex; gap: 8px; }}
</style></head><body>
<div class="bg-grid"></div><div class="glow-l"></div><div class="glow-r"></div>
<svg class="wires" viewBox="0 0 1200 580" fill="none">
  <defs>
    <linearGradient id="gG1" x1="344" y1="0" x2="416" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#07C983" stop-opacity="0.8"/><stop offset="100%" stop-color="#6F32FF" stop-opacity="0.8"/>
    </linearGradient>
    <linearGradient id="gG2" x1="760" y1="0" x2="836" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#6F32FF" stop-opacity="0.8"/><stop offset="100%" stop-color="#07C983" stop-opacity="0.85"/>
    </linearGradient>
  </defs>
  <path d="M 344 290 L 416 290" stroke="url(#gG1)" stroke-width="2.2"/>
  <path d="M 760 250 C 798 250, 798 226, 836 226" stroke="url(#gG2)" stroke-width="2.2"/>
  <path d="M 760 330 C 798 330, 798 354, 836 354" stroke="url(#gG2)" stroke-width="2.2"/>
  <circle cx="416" cy="290" r="4" fill="#6F32FF"/>
  <circle cx="836" cy="226" r="4" fill="#07C983"/>
  <circle cx="836" cy="354" r="4" fill="#07C983"/>
</svg>
<div class="canvas">
  <div class="panel left-p">
    <div class="node-title" style="font-size:18px;margin-bottom:6px;">Control Surfaces</div>
    <div class="node-sub" style="margin-bottom:14px;">Human-in-the-loop triggers</div>
    <div class="sub-card"><div class="code-name">React Dashboard :5173</div><div class="code-desc">Portfolio, chat &amp; task controls</div></div>
    <div class="sub-card"><div class="code-name" style="color:#C4B5FD;">Telegram &amp; Cron</div><div class="code-desc">Daily summary · DCA · Heartbeat</div></div>
  </div>
  <div class="panel mid-p">
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:6px;">
      <img src="{U['ks_mark']}" style="width:32px;height:32px;" alt="KS"/>
      <div><div class="node-title" style="font-size:18px;">KaleidoAgent Runtime</div><div class="node-sub">Node.js bootstrap + Nanobot gateway</div></div>
    </div>
    <div class="sub-card"><div class="code-name">Nanobot Gateway</div><div class="code-desc">Scheduling · LLM · Memory · SKILL.md</div></div>
    <div class="sub-card"><div class="code-name" style="color:#C4B5FD;">StatusServer :4242</div><div class="code-desc">TaskRunner · ChatRunner · WalletBridge</div></div>
  </div>
  <div class="right-col">
    <div class="node-card">
      <div class="dual">
        <div class="icon-box sm"><img src="{U['ks_mark']}" alt="KS"/></div>
        <div class="icon-box sm"><img src="{U['ln']}" alt="LN"/></div>
      </div>
      <div><div class="node-title">kaleido-mcp</div><div class="node-sub">Unified Wallet, DEX &amp; L402</div></div>
    </div>
    <div class="node-card">
      <div class="dual">
        <div class="icon-box sm"><img src="{U['rgb']}" alt="RGB"/></div>
        <div class="icon-box sm"><img src="{U['spark']}" alt="Spark"/></div>
      </div>
      <div><div class="node-title">RLN &amp; WDK Wallets</div><div class="node-sub">Non-custodial channels &amp; L2s</div></div>
    </div>
  </div>
</div></body></html>"""

DIAGRAMS = {
    "wallet-engine-architecture": WALLET_ENGINE_HTML,
    "ai-tools-architecture": AI_TOOLS_HTML,
    "maker-api-routes": MAKER_API_HTML,
    "desktop-app-architecture": DESKTOP_HTML,
    "atomic-swap-preimage": PREIMAGE_HTML,
    "stack-architecture": STACK_ARCH_HTML,
    "swap-lifecycle": SWAP_LIFECYCLE_HTML,
    "arkade-intents-flow": ARKADE_FLOW_HTML,
    "kaleidomind-funnel": MIND_FUNNEL_HTML,
    "kaleidoagent-architecture": AGENT_ARCH_HTML,
}


def main():
    if not CHROME:
        sys.exit("Google Chrome / Chromium not found.")
    filters = sys.argv[1:]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        tmp_dir = pathlib.Path(tmp)
        for name, html in DIAGRAMS.items():
            if filters and not any(f in name for f in filters):
                continue
            html_path = tmp_dir / f"{name}.html"
            png_path = tmp_dir / f"{name}.png"
            webp_path = OUT_DIR / f"{name}.webp"
            html_path.write_text(html, encoding="utf-8")
            subprocess.run([
                CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--no-first-run", "--no-default-browser-check",
                f"--user-data-dir={tmp_dir / 'chrome-profile'}",
                "--window-size=1200,580", "--force-device-scale-factor=2",
                f"--screenshot={png_path}", f"file://{html_path}",
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run([
                CWEBP, "-q", "90", str(png_path), "-o", str(webp_path)
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"Rendered {webp_path.name}: {webp_path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
