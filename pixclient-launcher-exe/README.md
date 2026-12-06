# PIX CLIENT LAUNCHER v3.0 (.exe) — All-in-One Fabric Edition

Windows-Desktop-Client (`PixClientLauncher.exe`) mit integrierten Fabric-Dateien, gefixten 3D-Skin-Posen und 1-Klick-Start direkt in den offiziellen Minecraft Launcher.

## Neu in v3.0
- **3D-Skin-Posen gefixt:** Nutzt die echten Starlight SkinAPI Render-Typen (`Stehend` = `default`, `Laufen` = `marching`, `Kampf` = `lunging`, `Sneak` = `crouching`, `Kopf` = `head`) mit Browser-User-Agent, Request-ID-Schutz gegen Ueberlappungen und sauberem `skins_v3`-Cache.
- **Alle Fabric-Sachen direkt integriert:** GitHub Actions laedt beim Bauen der `.exe` automatisch den offiziellen **Fabric Loader** (`meta.fabricmc.net`) und die **Fabric API** (Modrinth `P7dR8mSH`) fuer **1.21.11, 26.2 und 26.3** herunter und verpackt sie fest in `PixClientLauncher.exe` (funktioniert sogar offline!).
- **1-Klick START:** Ein Klick auf **START** installiert Fabric Loader + Fabric API + Client-JAR, traegt das Profil in `launcher_profiles.json` und `launcher_profiles_microsoft_store.json` ein und oeffnet sofort den Minecraft Launcher.
- **Aufgeraeumtes Design:** Die RAM-Zuweisung / Performance-Spalte wurde komplett aus der Hauptansicht entfernt (4 GB + FPS-Boost laufen automatisch im Hintergrund).
