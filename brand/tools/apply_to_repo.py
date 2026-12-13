"""Puts the brand kit's files where the builds read them (no build is run here):
  assets/            icon-only, icon-foreground, icon-background, splash, splash-dark  (@capacitor/assets input)
  web/               PWA icons                                                        (copied into www/ by build-www)
  brand/android/res  themed-icon (monochrome) layers                                  (added by patch-native for Android)"""
import os, shutil
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); K = os.path.join(R, 'brand', 'SAFAHAT-PRO-BRAND-KIT')
cp = lambda a, b: (os.makedirs(os.path.dirname(os.path.join(R, b)), exist_ok=True), shutil.copyfile(os.path.join(K, a), os.path.join(R, b)), print(b))
cp('icons/master/safahat-pro-icon-default-1024.png', 'assets/icon-only.png')
cp('icons/android/adaptive-foreground-1024.png', 'assets/icon-foreground.png')
cp('icons/android/adaptive-background-1024.png', 'assets/icon-background.png')
cp('splash/splash-2732.png', 'assets/splash.png')
cp('splash/splash-dark-2732.png', 'assets/splash-dark.png')
cp('icons/web/apple-touch-icon.png', 'web/apple-touch-icon.png')
cp('icons/web/icon-192.png', 'web/icon-192.png')
cp('icons/web/icon-512.png', 'web/icon-512.png')
cp('icons/web/icon-maskable-512.png', 'web/icon-maskable-512.png')
cp('icons/web/favicon-32.png', 'web/favicon-32.png')
for d in ['mdpi', 'hdpi', 'xhdpi', 'xxhdpi', 'xxxhdpi']:
    cp(f'icons/android/res/mipmap-{d}/ic_launcher_monochrome.png', f'brand/android/res/mipmap-{d}/ic_launcher_monochrome.png')
