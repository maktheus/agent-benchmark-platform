# Agent Benchmark - Frontend

A modern, high-performance dashboard for managing and analyzing coding agents benchmarks.

## Stack

- **Astro 4.0**: Main framework (Islands Architecture)
- **React**: Interactive islands (Charts, Forms, Live Updates)
- **Tailwind CSS**: Premium styling and utility-first design
- **Tauri v2**: Cross-platform desktop support (Rust-based API proxy)
- **Lucide React**: Iconography
- **TypeScript**: Full type safety

## Features

### 🎨 Premium Design System
- **Dynamic Theming**: Support for Light and Dark modes.
- **Custom JSON Themes**: Ability to override the UI color scheme via JSON files.
- **Glassmorphism**: Modern, transparent UI elements with blur effects.

### 🌍 Internationalization (i18n)
- Multilingual support (English and Portuguese).
- Extensible JSON-based translation system.

### 🧪 Advanced Interactivity
- **Agent Builder**: Configure toolsets, prompts, and execution policies.
- **Trace Viewer**: Granular visualization of agent execution trajectories.
- **Leaderboard**: Comparative metrics across standardized datasets.

### 📸 Testes Visuais ("Paparazzi")

O projeto utiliza o Playwright para garantir a consistência visual do Dashboard e dos componentes.

- **Rodar Testes**: `npm run test:visual`
- **Atualizar Snapshots**: `npm run test:visual:update`

> [!IMPORTANT]
> As fotos (snapshots) são armazenadas no Git LFS. Certifique-se de ter o `git-lfs` instalado no sistema.

## Development

### 1. Prerequisites
- Node.js 18+
- Rust & Cargo (if running via Tauri)

### 2. Install Dependencies
```bash
npm install
```

### 3. Setup Environment
```bash
cp .env.example .env
# Set PUBLIC_API_URL to your backend (default: http://localhost:8000)
```

### 4. Start Development
```bash
# Web version
npm run dev

# Desktop version (Tauri)
npm run tauri:dev
```

### 5. Build
```bash
# Production Web Build
npm run build

# Desktop Bundle
npm run tauri:build
```

## Project Structure

```
frontend/
├── src/
│   ├── components/    # Reusable UI components
│   ├── context/       # React Context Providers (Theme, i18n)
│   ├── islands/       # Interactive dashboard features
│   ├── layouts/       # Page templates
│   ├── lib/           # API client and utilities
│   ├── locales/       # Translation files (EN, PT)
│   ├── pages/         # Astro route definitions
│   ├── styles/        # Global CSS and TailwindConfig
│   └── types/         # TypeScript definitions
├── src-tauri/         # Rust backend for Desktop app
└── public/            # Static assets and themes
```

## License
MIT
