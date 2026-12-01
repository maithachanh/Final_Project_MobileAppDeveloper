/**
 * Unified Single-Command Runner for AI Travel Agent Platform.
 * Boots both FastAPI Backend (port 8000) and Expo React Native (port 8081)
 * concurrently in ONE terminal window, displaying an immediate scannable QR Code
 * for testing on physical mobile devices with the latest Expo Go.
 */
const { spawn } = require('child_process');
const path = require('path');
const os = require('os');
const http = require('http');
const qrcode = require('qrcode-terminal');

// 1. Detect Local Wi-Fi / LAN IP Address
function getLocalIpAddress() {
  const interfaces = os.networkInterfaces();
  for (const name of Object.keys(interfaces)) {
    for (const iface of interfaces[name]) {
      // Look for non-internal IPv4 address (e.g. 192.168.x.x or 10.x.x.x)
      if (iface.family === 'IPv4' && !iface.internal) {
        if (!iface.address.startsWith('169.254') && !iface.address.startsWith('10.2.')) {
          return iface.address;
        }
      }
    }
  }
  return '127.0.0.1';
}

const localIp = getLocalIpAddress();
const expoPort = 8081;
const backendPort = 8000;
const expoUrl = `exp://${localIp}:${expoPort}`;

console.clear();
console.log('\x1b[36m%s\x1b[0m', '╔══════════════════════════════════════════════════════════════════╗');
console.log('\x1b[36m%s\x1b[0m', '║   🚀 AI TRAVEL AGENT - UNIFIED RUNNER (BACKEND + EXPO GO)       ║');
console.log('\x1b[36m%s\x1b[0m', '╚══════════════════════════════════════════════════════════════════╝');
console.log('\x1b[33m%s\x1b[0m', `📡 Local Network IP: ${localIp}`);
console.log('\x1b[33m%s\x1b[0m', `⚡ Backend Port:     ${backendPort} (FastAPI + LangGraph + ChromaDB)`);
console.log('\x1b[33m%s\x1b[0m', `📱 Mobile Expo Port:  ${expoPort} (React Native / Expo SDK 58)`);
console.log('──────────────────────────────────────────────────────────────────');

// 2. Launch FastAPI Backend in Background
const isWindows = process.platform === 'win32';
const pythonCmd = isWindows ? 'python' : 'python3';
const npxCmd = isWindows ? 'npx.cmd' : 'npx';
const backendDir = path.join(__dirname, 'backend');

console.log('\x1b[34m%s\x1b[0m', '⏳ [1/2] Đang khởi động AI Server Backend (FastAPI)...');

const backendProcess = spawn(
  pythonCmd,
  ['-m', 'uvicorn', 'app.main:app', '--host', '0.0.0.0', '--port', String(backendPort)],
  {
    cwd: backendDir,
    stdio: 'pipe',
    shell: true,
    env: { ...process.env, PYTHONPATH: backendDir }
  }
);

backendProcess.stderr.on('data', (data) => {
  const msg = data.toString();
  if (msg.includes('Uvicorn running on') || msg.includes('Application startup complete')) {
    console.log('\x1b[32m%s\x1b[0m', `✅ Backend FastAPI đã sẵn sàng tại http://localhost:${backendPort}`);
    console.log('\x1b[36m%s\x1b[0m', `   📚 Swagger API Docs: http://localhost:${backendPort}/docs`);
    console.log('\x1b[36m%s\x1b[0m', `   🌐 LAN Endpoint:     http://${localIp}:${backendPort}`);
  }
});

backendProcess.on('error', (err) => {
  console.error('\x1b[31m[BACKEND ERROR]\x1b[0m', err.message);
});

// 3. Print QR Code for Expo Go Mobile Testing
console.log('\n\x1b[35m%s\x1b[0m', '⏳ [2/2] Khởi động Mobile Expo & Tạo mã QR cho Expo Go...');
console.log('\x1b[32m%s\x1b[0m', '━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
console.log('\x1b[1m\x1b[32m%s\x1b[0m', '📱 QUÉT MÃ QR NÀY BẰNG ĐIỆN THOẠI ĐỂ MỞ TRÊN EXPO GO:');
console.log('\x1b[90m%s\x1b[0m', '   - Android: Mở app Expo Go ➔ Bấm "Scan QR code"');
console.log('\x1b[90m%s\x1b[0m', '   - iOS: Mở Camera điện thoại quét mã ➔ Bấm "Open in Expo Go"');
console.log('\x1b[32m%s\x1b[0m', '━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');

qrcode.generate(expoUrl, { small: true }, (qr) => {
  console.log(qr);
  console.log('\x1b[36m%s\x1b[0m', `🔗 Hoặc nhập thủ công URL vào Expo Go: ${expoUrl}`);
  console.log('──────────────────────────────────────────────────────────────────\n');
});

// 4. Launch Expo Server with Interactive Stdio (Keyboard controls & reload)
const mobileProcess = spawn(npxCmd, ['expo', 'start', '--port', String(expoPort)], {
  cwd: __dirname,
  stdio: 'inherit',
  shell: true,
  env: process.env
});

mobileProcess.on('error', (err) => {
  console.error('\x1b[31m[EXPO ERROR]\x1b[0m', err.message);
});

// 5. Clean Exit Handling (Ctrl + C)
function handleShutdown() {
  console.log('\n\x1b[33m%s\x1b[0m', '🛑 Đang dừng hệ thống AI Travel Agent (FastAPI + Mobile)...');
  try {
    if (isWindows) {
      spawn('taskkill', ['/pid', backendProcess.pid, '/f', '/t']);
    } else {
      backendProcess.kill('SIGTERM');
    }
  } catch (e) {}

  try {
    if (isWindows) {
      spawn('taskkill', ['/pid', mobileProcess.pid, '/f', '/t']);
    } else {
      mobileProcess.kill('SIGTERM');
    }
  } catch (e) {}

  process.exit(0);
}

process.on('SIGINT', handleShutdown);
process.on('SIGTERM', handleShutdown);
