/**
 * Unified Single-Command Runner for AI Travel Agent Platform.
 * Launches both FastAPI Backend Server (port 8000) and Expo React Native App (port 8081)
 * concurrently in a single terminal with colored logging and graceful shutdown.
 */
const { spawn } = require('child_process');
const path = require('path');

console.log('\x1b[36m%s\x1b[0m', '=============================================================');
console.log('\x1b[36m%s\x1b[0m', '🚀 STARTING AI TRAVEL AGENT UNIFIED STACK (BACKEND + MOBILE)');
console.log('\x1b[36m%s\x1b[0m', '=============================================================');

const isWindows = process.platform === 'win32';
const pythonCmd = isWindows ? 'python' : 'python3';
const npxCmd = isWindows ? 'npx.cmd' : 'npx';

// 1. Launch FastAPI Backend Server
console.log('\x1b[33m%s\x1b[0m', '⏳ [1/2] Launching FastAPI Backend Server on port 8000...');
const backendDir = path.join(__dirname, 'backend');
const backendProcess = spawn(
  pythonCmd,
  ['-m', 'uvicorn', 'app.main:app', '--host', '0.0.0.0', '--port', '8000', '--reload'],
  {
    cwd: backendDir,
    stdio: 'pipe',
    shell: true,
    env: { ...process.env, PYTHONPATH: backendDir }
  }
);

backendProcess.stdout.on('data', (data) => {
  const lines = data.toString().trim().split('\n');
  lines.forEach((line) => {
    if (line.trim()) {
      console.log('\x1b[36m[BACKEND]\x1b[0m %s', line);
    }
  });
});

backendProcess.stderr.on('data', (data) => {
  const lines = data.toString().trim().split('\n');
  lines.forEach((line) => {
    if (line.trim()) {
      console.log('\x1b[36m[BACKEND]\x1b[0m %s', line);
    }
  });
});

backendProcess.on('error', (err) => {
  console.error('\x1b[31m[BACKEND ERROR]\x1b[0m Failed to start backend:', err.message);
});

// 2. Launch Expo React Native Dev Server
console.log('\x1b[32m%s\x1b[0m', '⏳ [2/2] Launching Expo React Native Mobile Dev Server...');
const mobileProcess = spawn(npxCmd, ['expo', 'start'], {
  cwd: __dirname,
  stdio: 'pipe',
  shell: true,
  env: process.env
});

mobileProcess.stdout.on('data', (data) => {
  const lines = data.toString().trim().split('\n');
  lines.forEach((line) => {
    if (line.trim()) {
      console.log('\x1b[32m[MOBILE]\x1b[0m %s', line);
    }
  });
});

mobileProcess.stderr.on('data', (data) => {
  const lines = data.toString().trim().split('\n');
  lines.forEach((line) => {
    if (line.trim()) {
      console.log('\x1b[32m[MOBILE]\x1b[0m %s', line);
    }
  });
});

mobileProcess.on('error', (err) => {
  console.error('\x1b[31m[MOBILE ERROR]\x1b[0m Failed to start Expo:', err.message);
});

// Handle graceful termination on Ctrl+C
const cleanup = () => {
  console.log('\n\x1b[33m%s\x1b[0m', '🛑 Shutting down AI Travel Agent servers...');
  try {
    backendProcess.kill('SIGINT');
  } catch (e) {}
  try {
    mobileProcess.kill('SIGINT');
  } catch (e) {}
  process.exit(0);
};

process.on('SIGINT', cleanup);
process.on('SIGTERM', cleanup);
