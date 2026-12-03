/**
 * Builds the 3 official TerraVox distribution archives + SHA-256 integrity manifest
 * (cross-platform Linux & Windows):
 *  1. dist-package/TerraVox-Offline.zip (cross-platform offline bundle)
 *  2. dist-package/TerraVox-Windows.zip (self-contained Windows x64 bundle with embedded official Node.js v22 LTS MIT runtime - ZERO manual Node installation!)
 *  3. dist-package/TerraVox-Source.zip (clean git archive of the source branch)
 *  4. dist-package/SHA256SUMS.txt (SHA-256 verification hashes for all 3 ZIPs)
 */
import { execSync, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { chmodSync, cpSync, existsSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { basename, resolve } from 'node:path';

const root = process.cwd();
const outDir = resolve(root, 'offline-preview');
const winDir = resolve(root, 'offline-preview-win');
const zipDir = resolve(root, 'dist-package');
const offlineZip = resolve(zipDir, 'TerraVox-Offline.zip');
const winZip = resolve(zipDir, 'TerraVox-Windows.zip');
const sourceZip = resolve(zipDir, 'TerraVox-Source.zip');
const sumsFile = resolve(zipDir, 'SHA256SUMS.txt');
const nodeCacheZip = resolve(zipDir, 'node-v22.14.0-win-x64.zip');
const NODE_WIN_URL = 'https://nodejs.org/dist/v22.14.0/node-v22.14.0-win-x64.zip';

function findPython() {
  for (const bin of process.platform === 'win32' ? ['python', 'py', 'python3'] : ['python3', 'python']) {
    const res = spawnSync(bin, ['--version'], { stdio: 'ignore' });
    if (res.status === 0) return bin;
  }
  throw new Error('Python 3 is required to create cross-platform ZIP archives');
}

const PYTHON = findPython();

function zipDirectory(srcDir, destZip) {
  rmSync(destZip, { force: true });
  const script = [
    'import os, sys, zipfile',
    'src, dst = sys.argv[1], sys.argv[2]',
    'with zipfile.ZipFile(dst, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:',
    '  for dp, _, files in os.walk(src):',
    '    for fn in files:',
    '      full = os.path.join(dp, fn)',
    '      rel = os.path.relpath(full, src).replace(os.sep, "/")',
    '      zf.write(full, rel)',
  ].join('\n');
  const res = spawnSync(PYTHON, ['-c', script, srcDir, destZip], { stdio: 'inherit' });
  if (res.status !== 0) throw new Error(`Failed to zip ${srcDir} -> ${destZip}`);
}

function extractNodeWinRuntime(archivePath, destRuntimeDir) {
  mkdirSync(destRuntimeDir, { recursive: true });
  const script = [
    'import os, sys, zipfile',
    'arc, dst = sys.argv[1], sys.argv[2]',
    'wanted = {"node-v22.14.0-win-x64/node.exe": "node.exe", "node-v22.14.0-win-x64/LICENSE": "LICENSE"}',
    'with zipfile.ZipFile(arc, "r") as zf:',
    '  for member, outname in wanted.items():',
    '    with zf.open(member) as src, open(os.path.join(dst, outname), "wb") as out:',
    '      out.write(src.read())',
  ].join('\n');
  const res = spawnSync(PYTHON, ['-c', script, archivePath, destRuntimeDir], { stdio: 'inherit' });
  if (res.status !== 0) throw new Error('Failed to extract Windows Node.js runtime');
}

if (!existsSync(resolve(root, 'dist/server.cjs')) || !existsSync(resolve(root, 'dist/index.html'))) {
  throw new Error('dist/ not built. Run npm run build first.');
}

rmSync(outDir, { recursive: true, force: true });
rmSync(winDir, { recursive: true, force: true });
mkdirSync(outDir, { recursive: true });
mkdirSync(zipDir, { recursive: true });

cpSync(resolve(root, 'dist'), resolve(outDir, 'dist'), { recursive: true });
cpSync(resolve(root, 'package.json'), resolve(outDir, 'package.json'));
cpSync(resolve(root, 'package-lock.json'), resolve(outDir, 'package-lock.json'));
for (const docName of ['MANUAL-INSTALACAO.md', 'MANUAL-JOGADOR.md', 'RELEASE-NOTES.md']) {
  if (existsSync(resolve(root, docName))) {
    cpSync(resolve(root, docName), resolve(outDir, docName));
  }
}

let branch = process.env.GITHUB_REF_NAME || 'work/terravox-art-direction-reset';
let commit = process.env.GITHUB_SHA || 'unknown';
try {
  const gitBranch = execSync('git rev-parse --abbrev-ref HEAD', { encoding: 'utf8' }).trim();
  if (gitBranch && gitBranch !== 'HEAD') branch = gitBranch;
  commit = execSync('git rev-parse HEAD', { encoding: 'utf8' }).trim();
} catch {}

const versionText = `TerraVox - Aventura 3D (10 Niveis / 40 Territorios | OS-TVX-004)\nBranch: ${branch}\nCommit: ${commit}\nBuild UTC: ${new Date().toISOString()}\n`;
writeFileSync(resolve(outDir, 'VERSAO.txt'), versionText, 'utf8');
writeFileSync(resolve(zipDir, 'VERSAO.txt'), versionText, 'utf8');
if (existsSync(resolve(root, 'MANUAL-INSTALACAO.md'))) {
  cpSync(resolve(root, 'MANUAL-INSTALACAO.md'), resolve(zipDir, 'MANUAL-INSTALACAO.md'));
}

const winCmd = `@echo off
setlocal
cd /d "%~dp0"
set "NODE_BIN="
if exist "runtime\\node.exe" (
  set "NODE_BIN=%~dp0runtime\\node.exe"
) else (
  where node >nul 2>nul
  if not errorlevel 1 set "NODE_BIN=node"
)
if "%NODE_BIN%"=="" (
  echo Node.js nao encontrado. Use o pacote TerraVox-Windows.zip com runtime incorporado ou instale Node.js 22+.
  pause
  exit /b 1
)
if not exist "node_modules\\express" (
  echo Pacote incompleto: dependencias locais ausentes.
  pause
  exit /b 1
)
echo.
echo ============================================================
echo   TerraVox - 10 Niveis / 40 Territorios 3D (100%% Offline)
echo ============================================================
echo   URL: http://localhost:3000
echo   Runtime: %NODE_BIN%
echo.
type VERSAO.txt
echo Mantenha esta janela aberta enquanto estiver jogando.
echo Para encerrar, pressione Ctrl+C.
set NODE_ENV=production
start "" /b cmd /c "timeout /t 2 /nobreak >nul && start "" http://localhost:3000"
"%NODE_BIN%" dist\\server.cjs
if errorlevel 1 pause
`;
writeFileSync(resolve(outDir, 'INICIAR_TERRAVOX.cmd'), winCmd.replace(/\r?\n/g, '\r\n'), 'utf8');

const unixSh = `#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v node >/dev/null 2>&1; then
  echo "Node.js nao encontrado. Instale Node.js 22 ou superior."
  exit 1
fi
echo "TerraVox - 10 Niveis / 40 Territorios 3D (Modo Offline): http://localhost:3000"
cat VERSAO.txt
NODE_ENV=production exec node dist/server.cjs
`;
writeFileSync(resolve(outDir, 'INICIAR_TERRAVOX.sh'), unixSh, 'utf8');
try {
  chmodSync(resolve(outDir, 'INICIAR_TERRAVOX.sh'), 0o755);
} catch {}

const readmeTxt = `TerraVox - 10 Niveis / 40 Territorios 3D (OS-TVX-004)

Funcionamento 100% OFFLINE (nenhuma conexao com internet necessaria).

WINDOWS (TerraVox-Windows.zip - Autocontido, SEM instalar Node.js):
1. Extraia o ZIP em uma pasta local (ex.: C:\\TerraVox).
2. De duplo clique em INICIAR_TERRAVOX.cmd.
3. O navegador abrira automaticamente em http://localhost:3000.

LINUX / MACOS (TerraVox-Offline.zip - requer Node.js 22+):
1. Extraia o ZIP e execute ./INICIAR_TERRAVOX.sh.
2. Abra http://localhost:3000 no navegador.

Consulte MANUAL-INSTALACAO.md e MANUAL-JOGADOR.md para controles completos (Camera 360, Salto, Esquiva, Combate Real, Fisica Especial e 3 Perfis Graficos).
`;
writeFileSync(resolve(outDir, 'README.txt'), readmeTxt, 'utf8');

console.log('Installing production runtime dependencies into offline-preview...');
execSync('npm ci --omit=dev --no-audit --no-fund --ignore-scripts', { cwd: outDir, stdio: 'inherit' });

console.log('1/3 Creating TerraVox-Offline.zip...');
zipDirectory(outDir, offlineZip);

console.log('2/3 Creating self-contained TerraVox-Windows.zip (with official Node.js v22.14.0 MIT runtime)...');
cpSync(outDir, winDir, { recursive: true });
if (!existsSync(nodeCacheZip)) {
  execSync(`curl -fsSL "${NODE_WIN_URL}" -o "${nodeCacheZip}"`, { stdio: 'inherit' });
}
extractNodeWinRuntime(nodeCacheZip, resolve(winDir, 'runtime'));
zipDirectory(winDir, winZip);
rmSync(winDir, { recursive: true, force: true });

console.log('3/3 Creating TerraVox-Source.zip...');
rmSync(sourceZip, { force: true });
execSync(`git archive --format=zip --output="${sourceZip}" HEAD`, { cwd: root, stdio: 'inherit' });

function sha256File(filePath) {
  const hash = createHash('sha256');
  hash.update(readFileSync(filePath));
  return hash.digest('hex');
}

const packageDetails = [offlineZip, winZip, sourceZip].map((fp) => ({
  file: basename(fp),
  path: fp,
  bytes: statSync(fp).size,
  sha256: sha256File(fp),
}));

const sumsContent =
  packageDetails.map((p) => `${p.sha256}  ${p.file}`).join('\n') + '\n';
writeFileSync(sumsFile, sumsContent, 'utf8');

console.log(
  JSON.stringify(
    {
      ok: true,
      branch,
      commit,
      checksumsFile: sumsFile,
      packages: packageDetails,
    },
    null,
    2
  )
);
