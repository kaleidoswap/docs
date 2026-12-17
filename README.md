# KaleidoSwap Documentation

This repository contains the documentation for KaleidoSwap, built using [Mintlify](https://mintlify.com/).

**Live docs:** [docs.kaleidoswap.com](https://docs.kaleidoswap.com)

## Documentation Structure

All documentation lives in the `mintlify-docs/` directory. Each section below maps to a tab in the docs navigation:

- `whats-kaleidoswap/` - Overview: introduction, quickstart, key features, architecture, glossary
- `desktop-app/` - Desktop App guides: getting started, wallet, channels, trading, KaleidoMind, support
- `extension/` - Browser extension (Bitcoin, Lightning, RGB, Spark, Arkade and Liquid)
- `sdk/` - Swap SDK (`kaleidoswap`): swaps against the KaleidoSwap maker
- `cli/` - KaleidoCLI: local multi-asset Lightning nodes, channels, market and swaps from the terminal; `cli/node-sdk/` covers the Node SDK (`kaleido-sdk`)
- `ai-tools/` - AI tools: MCP servers, skills, KaleidoAgent and KaleidoMind
- `api-reference/` - API reference and integration guides
- `wallet-engine/` - Multi-protocol wallet engine: concepts and adding a protocol
- `cn/` - Simplified Chinese translation (see [Translations](#translations))
- `snippets/` - Shared MDX snippets, including `versions.mdx` (documented SDK and RLN API versions) and `feature-video.mdx`
- `assets/` - Images (`assets/images/`) and logos/favicon (`assets/logos/`)

## Configuration

- `mintlify-docs/docs.json` - Mintlify configuration (navigation for both languages, theme, navbar, redirects, API settings)
- `mintlify-docs/openapi.json` - OpenAPI specification for the interactive API playground (shared across languages)

## Translations

English is the default language and lives at the root of `mintlify-docs/`. The Simplified Chinese translation mirrors that tree one-to-one under `mintlify-docs/cn/`, and both are declared under `navigation.languages` in `docs.json`.

Read [TRANSLATION-GUIDE.md](TRANSLATION-GUIDE.md) before touching `cn/`, and run the parity checks after any change:

```bash
python scripts/check-cn-parity.py
python scripts/pin-cn-anchors.py      # add --apply to write
```

## Development

Install the [Mintlify CLI](https://www.npmjs.com/package/mint) to preview changes locally:

```bash
npm i -g mint
cd mintlify-docs
mint dev
```

## Version checks

SDK and API versions quoted in the docs are defined once in `mintlify-docs/snippets/versions.mdx`. On every pull request, the `Check SDK version` workflow (`scripts/check-sdk-version.sh`) compares the documented versions against the latest `kaleidoswap` and `kaleido-sdk` on npm and warns if they have drifted.

### Browser extension

Run `python3 scripts/check-extension-docs.py` to check both guides, the Store links and the referenced files. Add `--store` to compare the live Chrome Web Store listing with `extensionVersion` in `mintlify-docs/snippets/versions.mdx`. Pull requests run the offline check. The daily and manual runs also check the public listing.

Extension tutorials use `<FeatureVideo name="spark-swap-guide" title="Review a Flashnet swap" guided />`. Use the same name with `-cn` on the Simplified Chinese page. The player starts on request, with sound. At viewport widths up to 700 px it selects the mobile edit. Wider screens get the desktop edit.

For each localized name, add five files under `mintlify-docs/assets/videos/`.

- `<name>-desktop.mp4` (16:9) and `<name>-desktop.jpg`
- `<name>-mobile.mp4` (9:16) and `<name>-mobile.jpg`
- `<name>.vtt` containing captions for the shared narration

Keep the audio and timing identical across both edits so the player can switch at the same point. Use English narration for English pages and Mandarin narration for Chinese pages. Check captions and audio in both layouts before publishing.

Record the extension with test accounts and simulated services. Check units from input through confirmation, cover payment codes and addresses, and keep recovery words off screen.

Before advancing `extensionVersion`, review installation and beta migration, passkey recovery, RGB backups, network defaults, swap limits and WebRGB methods. Check screenshots against the release using test data and update both languages together.

## Contributing

Coding agents: read [AGENTS.md](AGENTS.md) first.


1. Fork the repository
2. Create your feature branch
3. Make your changes in `mintlify-docs/` (and mirror them in `mintlify-docs/cn/` where relevant)
4. Preview locally with `mint dev`
5. Submit a pull request

## License

[MIT License](LICENSE)
