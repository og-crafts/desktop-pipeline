"""Drives the built app in a virtual display: `desk window`. Add your main journey here; it is the Linux window check."""
import sys; sys.path.insert(0, "/app/kit/checks")
from wd import App
a = App()
try:
    a.find("//h1"); a.shot("1-home"); print("home ok")
    a.btn("Settings"); a.click("//label[normalize-space(.)='Dark']"); a.wait(lambda: a.js("return document.documentElement.dataset.theme") == "dark", 5, "dark"); a.shot("2-dark"); print("dark ok")
    a.click("//label[normalize-space(.)='Light']"); a.shot("3-light")
    a.click("//summary[@aria-label='Menu']"); a.btn("About __NAME__"); a.find("//dialog//h2"); assert a.js("return document.activeElement.textContent") == "Close", "focus in About"; a.shot("4-about"); print("about ok"); a.btn("Close")
    a.click("//button[@aria-label='Items' or normalize-space(.)='Items']"); a.find("//*[@role='separator']"); a.shot("5-library"); print("library ok")
    assert a.js("return document.fonts.check('14px \"Manrope Variable\"')"), "bundled font"; print("font ok")
    assert a.js("return window.__TAURI_INTERNALS__.invoke('update_configured').then(x => x === false)"), "kit command reached"; print("native ok")
finally: a.close()
