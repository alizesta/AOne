export function resolveAndroidBackAction({
  drawerOpen = false,
  settingsDetail = false,
  memoryPage = false,
  voicePage = false
} = {}) {
  if (drawerOpen) return "close-drawer";
  if (settingsDetail) return "show-settings-menu";
  if (memoryPage || voicePage) return "open-settings";
  return "delegate";
}
