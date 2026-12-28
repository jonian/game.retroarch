import os
import sys
import gzip
import shutil

import xbmc
import xbmcaddon
import xbmcgui
import xbmcplugin

try:
  from urllib.request import urlretrieve
except ImportError:
  from urllib import urlretrieve

addon = xbmcaddon.Addon()
addonname = addon.getAddonInfo('name')

RETROARCH_BIN = '/storage/.kodi/addons/game.retroarch/game.retroarch'


def notification(message):
  xbmcgui.Dialog().notification(addonname, message)


def log(message):
  os.system("echo 'RetroArch [ADDON] :: {}' >> /storage/.kodi/temp/retroarch.log".format(message))


def download_binary():
  notification('Downloading RetroArch...')

  with open('/etc/os-release') as file:
    release = dict(line.strip().replace('"', '').split('=', 1) for line in file if '=' in line)

  version   = addon.getAddonInfo('version')
  libreelec = release['VERSION_ID'].split('.')[0]
  device    = release['LIBREELEC_DEVICE']

  src_uri = 'https://github.com/jonian/game.retroarch/releases/download/v{ver}/game.retroarch.LE{le}.{dev}.gz'
  source  = src_uri.format(ver=version, le=libreelec, dev=device)
  archive = RETROARCH_BIN + '.gz'

  try:
    urlretrieve(source, archive)

    with gzip.open(archive, 'rb') as src, open(RETROARCH_BIN, 'wb') as dst:
      shutil.copyfileobj(src, dst)

    os.remove(archive)

    notification('RetroArch download completed!')
    log('Download completed: {}'.format(source))
  except Exception as e:
    for path in (archive, RETROARCH_BIN):
      if os.path.exists(path):
        os.remove(path)

    notification('RetroArch download failed!')
    log('Download failed: {} {}'.format(source, e))


xbmc.executebuiltin('ActivateWindow(busydialog)')

os.system("echo 'RetroArch [ADDON] ::' $(date) > /storage/.kodi/temp/retroarch.log")
os.system("echo '======================' >> /storage/.kodi/temp/retroarch.log")

os.system("mkdir -p /storage/.kodi/userdata/addon_data/game.retroarch")
os.system("if [ -L /storage/.config/retroarch ] ; then rm /storage/.config/retroarch ; fi")
os.system("ln -s /storage/.kodi/userdata/addon_data/game.retroarch /storage/.config/retroarch")

if not os.path.exists(RETROARCH_BIN):
  download_binary()

os.system("chmod a+x /storage/.kodi/addons/game.retroarch/addon.sh")
os.system("chmod a+x /storage/.kodi/addons/game.retroarch/addon.start")
os.system("chmod a+x /storage/.kodi/addons/game.retroarch/game.retroarch")

askConfirmation = xbmcplugin.getSetting(int(sys.argv[1]), 'ask')
runConfirmation = os.path.exists(RETROARCH_BIN)

if runConfirmation and askConfirmation == "true":
  runConfirmation = xbmcgui.Dialog().yesno("RetroArch", "Exit Kodi and run RetroArch?")

if runConfirmation:
  xbmc.executebuiltin('ShowPicture("/storage/.kodi/addons/game.retroarch/resources/fanart.jpg")')
  xbmc.executebuiltin('ActivateWindow(busydialog)')

  os.system("echo 'RetroArch [ADDON] :: Kodi is ready.' >> /storage/.kodi/temp/retroarch.log")
  os.system("sh /storage/.kodi/addons/game.retroarch/addon.sh")
else:
  os.system("echo 'RetroArch [ADDON] :: Abort launch.' >> /storage/.kodi/temp/retroarch.log")
