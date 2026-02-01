const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  getVersion: () => ipcRenderer.invoke('get-app-version'),
  getAppPath: () => ipcRenderer.invoke('get-app-path'),
  onNewSimulation: (callback) => ipcRenderer.on('new-simulation', callback),
  onSaveProgress: (callback) => ipcRenderer.on('save-progress', callback),
  onResetDay: (callback) => ipcRenderer.on('reset-day', callback),
  onOpenSettings: (callback) => ipcRenderer.on('open-settings', callback),
  onShowHelp: (callback) => ipcRenderer.on('show-help', callback)
});
