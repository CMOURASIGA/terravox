/**
 * Builds the standalone offline playable bundle (Windows + Linux/macOS)
 * including compiled dist/, server.cjs, production node_modules, launch scripts,
 * VERSAO.txt, MANUAL-INSTALACAO.md, and a distributable ZIP archive.
 */
import { execSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, rmSync, writeFileSync, chmodSync } from 'node:fs';
import { resolve } from 'node:path';

const root = process.cwd();
const outDir = resolve(root, 'offline-preview');
const zipDir = resolve(root, 'dist-package');
const zipPath = resolve(zipDir, 'terravox-floresta-brasil-offline.zip');

if (!existsSync(resolve(root, 'dist/server.cjs')) || !existsSync(resolve(root, 'dist/index.html'))) {
  throw new Error('dist/ not built. Run npm run build first.');
}

rmSync(outDir, { recursive: true, force: true });
mkdirSync(outDir, { recursive: true });
mkdirSync(zipDir, { recursive: true });

cpSync(resolve(root, 'dist'), resolve(outDir, 'dist'), { recursive: true });
cpSync(resolve(root, 'package.json'), resolve(outDir, 'package.json'));
cpSync(resolve(root, 'package-lock.json'), resolve(outDir, 'package-lock.json'));
if (existsSync(resolve(root, 'MANUAL-INSTALACAO.md'))) {
  cpSync(resolve(root, 'MANUAL-INSTALACAO.md'), resolve(outDir, 'MANUAL-INSTALACAO.md'));
}

let branch = 'work/antigravity-terravox-game';
let commit = 'unknown';
try {
  branch = execSync('git rev-parse --abbrev-ref HEAD', { encoding: 'utf8' }).trim();
  commit = execSync('git rev-parse HEAD', { encoding: 'utf8' }).trim();
} catch {}

const versionText = `TerraVox - Floresta do Brasil 3D (Pacote Offline)\nBranch: ${branch}\nCommit: ${commit}\nBuild UTC: ${new Date().toISOString()}\n`;
writeFileSync(resolve(outDir, 'VERSAO.txt'), versionText, 'utf8');

const winCmd = `@echo off
setlocal
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js nao encontrado. Instale Node.js 22 ou superior em https://nodejs.org
  pause
  exit /b 1
)
if not exist "node_modules\\express" (
  echo Pacote incompleto: dependencias locais ausentes.
  pause
  exit /b 1
)
echo.
echo ====================================================
echo   TerraVox - Floresta do Brasil 3D (Modo Offline)
echo ====================================================
echo   URL: http://localhost:3000
echo.
type VERSAO.txt
echo Mantenha esta janela aberta enquanto estiver jogando.
echo Para encerrar, pressione Ctrl+C.
start "" "http://localhost:3000"
call npm start
if errorlevel 1 pause
`;
writeFileSync(resolve(outDir, 'INICIAR_TERRAVOX.cmd'), winCmd.replace(/\n/g, '\r\n'), 'utf8');

const unixSh = `#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v node >/dev/null 2>&1; then
  echo "Node.js nao encontrado. Instale Node.js 22 ou superior."
  exit 1
fi
echo "TerraVox - Floresta do Brasil 3D (Modo Offline): http://localhost:3000"
cat VERSAO.txt
exec npm start
`;
writeFileSync(resolve(outDir, 'INICIAR_TERRAVOX.sh'), unixSh, 'utf8');
chmodSync(resolve(outDir, 'INICIAR_TERRAVOX.sh'), 0o755);

const readmeTxt = `TerraVox - Floresta do Brasil 3D (Pacote Offline)

Requisitos: Node.js 22 ou superior. Nenhuma conexao com a internet e necessaria.

WINDOWS:
1. Extraia o ZIP em uma pasta local.
2. De duplo clique em INICIAR_TERRAVOX.cmd.
3. O navegador abrira em http://localhost:3000 (ou abra manualmente).
4. Mantenha a janela aberta enquanto joga.

LINUX / MACOS:
1. Extraia o ZIP e execute ./INICIAR_TERRAVOX.sh (ou npm start).
2. Abra http://localhost:3000 no navegador.

Consulte MANUAL-INSTALACAO.md para controles completos, magia (Pulso Q) e combate.
`;
writeFileSync(resolve(outDir, 'README.txt'), readmeTxt, 'utf8');

console.log('Installing production runtime dependencies into offline-preview...');
execSync('npm ci --omit=dev --no-audit --no-fund --ignore-scripts', { cwd: outDir, stdio: 'inherit' });

console.log('Creating distributable ZIP archive...');
rmSync(zipPath, { force: true });
execSync(`zip -rq "${zipPath}" .`, { cwd: outDir, stdio: 'inherit' });
console.log('OFFLINE_PACKAGE_READY:', zipPath);
